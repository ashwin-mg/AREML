SELECT Standard_Time_Mins,
       Std_Cycle_Per_Phase,
       (Standard_Time_Mins * Std_Cycle_Per_Phase) AS Total_Std_Time
FROM dbo.Changeover_Standard_Time
WHERE Changeover_Type = :changeType
  AND Phase = :phaseName;
