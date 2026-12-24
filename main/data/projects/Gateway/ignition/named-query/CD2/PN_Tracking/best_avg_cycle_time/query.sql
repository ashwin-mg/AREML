SELECT TOP 1
    p.MoldName,
    m.MachineName,
    MIN(p.CYCLETIME) AS BestAvgCycleTime,
    LTRIM(RTRIM(p.[operator])) AS Operator
FROM areml.dbo.CD2_PNTracking p
INNER JOIN areml.dbo.CD2_Machines m
    ON p.MachineKey = m.MachineKey
WHERE
    LTRIM(RTRIM(m.MachineName)) =
        LTRIM(RTRIM(CAST(:MachineName AS VARCHAR(50))))
 
    AND LTRIM(RTRIM(p.MoldName)) =
        LTRIM(RTRIM(CAST(:MoldName AS VARCHAR(100))))
 
    AND p.STARTTIME >=
        DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)
 
    AND p.STARTTIME < DATEADD(
        MONTH,
        1,
        DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)
    )
 
    AND p.CYCLETIME IS NOT NULL
    AND p.CYCLETIME > 0
 
    AND NULLIF(LTRIM(RTRIM(p.[operator])), '') IS NOT NULL
 
GROUP BY
    p.MoldName,
    m.MachineName,
    LTRIM(RTRIM(p.[operator]))
 
ORDER BY
    MIN(p.CYCLETIME) ASC;