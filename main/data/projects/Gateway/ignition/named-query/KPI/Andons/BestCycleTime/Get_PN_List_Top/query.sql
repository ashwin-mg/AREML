select TOP 1 id, partnumber,starttime,lineid from PNTracking where partnumber = :partnumber and lineid = :line ORDER BY ID DESC
