select top 1 dt.downtimeid, dt.starttime,dt.EndTime, dt.MachineKey ,dt.shift, dt.linekey,dt.Recipe ,dt.StdCycleTime 
from  (select top 1 dt1.downtimeid, dt1.starttime,dt1.EndTime  , dt1.MachineKey ,dt1.shift, dt1.linekey,dt1.Recipe ,dt1.StdCycleTime 
from  CD2_DowntimeTracker dt1 
join  CD2_Line l on dt1.lineKey = l.linekey
join  CD2_Machines  m on dt1. MachineKey = m.MachineKey 
where m.MachineName  = :MachineName  
AND(
   dt1.Parent IS NOT NULL
   OR NOT EXISTS(
        SELECT 1
        FROM CD2_DowntimeTracker c
        WHERE c.Parent = dt1.DowntimeID
   )
  )
order by dt1.starttime desc) dt
where dt.endtime is null
