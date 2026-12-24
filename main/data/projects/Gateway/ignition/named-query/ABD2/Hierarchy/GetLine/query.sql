SELECT
    LineKey AS value,
    LTRIM(RTRIM(LineName)) AS label
FROM Line
WHERE SectionKey = :sectionKey
  AND (
        :subSectionKey IS NULL
        OR SubSectionKey = :subSectionKey
      )
ORDER BY LineName;