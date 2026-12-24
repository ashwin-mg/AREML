UPDATE PLP_Mst_PlateTypes
SET
    enabled = 0,
    updated_at = GETDATE(),
    updated_by = :updated_by
WHERE enabled = 1;