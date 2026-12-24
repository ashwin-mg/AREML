SELECT MachineName
FROM dbo.Machines
WHERE MachineKey = :machineKey
  AND PlantKey = :plant_id;
