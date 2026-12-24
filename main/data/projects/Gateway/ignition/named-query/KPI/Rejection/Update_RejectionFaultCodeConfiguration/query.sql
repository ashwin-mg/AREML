UPDATE RejectionFaultCodes
SET
    Station        = :Station,
    FaultCode      = :FaultCode,
    RejectionType  = :RejectionType,
    Description    = :Description,
    Pos_Neg        = :pos_neg
WHERE FaultKey = :FaultKey;