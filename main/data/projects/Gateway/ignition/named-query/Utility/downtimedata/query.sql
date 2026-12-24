SELECT dt.DowntimeID,l.LineName,dt.StartTime, dt.EndTime,e.Equipment,f.FaultCode,f.DowntimeType,dt.losstype,
 dt.downtimeseconds,i.mold_id as Moldname, dt.rootcause, dt.immediateaction, dt.comments,dt.Shift
FROM DowntimeTracker dt
LEFT JOIN Line l ON dt.LineKey = l.LineKey
LEFT JOIN faultcodes f ON f.faultkey = dt.faultcode
--LEFT JOIN ItemCodeToLine i ON dt.ItemCode = i.item_code
Left join (select distinct Item_Code, mold_id from ItemCodeToLine) i on dt.itemcode = i.item_code
inner JOIN Equipments e on f.EquipmentKey = e.EquipmentKey
WHERE dt.StartTime >= :startdate and dt.EndTime <= :enddate
and (dt.parent is not null or dt.downtimeid not in (select parent from downtimetracker where parent is not null))
and dt.downtimeseconds >= 120
order by dt.StartTime desc