SELECT sum(cast([PlateCount] as int))
      
FROM {tableName}
WHERE
CAST([Datetime] AS Datetime) > CAST(:startDate AS Datetime) AND 
CAST([Datetime] AS Datetime) < CAST(:endDate AS Datetime)
