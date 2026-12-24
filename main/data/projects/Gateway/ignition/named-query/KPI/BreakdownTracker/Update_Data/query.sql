Update [dbo].[DowntimeTracker]
           SET
           [EndTime] = :EndTime  
WHERE DowntimeID = :DowntimeID and endtime is null AND Parent is NULL