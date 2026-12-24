SELECT DISTINCT 
    mold_id AS label,
    mold_id AS value
FROM ItemCodeToLine
WHERE plant_id = :PlantID 
  AND line_id = :LineID;
