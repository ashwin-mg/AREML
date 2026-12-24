
WITH CycleData AS (
    SELECT 
        CAST(SUM(BUNCH_QTY) as float) as production,
       CAST( DATEDIFF(MINUTE, :startDate , :endDate) AS FLOAT) AS cycle_time_minutes
    FROM 
        {tableName}
	WHERE Datetime > :startDate
	)
SELECT 
    (production/cycle_time_minutes) AS asg_cycle_time
FROM 
    CycleData
WHERE 
    cycle_time_minutes IS NOT NULL