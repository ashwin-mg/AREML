SELECT
    ROW_NUMBER() OVER (ORDER BY id) AS [Sr No],
    id,
    part_number,
    part_description,
    plate_type,
    pasting_pos_neg,
    uom,
    mean_value,
    max_value,
    pasting_machine,
    line_number,
    section,
    plant_id,
    enabled,
    created_by,
    created_at,
    updated_by,
    updated_at
FROM PLP_Mst_PlateTypes
WHERE section = :section
  AND plant_id = :plant_id
  AND enabled = 1
ORDER BY id;
 