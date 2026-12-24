 SELECT TOP 3 Sum(RejectionCount) AS Rejection , FaultCode AS Faultcodes
 FROM RejectionTracker 
 WHERE --LOWER(RejectType) = LOWER('Plates') AND
       --LOWER(Station) = LOWER('Catcher') AND
        LineKey = :linekey
       AND CAST(Date AS DATE) = CAST(:startDate AS DATE)
       AND Shift = :shift
GROUP BY FaultCode 