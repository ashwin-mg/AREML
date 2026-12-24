UPDATE dbo.PNTracking
SET ENDTIME = :endtime,
    CYCLETIME = :cycle_time
WHERE ID = :id
