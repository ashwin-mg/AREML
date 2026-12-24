SELECT top 1 
    s.MoldName, s.Itemcode
FROM CD2_ChangeOverSOP s
LEFT JOIN CD2_Machines m ON m.MachineKey = s.MachineKey
where m.MachineName = :machineName 
order by EntryTimestamp desc
