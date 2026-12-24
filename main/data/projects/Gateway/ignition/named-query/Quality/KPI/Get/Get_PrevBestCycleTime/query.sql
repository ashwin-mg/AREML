SELECT 
    AVG(cycle_time) AS AverageCycleTime
FROM 
    {tableName}
WHERE
    datetime BETWEEN DateADD(hour, -8,:shiftStartDate) AND dateadd(hour, -8, :shiftEndDate)
    AND shift = 
        CASE :shift
            WHEN 'A' THEN 'C'
            WHEN 'B' THEN 'A'
            WHEN 'C' THEN 'B'
            ELSE :shift  -- fallback to input shift if not A/B/C
        END
    AND cycle_time >= 10
