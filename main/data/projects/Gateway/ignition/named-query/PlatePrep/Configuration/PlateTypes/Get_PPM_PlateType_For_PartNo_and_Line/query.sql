SELECT plate_type, max_value
FROM PLP_Mst_PlateTypes
WHERE part_number = :partNo and line_number = :line and enabled = 1