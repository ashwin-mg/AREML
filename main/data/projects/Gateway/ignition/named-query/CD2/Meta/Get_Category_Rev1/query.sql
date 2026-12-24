SELECT 
    CASE 
        WHEN r.Sub_Class IS NULL THEN 'NA'
        ELSE r.Sub_Class
    END AS SubClass,
    CASE WHEN r.category is NULL THEN 'NA'
    Else r.category
    END as Category,
    CASE WHEN r.cavity is NULL THEN 0
    Else r.cavity
    END as Cavity,
    CASE WHEN r.cycletime is NULL THEN 0
    Else r.cycletime
    END as CycleTime,
    CASE WHEN r.MoldName is NULL THEN 'NA'
    Else r.MoldName
    END as MoldName
FROM CD2_Machines m
LEFT JOIN CD2_Line l ON m.LineKey = l.LineKey
LEFT JOIN CD2_Recipe_Details r ON r.Machine = m.MachineKey
WHERE L.LineName=:lineID  AND M.MACHINEID=:machineID and r.recipe = :recipe
