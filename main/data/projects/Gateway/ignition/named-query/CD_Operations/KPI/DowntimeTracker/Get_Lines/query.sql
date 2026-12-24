SELECT
    LineName AS value,
    'LINE ' + LineName AS label
FROM dbo.Line
WHERE PlantKey = :PlantKey;
