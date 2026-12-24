SELECT TOP 1
    downtimeid,
    starttime,
    shift,
    dt.sectionKey,
    l.subsectionKey,
    dt.linekey,
    dt.equipmentKey,
    dt.ItemCode,
    dt.StdCycleTime,
    dt.endtime
FROM downtimetracker dt
JOIN line_test l 
    ON dt.lineKey = l.linekey
WHERE 
    (
        (:lineName = 'Assy_COS_L8' AND dt.LineKey = 12)
        OR
        (:lineName <> 'Assy_COS_L8' AND l.LineID = :lineName)
    )
    AND dt.Parent IS NULL
ORDER BY Starttime DESC