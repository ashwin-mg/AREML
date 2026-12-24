Select m.MachineName from CD2_Machines m 
left join CD2_Line l on l.LineKey = m.LineKey
where l.LineName = :linename and m.MachineId = :machine_id 