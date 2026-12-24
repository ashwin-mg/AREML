select top 1 downtimeid, starttime, shift,l.sectionKey, l.subsectionKey, dt.linekey, dt.equipmentKey,
dt.ItemCode, dt.StdCycleTime
from downtimetracker dt join line l on dt.lineKey = l.linekey
where l.LineID = :lineName and endtime is null order by entrytimestamp desc 
