SELECT AVG(CAST(Cycle_time AS decimal(18,2))) AS AvgCycleTime
FROM {tableName}
WHERE 
CAST([Datetime] AS Datetime) > CAST(:startDate AS Datetime) AND 
CAST([Datetime] AS Datetime) < CAST(:endDate AS Datetime) AND
CAST(Cycle_time AS decimal(18,2)) > 0;