SELECT 
    CASE 
        WHEN r.Category IS NULL THEN 'NA'
        ELSE r.Category
    END AS Category_Status
FROM CD2_Machines m
LEFT JOIN CD2_Line l ON m.LineKey = l.LineKey
LEFT JOIN CD2_Recipe_Details r ON r.Machine = m.MachineKey
WHERE L.LineName=:lineID  AND M.MACHINEID=:machineID ;