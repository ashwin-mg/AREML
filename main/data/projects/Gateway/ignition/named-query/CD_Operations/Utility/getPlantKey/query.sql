SELECT PlantKey
FROM dbo.Plant
WHERE LTRIM(RTRIM(PlantName)) = LTRIM(RTRIM(:plantName));
