SELECT TOP 1
    p.ID,
    p.starttime,
    p.MoldName
FROM CD2_PNTracking p
JOIN cd2_machines m ON m.machinekey = p.machinekey
WHERE m.machinename = :machine_name
AND p.endtime IS NULL
ORDER BY p.starttime DESC