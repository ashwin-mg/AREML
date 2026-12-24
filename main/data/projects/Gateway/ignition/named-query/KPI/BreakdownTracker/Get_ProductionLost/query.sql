SELECT 
    CASE 
        WHEN COALESCE(SUM(dt.DowntimeSeconds), 0) = 0 THEN
            CAST(
                DATEDIFF(SECOND, MAX(dt.StartTime), GETDATE())
                / NULLIF(MAX(dt.StdCycleTime), 0)
                AS FLOAT
            )
        ELSE 
            SUM(dt.ProductionLost)
    END AS TotalProductionLost,
    CASE 
        WHEN COALESCE(SUM(dt.DowntimeSeconds), 0) = 0 THEN
            DATEDIFF(SECOND, MAX(dt.StartTime), GETDATE())
        ELSE 
            COALESCE(SUM(dt.DowntimeSeconds), 0)
    END AS TotalDowntimeSeconds

FROM DowntimeTracker dt
JOIN Line l
    ON dt.LineKey = l.LineKey
   AND l.LineID = :tableName

WHERE dt.StartTime >= :shiftStart
  AND dt.DowntimeSeconds >= 120
  AND NOT EXISTS (
        SELECT 1
        FROM DowntimeTracker child
        WHERE child.Parent = dt.DowntimeID
    );