SELECT DISTINCT
    FaultCode AS value,
    FaultCode AS label
FROM RejectionFaultCodes
WHERE SectionKey = :sectionKey
  AND (
        NULLIF(LTRIM(RTRIM(:subSectionKey)), '') IS NULL
        OR SubSectionKey = TRY_CONVERT(
            INT,
            NULLIF(LTRIM(RTRIM(:subSectionKey)), '')
        )
      )
  AND LOWER(RejectionType) = LOWER(:rejectionType)
  AND LOWER(Station) = LOWER(:station)
  AND Enabled = 1;