SELECT SUM(CAST(Cycle_time AS decimal(18,2))) AS TotalCycleTime
FROM (select distinct([datetime]), Cycle_time from {tableName}
WHERE 
CAST([dateTime] AS Datetime) > CAST(:startDate AS Datetime) AND 
CAST([dateTime] AS Datetime) < CAST(:endDate AS Datetime) AND
CAST(Cycle_time AS decimal(18,2)) > 0) as distinct_records;