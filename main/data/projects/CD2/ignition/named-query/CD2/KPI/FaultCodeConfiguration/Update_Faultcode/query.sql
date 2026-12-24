UPDATE CD2_FaultCodes
SET
    DowntimeType = :DowntimeType,
    FaultCode    = :FaultCode,
    LossType     = :LossType,
    RootCause    = :RootCause
WHERE FaultKey  = :FaultKey;
