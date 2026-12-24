SELECT SUM([RejectionCount]) AS TotalRejectionCount
FROM [RejectionTracker]
WHERE SectionKey = :section
  AND SubSectionKey = :subSection
  AND CAST(Date AS Date) = CAST(:shiftStart AS Date)
  AND RejectType = 'Plates' 
  AND Shift = :shift
  AND LineKey = :line