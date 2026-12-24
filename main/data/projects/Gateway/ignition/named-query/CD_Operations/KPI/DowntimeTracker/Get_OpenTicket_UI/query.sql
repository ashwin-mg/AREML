SELECT
    dt.DowntimeID AS DowntimeID,
    l.LineName AS Line,
    l.LineKey AS linekey,
    dt.StartTime AS Start_Time,
    dt.EndTime AS End_Time,
    S.MoldName AS Mold_Name,
    C.CategoryKey AS CategoryKey,
    C.CategoryID AS Category,
    M.MachineName AS MachineName,
    M.MachineID AS MachineID,
    dt.MachineKey AS Machinekey,
    dt.Recipe AS Recipe,
    dt.DowntimeType AS DowntimeType,
    F.FaultCode AS Faultcode,
    ROUND(CAST(dt.DowntimeSeconds AS float) / 60.0, 2) AS downtime
FROM dbo.DowntimeTracker dt
LEFT JOIN dbo.Line l ON dt.LineKey = l.LineKey AND l.PlantKey = dt.PlantKey
LEFT JOIN dbo.FaultCodes F ON dt.FaultKey = F.FaultKey AND F.PlantKey = dt.PlantKey
LEFT JOIN dbo.Machines M ON dt.MachineKey = M.MachineKey AND M.PlantKey = dt.PlantKey
LEFT JOIN dbo.Category C ON dt.CategoryKey = C.CategoryKey AND C.PlantKey = dt.PlantKey
LEFT JOIN dbo.Recipe_Details S ON S.Recipe = dt.Recipe AND S.PlantKey = dt.PlantKey
WHERE dt.PlantKey = :PlantKey
  AND dt.DowntimeSeconds IS NOT NULL
  AND dt.isSplit = 0
  AND dt.FaultKey IS NULL
  AND (CAST(dt.DowntimeSeconds AS float) / 60.0) > 5.0;
