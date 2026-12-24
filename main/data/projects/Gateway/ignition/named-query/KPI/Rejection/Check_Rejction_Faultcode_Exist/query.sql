SELECT COUNT(*) AS record_count
FROM RejectionFaultCodes
WHERE enabled = 1
  AND (NULLIF(:FaultCode, '') IS NULL OR FaultCode = :FaultCode)
  AND (NULLIF(:Pos_Neg, '') IS NULL OR Pos_Neg = :Pos_Neg)
  AND (NULLIF(:Station, '') IS NULL OR Station = :Station)
  AND (NULLIF(:RejectionType, '') IS NULL OR RejectionType = :RejectionType)
  AND (NULLIF(:section, '') IS NULL OR SectionKey = :section)
  AND (NULLIF(:subsection, '') IS NULL OR SubSectionKey = :subsection);