SELECT 
	dt.DowntimeID as DowntimeID,
	dt.SectionKey AS Section,
	dt.SubSectionKey AS SubSection,
	l.LineName  as Line,l.linekey, 
	dt.StartTime AS Start_Time,
	dt.EndTime AS End_Time,
	(dt.DowntimeSeconds/60) as downtime,
	dt.EquipmentKey
FROM DowntimeTracker dt
LEFT JOIN Section s ON dt.SectionKey = s.SectionKey
LEFT JOIN SubSection ss ON dt.SubSectionKey = ss.SubSectionKey
LEFT JOIN Line l ON dt.LineKey = l.LineKey
LEFT JOIN Equipments E ON dt.EquipmentKey = E.EquipmentKey
LEFT JOIN FaultCodes F ON dt.FaultCode = F.FaultKey
where dt.faultcode is null and (dt.DowntimeSeconds/60) > 5
