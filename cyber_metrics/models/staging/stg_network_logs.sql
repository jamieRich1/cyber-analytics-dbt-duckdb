/*
  Materialise as a physical table for OLAP optimization.
  - Partitioned by event_time (day) for efficient time-series querying.
  - Clustered by username and login_status to accelerate threat hunting.
*/
{{
    config(
        materialized='table',
        partition_by={
            "field": "event_time",
            "data_type": "timestamp",
            "granularity": "day"
        },
        cluster_by=['username', 'login_status']
    )
}}

WITH raw_logs AS (
    --only the columns we need from the source
    SELECT
        event_id,
        timestamp,
        user_account,
        ip_address,
        action,
        result_status
    FROM {{ ref('raw_network_logs') }}
),

cleaned_logs AS (
    --cast types and standardize naming
    SELECT
        event_id::VARCHAR AS event_id,
        CAST(timestamp AS TIMESTAMP) AS event_time,
        user_account::VARCHAR AS username,
        ip_address::VARCHAR AS ip_address,
        action::VARCHAR AS event_action,
        result_status::VARCHAR AS login_status
    FROM raw_logs
)

--safely SELECT * here ONLY because the CTE above is strictly defined
SELECT * FROM cleaned_logs