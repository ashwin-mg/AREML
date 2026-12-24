SELECT TOP 1
    p.MoldName,
    m.MachineName,
    min(p.CYCLETIME) AS BestAvgCycleTime

FROM areml.dbo.CD2_PNTracking p
INNER JOIN areml.dbo.CD2_Machines m
    ON p.MachineKey = m.MachineKey

WHERE
    LTRIM(RTRIM(m.MachineName)) = LTRIM(RTRIM(CAST(:MachineName AS VARCHAR(50))))
    AND LTRIM(RTRIM(p.MoldName)) = LTRIM(RTRIM(CAST(:MoldName AS VARCHAR(250))))
    AND p.STARTTIME >= DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)
    AND p.STARTTIME < DATEADD(MONTH, 1,
        DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)
    )

    AND p.CYCLETIME IS NOT NULL
    AND p.CYCLETIME > 0

GROUP BY
    p.MoldName,
    m.MachineName

--ORDER BY
    --(p.CYCLETIME) ASC;