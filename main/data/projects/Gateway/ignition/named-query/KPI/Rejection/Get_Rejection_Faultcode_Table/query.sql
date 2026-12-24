SELECT
    ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS Serial_No,
    *
FROM RejectionFaultCodes
WHERE SectionKey = :section
  AND Enabled = 1
  AND (
        :subsection IS NULL
        OR :subsection = ''
        OR SubSectionKey = :subsection
      );