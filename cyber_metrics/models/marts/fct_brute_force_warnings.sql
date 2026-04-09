--Materialise as a table for fast dashboard querying
{{
    config(
        materialized='table'
    )
}}

WITH staging_logs AS (
    --pull only what is needed from staging
    SELECT
        event_id,
        event_time,
        username,
        ip_address,
        login_status
    FROM {{ ref('stg_network_logs') }}
),

failed_attempts AS (
    --filter for only the failures
    SELECT
        event_id,
        event_time,
        username,
        ip_address
    FROM staging_logs
    WHERE login_status = 'FAILED'
),

windowed_failures AS (
    --use LAG to find the exact time of the previous failure
    SELECT
        event_id,
        event_time,
        username,
        ip_address,
        LAG(event_time) OVER (
            PARTITION BY username, ip_address
            ORDER BY event_time
        ) AS previous_failure_time
    FROM failed_attempts
),

velocity_metrics AS (
    --calculate the time difference in seconds
    SELECT
        username,
        ip_address,
        event_time,
        previous_failure_time,
        DATE_DIFF('second', previous_failure_time, event_time) AS seconds_since_last_failure
    FROM windowed_failures
    WHERE previous_failure_time IS NOT NULL
),

final_threat_flags AS (
    --flag accounts failing too fast
    SELECT
        *,
        CASE
            WHEN seconds_since_last_failure <= 5 THEN 'CRITICAL: BOT SPEED DETECTED'
            WHEN seconds_since_last_failure <= 60 THEN 'WARNING: SUSPICIOUS VELOCITY'
        END AS threat_level
    FROM velocity_metrics
)

SELECT * FROM final_threat_flags