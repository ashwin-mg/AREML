  update  [dbo].[Phase_Logs]
  set End_Time = :endtime
  where 
      SOP_ID = :ID 
      AND Phase = :phase  