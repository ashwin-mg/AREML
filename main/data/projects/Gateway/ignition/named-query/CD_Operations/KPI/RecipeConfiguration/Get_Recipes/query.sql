SELECT
    r.ID AS id,
    l.LineName AS lineName,
    m.MachineName AS MACHINENAME,
    r.Class AS CLASS,
    r.Sub_Class AS SUB_CLASS,
    r.Recipe AS RECIPE,
    r.MoldName,
    r.Category AS CATEGORY,
    r.CycleTime AS CYCLETIME,
    r.Cavity AS CAVITY,
    l.LineKey AS linekey,
    m.MachineKey AS machinekey,
    m.MachineID
FROM dbo.Recipe_Details r
INNER JOIN dbo.Line l
    ON r.LineKey = l.LineKey
   AND l.PlantKey = r.PlantKey
INNER JOIN dbo.Machines m
    ON r.MachineKey = m.MachineKey
   AND m.PlantKey = r.PlantKey
WHERE r.enabled = 1
  AND r.PlantKey = :plant_id;
