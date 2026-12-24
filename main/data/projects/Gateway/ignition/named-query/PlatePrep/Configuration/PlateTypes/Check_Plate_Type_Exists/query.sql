SELECT COUNT(*) AS record_count
FROM PLP_Mst_PlateTypes
WHERE part_number = :part_number
  AND line_number = :line_number
  AND enabled = 1;