INSERT INTO RejectionFaultCodes
(
    SectionKey, 
    FaultCode,
    RejectionType,
    Description,
    Station,
    CreatedBy,
    Enabled,
    SubSectionKey,
    Pos_Neg
)
VALUES
(
    :SectionKey ,
    :FaultCode,
    :RejectionType,
    :Description,
    :Station,
    :UserName,
    1,
    :SubSectionKey,
    :pos_neg
)
           