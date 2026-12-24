SELECT DISTINCT
    LTRIM(RTRIM(MachineName)) AS MachineName,
    MachineKey,
    MachineID , 
    LineKey
FROM CD2_Machines
WHERE MachineName IS NOT NULL
AND LTRIM(RTRIM(MachineName)) <> ''
ORDER BY MachineKey;