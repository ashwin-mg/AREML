UPDATE PLP_Mst_PlateTypes
SET
    part_number = :part_number,
    part_description = :part_description,
    plate_type = :plate_type,
    pasting_pos_neg = :pasting_pos_neg,
    uom = :uom,
    mean_value = :mean_value,
    max_value = :max_value,
    pasting_machine = :pasting_machine,
    line_number = :line_number,
    section = :section,
    plant_id = :plant_id,
    updated_by = :updated_by,
    updated_at = GETDATE()
WHERE id = :id;