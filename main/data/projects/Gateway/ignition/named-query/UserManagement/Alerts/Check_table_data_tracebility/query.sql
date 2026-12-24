SELECT 
    CASE 
         WHEN MAX([Created_Date]) >= DATEADD(MINUTE, -30, getdate()) 
            THEN 'RUNNING'
        ELSE 'DOWN'
    END AS Status,
    MAX([Created_Date]) AS LastDatetime
FROM Assembly_New;