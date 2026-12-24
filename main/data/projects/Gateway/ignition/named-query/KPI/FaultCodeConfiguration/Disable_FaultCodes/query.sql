UPDATE  FaultCodes 
SET Enabled = 0
WHERE  Enabled = 1
	and SectionKey = :SectionKey
	and (
		SubSectionKey = :SubSectionKey
		OR (:SubSectionKey IS NULL AND SubSectionKey IS NULL)
		);