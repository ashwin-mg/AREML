SELECT 
    LineKey AS value,
    'Line ' + RIGHT('00' + CAST(ROW_NUMBER() OVER (ORDER BY LineKey) AS VARCHAR), 2) AS label
FROM Line
WHERE SectionKey = :SectionKey 
  AND (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL);

