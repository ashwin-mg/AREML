SELECT DISTINCT RejectionType
FROM CD2_Defects
WHERE RejectionType IS NOT NULL
  AND RejectionType <> '';