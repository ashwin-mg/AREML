SELECT avg(CAST(Cycle_time AS decimal(18,2))) AS AvgCycleTime,
SUM(CAST(Cycle_time AS decimal(18,2))) AS TotalCycleTime,
COUNT(Cycle_time) AS cycle_count

FROM {tableName}
WHERE 
CAST([Datetime] AS Datetime) > CAST(:startDate AS Datetime) AND 
CAST([Datetime] AS Datetime) < CAST(:endDate AS Datetime) AND
CAST(Cycle_time AS decimal(18,2)) > 10;
--changed cycle time threshold to 10 from 0 by AK 