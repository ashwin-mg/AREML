SELECT
    SubClassID AS value,
    SubClassID AS label
FROM dbo.SubClass
WHERE PlantKey = :plant_id
ORDER BY SubClassID;
