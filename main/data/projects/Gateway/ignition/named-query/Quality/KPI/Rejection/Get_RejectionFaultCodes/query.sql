SELECT FaultCode as value, FaultCode as label FROM 
RejectionFaultCodes
WHERE SECTIONKEY = :sectionKey and 
	(
		(:subSectionKey IS NULL AND SUBSECTIONKEY IS NULL)
		OR (:subSectionKey IS NOT NULL AND SUBSECTIONKEY = :subSectionKey)
	) 
  and lower(REJECTIONTYPE) = lower(:rejectionType) 
  and lower(STATION) = lower(:station )
  