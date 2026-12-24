select id, partnumber,starttime from PNTracking where endtime is null
and partnumber = :previousPN and lineid like concat('%',:lineId,'%')
order by starttime desc