WITH TimeData AS (
    SELECT 
        time_stamp,
        LEAD(time_stamp) OVER (ORDER BY time_stamp asc) AS next_time,
        LAG(time_stamp) OVER (ORDER BY time_stamp asc) AS prev_time
    FROM {tableName}
    WHERE time_stamp BETWEEN :shiftStart AND :shiftEnd
   
),
DownEvents AS (
    SELECT 
        COALESCE(next_time, GETDATE()) AS curr_time,  -- handle the last record
        time_stamp AS previous_time,
        DATEDIFF(MINUTE, time_stamp, COALESCE(next_time, prev_time)) AS diff_minutes
    FROM TimeData
    WHERE DATEDIFF(MINUTE, time_stamp, COALESCE(next_time, prev_time)) > 5
)
SELECT 
    CASE 
        WHEN :status = 'down' THEN 
            (SELECT TOP 1 time_stamp FROM TimeData ORDER BY time_stamp DESC)
        WHEN :status = 'running' THEN 
            (SELECT TOP 1 curr_time FROM DownEvents ORDER BY curr_time DESC)
    END AS curr_time,

    CASE 
        WHEN :status = 'running' THEN 
            (SELECT TOP 1 previous_time FROM DownEvents ORDER BY curr_time DESC)
        ELSE NULL
    END AS previous_time,

    CASE 
        WHEN :status = 'running' THEN 
            (SELECT TOP 1 diff_minutes FROM DownEvents ORDER BY curr_time DESC)
        ELSE NULL
    END AS diff_minutes;
