SELECT DISTINCT
    LTRIM(RTRIM(MachineName)) AS MachineName
FROM AREML.dbo.CD2_Machines
WHERE MachineName IS NOT NULL
AND LTRIM(RTRIM(MachineName)) <> ''
ORDER BY MachineName;