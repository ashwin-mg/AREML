SELECT DISTINCT
    Station AS value,
    Station AS label
FROM RejectionFaultCodes
WHERE Enabled = 1
  AND LOWER(RejectionType) = LOWER(:Rejecttype)
  AND SectionKey = :sectionkey
  AND (
        NULLIF(LTRIM(RTRIM(:subsection)), '') IS NULL
        OR SubSectionKey = TRY_CONVERT(
            INT,
            NULLIF(LTRIM(RTRIM(:subsection)), '')
        )
      );