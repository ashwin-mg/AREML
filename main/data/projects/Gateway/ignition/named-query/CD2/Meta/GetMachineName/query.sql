SELECT REPLACE(MachineName, '-', '') AS MachineName 
FROM CD2_Machines 
WHERE LineKey = :linekey AND  MachineKey =  :machinekey 