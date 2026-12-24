SELECT
    ROW_NUMBER() OVER (ORDER BY I.Subclass, I.ID) AS Serial_No,
    P.PlantName AS PlantName,
    I.Subclass AS Subclass,
    I.Category AS Category,
    I.MoldName AS Moldname,
    I.item_code AS ItemCode,
    I.description AS Description,
    I.ID AS ID
FROM dbo.ItemCodeData I
LEFT JOIN dbo.Plant P
    ON P.PlantKey = I.PlantKey
WHERE I.Enabled = 1
  AND I.PlantKey = :plant_id
ORDER BY I.Subclass, I.ID;
