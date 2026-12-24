select distinct Station from RejectionFaultCodes
WHERE SectionKey = :section
  AND Enabled = 1
  AND (
        :subsection IS NULL
        OR :subsection = ''
        OR SubSectionKey = :subsection
      );