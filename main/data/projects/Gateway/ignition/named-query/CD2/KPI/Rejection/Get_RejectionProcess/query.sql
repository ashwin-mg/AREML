SELECT Distinct Process as value, Process  as label 
FROM CD2_Defects 
WHERE RejectionType = :RejectionType 