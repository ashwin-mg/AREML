UPDATE [dbo].[CD2_DowntimeTracker]
   SET 
      [EndTime] =  :endTime,
      UpdatedTimestamp  = :updatedTime
 WHERE EndTime is null and DowntimeID = :downtimeid