SELECT top 1 s.next_mold as MoldName, m.machinename  FROM [CD2_ChangeOver_SOP_Logs] s
left join cd2_machines m on REPLACE(m.MachineName, '-', '') = REPLACE(s.machine, '-', '') 
left join cd2_line l on l.linekey = s.line
where m.machineID =:machineID  and  l.linename = :lineName 
order by entrytimestamp desc