INSERT INTO dbo.Phase_Logs (Phase, Standard_Time_Mins)
SELECT 
    Phase,
    Standard_Time_Mins
FROM dbo.Changeover_Standard_Time
WHERE Changeover_Type =  :Changeover_Type;
