SELECT TOP 1
    p.ID,
    p.STARTTIME AS starttime,
    p.MoldName
FROM dbo.PNTracking p
JOIN dbo.Machines m ON m.MachineKey = p.MachineKey
WHERE m.MachineName = :machine_name
  AND p.ENDTIME IS NULL
ORDER BY p.STARTTIME DESC
