SELECT LineKey
FROM dbo.Line
WHERE PlantKey = :PlantKey
  AND LineName = :LineName;
