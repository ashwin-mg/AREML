SELECT 
ID,
Changeover_Type AS Phase,
:sopID AS sopID,
Standard_time_mins,
Start_Time,
End_Time,
Duration
FROM CD2_ChangeoverType_Logs
WHERE SOP_ID =  :sopID 
ORDER BY StepOrder ASC