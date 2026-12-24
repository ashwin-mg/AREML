WITH LatestRecord AS (
    SELECT TOP 1 [TIME_STAMP]
    FROM {table_name} 
    ORDER BY [TIME_STAMP] DESC
),
DowntimeData AS (
    SELECT TOP 1 [TIME_STAMP] AS downtime_start
    FROM {table_name}
    WHERE DATEDIFF(MINUTE, [TIME_STAMP], GETDATE()) >= 5
    ORDER BY [TIME_STAMP] DESC
)
SELECT 
    DATEDIFF(MINUTE, LR.[TIME_STAMP], GETDATE()) AS time_difference,

    CASE 
        WHEN DATEDIFF(MINUTE, LR.[TIME_STAMP], GETDATE()) < 5 THEN 'RUNNING'
        ELSE 'DOWN'
    END AS machine_status,

    DD.downtime_start,
    CAST(LR.[TIME_STAMP] AS DATETIME) AS uptime_start

FROM LatestRecord LR
CROSS JOIN DowntimeData DD;