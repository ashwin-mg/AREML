UPDATE [dbo].[CD2_DowntimeTracker]
   SET 
       [DowntimeType] = :DowntimeType
      ,[FaultCode] = :FaultCode
      ,[Comments] = :Comments
      ,[UpdatedBy] = :UpdatedBy
      ,[UpdatedTimestamp] = :UpdatedTimestamp
      ,[ScheduledEndTime] = :ScheduledEndTime
 WHERE DowntimeID = :DowntimeID
