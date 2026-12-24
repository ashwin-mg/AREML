INSERT INTO dbo.PNTracking
    (PlantKey, MoldName, STARTTIME, Operator, LineKey, MachineKey)
SELECT
    m.PlantKey,
    :mold_name,
    :starttime,
    :operator_name,
    m.LineKey,
    m.MachineKey
FROM dbo.Machines m
WHERE m.MachineName = :machine_name
