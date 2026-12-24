SELECT DISTINCT
	Changeover_Type AS label,
	Changeover_Type AS value
FROM 
	CD2_ChangeoverStandardTypes
WHERE
	enabled = 1