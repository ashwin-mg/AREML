SELECT DISTINCT
    part_number AS part
FROM [areml].[dbo].[PLP_Mst_PlateTypes]
WHERE
    line_number = :line ,
    AND REPLACE(REPLACE(LOWER(plate_type), '_', ''), ' ', '') =
    REPLACE(REPLACE(LOWER(:PlateType), '_', ''), ' ', '')
    AND enabled = 1
ORDER BY part_number;