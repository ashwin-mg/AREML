Update [dbo].[DowntimeTracker]
           SET
           [EndTime] = :EndTime
           ,[Comments] = :Comments    
           ,[UpdatedBy]= :UpdatedBy
           ,[UpdatedTimestamp] = getDate()
           
WHERE DowntimeID = :DowntimeID