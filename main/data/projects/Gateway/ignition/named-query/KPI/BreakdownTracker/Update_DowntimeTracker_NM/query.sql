UPDATE [dbo].[DowntimeTracker_temp]
SET 
      [DowntimeType]      = :DowntimeType,
      [FaultCode]         = :FaultCode,
      [RootCause]         = :RootCause,
      [ImmediateAction]   = :ImmediateAction,
      [Comments]          = :Comments,
      [UpdatedBy]         = :UpdatedBy,
      [UpdatedTimestamp]  = :UpdatedTimestamp,
      [ScheduledEndTime]  = :ScheduledEndTime,
      [SubStation]        = :SubStation,
      [LossType] = :LossType,
      [Equipment] = :Equipment 
WHERE [DowntimeID] = :DowntimeID;
