SELECT 
    r.id, 
    l.lineName, 
    m.MACHINENAME, 
    r.CLASS,
    r.SUB_CLASS, 
    r.RECIPE,
    r.MoldName, 
    r.CATEGORY, 
    r.CYCLETIME, 
    r.CAVITY, 
    l.linekey, 
    m.machinekey, 
    m.MachineID 
FROM CD2_Recipe_Details r
INNER JOIN cd2_line l 
    ON r.line = l.linekey
INNER JOIN cd2_machines m 
    ON r.machine = m.machinekey
WHERE r.enabled = 1;