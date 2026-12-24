UPDATE RejectionFaultCodes 
SET Enabled = 0
WHERE Enabled = 1 
  AND SectionKey = :section
  AND (
        :subsection IS NULL
        OR SubSectionKey = :subsection
      );