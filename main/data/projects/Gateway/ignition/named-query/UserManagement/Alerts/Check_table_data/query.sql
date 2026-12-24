SELECT 
    CASE 
        WHEN MAX([Datetime]) >= DATEADD(MINUTE, -30, GETDATE()) 
            THEN 'RUNNING'
        ELSE 'DOWN'
    END AS Status,
    MAX([Datetime]) AS LastDatetime
FROM {TableName}; 