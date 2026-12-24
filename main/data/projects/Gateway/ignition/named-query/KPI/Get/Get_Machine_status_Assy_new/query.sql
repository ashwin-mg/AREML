SELECT 
    CASE 
        WHEN assy.Prod = 1 AND assy.Auto = 1 
            THEN 'Running'
        ELSE 'Down'
    END AS MachineStatus,
    assy.datetime AS downtimeStartTime
FROM (
    SELECT TOP 1 
        Prod,
        Auto,
        datetime
    FROM {tableName}
    WHERE datetime > :shiftStart
    ORDER BY ID  DESC
) AS assy;