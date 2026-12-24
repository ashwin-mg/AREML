insert into shift_performance(linekey, targetProduction, actualproduction, shift, startTime, endTime)
values((select linekey from line where lineid =:lineId), :target, :actual, :shift, :startTime, :endTime)
