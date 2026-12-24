SELECT DISTINCT RejectionType
FROM RejectionFaultCodes
WHERE SectionKey = TRY_CONVERT(INT, :section)
  AND Enabled = 1
  AND (
        NULLIF(LTRIM(RTRIM(:subsection)), '') IS NULL
        OR SubSectionKey = TRY_CONVERT(
            INT,
            NULLIF(LTRIM(RTRIM(:subsection)), '')
        )
      );