SELECT 
    LineName AS value,
    'LINE ' + LineName AS label
FROM CD2_Line
WHERE PlantKey = :PlantKey;

