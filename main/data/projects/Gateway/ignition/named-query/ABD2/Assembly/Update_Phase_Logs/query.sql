  update  [dbo].[Phase_Logs]
  set Start_Time = :starttime
  where 
      SOP_ID = :ID 
      AND Phase = :phase
      AND Start_Time IS Null;
