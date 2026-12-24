SELECT 
    dt.DowntimeID as DowntimeID,
    dt.SectionKey AS Section,
    s.SectionName as SectionName,
    dt.SubSectionKey AS SubSection,
    ss.SubSectionName AS SubSectionName,
    E.Equipment AS Equipment,
    l.LineName  as Line,
    l.linekey, 
    dt.StartTime AS Start_Time,
    dt.EndTime AS End_Time,
    ROUND(CAST(dt.DowntimeSeconds AS float)/60.0,2) as downtime,
    dt.EquipmentKey,
    dt.StdCycleTime as StandardCycleTime
FROM DowntimeTracker dt
LEFT JOIN Section s ON dt.SectionKey = s.SectionKey
LEFT JOIN SubSection ss ON dt.SubSectionKey = ss.SubSectionKey
LEFT JOIN Line l ON dt.LineKey = l.LineKey
LEFT JOIN Equipments E ON dt.EquipmentKey = E.EquipmentKey
LEFT JOIN FaultCodes F ON dt.FaultCode = F.FaultKey
WHERE dt.faultcode is null
  AND dt.DowntimeSeconds >=
  	CASE
  		WHEN dt.SectionKey = 1 THEN 60
  		WHEN dt.sectionKey = 2 THEN 120
  		ELSE 120
	END
  AND dt.StartTime >= DATEADD(DAY, -7, GETDATE())
  AND dt.LineKey = 8 
  AND dt.SectionKey = 2
  AND (
     dt.Parent IS NOT NULL
     OR NOT EXISTS (
        SELECT 1
        FROM DowntimeTracker c
        WHERE c.Parent = dt.DowntimeID
     )
  )
Order By dt.StartTime Desc;