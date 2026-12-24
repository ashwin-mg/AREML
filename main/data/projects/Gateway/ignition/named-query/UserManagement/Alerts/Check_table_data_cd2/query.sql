SELECT 
    CASE 
         WHEN MAX([Time_Stamp]) >= DATEADD(MINUTE, -30, GETDATE()) 
            THEN 'RUNNING'
        ELSE 'DOWN'
    END AS Status,
    MAX([Time_Stamp]) AS LastDatetime
FROM {table}        