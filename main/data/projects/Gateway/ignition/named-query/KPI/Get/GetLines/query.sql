SELECT 
    LineName AS label,
    'Line ' + RIGHT('0' + CAST(TRY_CAST(SUBSTRING(LineName, 6, LEN(LineName)) AS INT) AS VARCHAR(10)), 2) AS value
FROM Line
WHERE SectionKey = :section
AND (
    :subSection IS NULL
    OR :subSection = ''
    OR SubSectionKey = :subSection
);