SELECT 
	SUM({Shift}) as planned_schedule
   
from DowntimeSchedule
	WHERE (type = 'PM' or type = 'No Schedule') 
	AND Line = :Line 
	AND enable = 1
	AND actiondate = :actionDate
	AND SectionKey = :SectionKey
	AND (
		SubSectionKey = :SubSectionKey
		OR (:SubSectionKey IS NULL AND SubSectionKey IS NULL)
		)
