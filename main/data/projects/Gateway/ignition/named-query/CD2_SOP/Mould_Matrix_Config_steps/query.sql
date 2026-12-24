SELECT 
ROW_NUMBER() OVER (ORDER BY ID) AS [Sr.No],
ID,
Changeover_Type,
Step,
Operator,
Standard_Time_Mins
FROM CD2_ChangeoverStandardSteps 
WHERE enabled = 1