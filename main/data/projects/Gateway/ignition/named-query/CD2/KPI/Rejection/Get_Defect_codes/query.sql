SELECT Distinct DefectCode as value ,  DefectCode  as label
FROM CD2_Defects
WHERE RejectionType = :RejectionType  AND Process = :Process