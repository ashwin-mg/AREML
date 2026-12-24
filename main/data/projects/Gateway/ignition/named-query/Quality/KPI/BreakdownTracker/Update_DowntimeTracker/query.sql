UPDATE [dbo].[DowntimeTracker]
   SET 
       [DowntimeType] = :DowntimeType
      ,[FaultCode] = :FaultCode
      ,[Comments] = :Comments
      ,[UpdatedBy] = :UpdatedBy
      ,[UpdatedTimestamp] = :UpdatedTimestamp
      ,[ScheduledEndTime] = :ScheduledEndTime
      ,[SubStation] = :SubStation
 WHERE DowntimeID = :DowntimeID
