SELECT 
    dt.DowntimeID AS DowntimeID,
    dt.SectionKey AS Section,
    dt.SubSectionKey AS SubSection,
    E.Equipment AS Equipment,
    l.LineName AS Line,
    l.LineKey,
    dt.StartTime AS Start_Time,
    dt.EndTime AS End_Time,
    ROUND(CAST(dt.DowntimeSeconds AS FLOAT) / 60.0, 2) AS Downtime,
    dt.EquipmentKey
FROM DowntimeTracker_temp dt
LEFT JOIN Section s ON dt.SectionKey = s.SectionKey
LEFT JOIN SubSection ss ON dt.SubSectionKey = ss.SubSectionKey
LEFT JOIN Line l ON dt.LineKey = l.LineKey
LEFT JOIN Equipments E ON dt.EquipmentKey = E.EquipmentKey
LEFT JOIN FaultCodes F ON dt.FaultCode = F.FaultKey
WHERE dt.FaultCode IS NULL
  AND dt.DowntimeSeconds >= 60
  AND dt.StartTime >= DATEADD(MONTH, -1, GETDATE());
