SELECT
    part_number,
    part_description,
    plate_type,
    max_value
FROM PLP_Mst_PlateTypes
WHERE section = :section
  AND line_number = :line
  AND enabled = 1
  AND plate_type IN (
      SELECT LTRIM(RTRIM(value))
      FROM STRING_SPLIT(:recipeList, ',')
  )