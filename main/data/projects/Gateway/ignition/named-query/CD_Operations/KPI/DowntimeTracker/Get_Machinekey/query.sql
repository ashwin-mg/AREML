SELECT MachineKey AS MachineKey
FROM dbo.Machines
WHERE PlantKey = :PlantKey
  AND MachineName = :Machinename
  AND LineKey = :Linekey;
