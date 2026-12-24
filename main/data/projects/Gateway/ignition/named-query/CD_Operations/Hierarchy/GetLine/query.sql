SELECT LineKey AS value, LTRIM(RTRIM(LineName)) AS label
FROM dbo.Line
WHERE PlantKey = :plant_id;
