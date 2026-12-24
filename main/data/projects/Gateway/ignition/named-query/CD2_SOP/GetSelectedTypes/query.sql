SELECT DISTINCT 
	Changeover_Type
FROM 
	CD2_ChangeoverType_Logs
WHERE
	SOP_ID = :sop_id
	AND Username = :username