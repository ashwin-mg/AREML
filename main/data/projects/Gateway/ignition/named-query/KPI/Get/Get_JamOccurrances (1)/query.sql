SELECT 
    COUNT(*) AS JamCount,
    FORMAT(MAX(StartTime), 'HH:mm') AS LatestStartTime
FROM [DowntimeTracker]
WHERE SectionKey = :section
  AND SubSectionKey = :subSection
  AND LOWER(TRIM(Equipment)) = LOWER(TRIM(:equipment))
  AND LineKey = :lineKey
  AND StartTime BETWEEN :shiftStart AND :shiftEnd
  AND FaultCode IS NOT NULL