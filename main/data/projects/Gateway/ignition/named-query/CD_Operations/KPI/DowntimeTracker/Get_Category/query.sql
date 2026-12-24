SELECT CategoryKey AS value, CategoryID AS label
FROM dbo.Category
WHERE PlantKey = :PlantKey;
