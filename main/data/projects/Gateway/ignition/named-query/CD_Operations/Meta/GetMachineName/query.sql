SELECT REPLACE(MachineName, '-', '') AS MachineName
FROM dbo.Machines
WHERE LineKey = :linekey
  AND MachineKey = :machinekey
  AND PlantKey = :plant_id;
