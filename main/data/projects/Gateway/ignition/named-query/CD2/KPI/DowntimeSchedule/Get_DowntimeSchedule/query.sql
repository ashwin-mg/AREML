SELECT Line,MachineName,[Type],A,B,C,ActionDate
FROM CD2_DowntimeSchedule 
WHERE enable = 1
AND (:date = '' 
	OR :date IS NULL
	OR CAST(ActionDate AS DATE) = :date )
ORDER BY ActionDate DESC, Line ASC;
