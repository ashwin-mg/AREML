SELECT  
    AVG(CycleTime) AS AvgCycleTime,
    SUM(CycleTime) AS TotalCycleTime,
    COUNT(*) AS cycle_count
FROM (
    SELECT Cycle_time  AS CycleTime
    FROM {tableName}
    WHERE 
        [Datetime] > CAST(:startDate AS datetime)
        AND [Datetime] < CAST(:endDate AS datetime)
        AND Cycle_time  > 10 AND PROD =1 
) AS t;
