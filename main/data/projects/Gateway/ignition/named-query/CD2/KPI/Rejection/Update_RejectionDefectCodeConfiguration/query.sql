UPDATE CD2_Defects
SET
    DefectCode        = :DefectCode,
    Process      = :Process,
    RejectionType  = :RejectionType
WHERE DefectId = :DefectId;