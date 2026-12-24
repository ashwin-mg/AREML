SELECT COUNT(*) AS record_count
FROM PLP_Mst_PlateTypes
WHERE part_number = :part_number
  AND plate_type = :plate_type
  AND pasting_pos_neg = :pasting_pos_neg
  AND section = :section
  AND plant_id = :plant_id
  AND uom = :uom
  AND mean_value = :mean_value
  AND max_value = :max_value
  AND pasting_machine = :pasting_machine
  AND line_number = :line_number
  AND enabled = 1;