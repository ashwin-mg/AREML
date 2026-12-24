SELECT 
    COUNT(*) AS JamCount,
    FORMAT(MAX(StartTime), 'HH:mm') AS LatestStartTime
FROM [DowntimeTracker] D
WHERE D.SectionKey = :section
  AND D.SubSectionKey = :subSection
  AND D.LineKey = :lineKey
  AND D.StartTime BETWEEN :shiftStart AND :shiftEnd
  AND D.FaultCode IS NOT NULL
  AND EXISTS (
      SELECT 1
      FROM STRING_SPLIT(:equipment, ',') E
      WHERE LOWER(TRIM(D.Equipment)) = LOWER(TRIM(E.value))
  );