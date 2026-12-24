select cycle_time,20 as 'k1',40 as 'k2', 50 as 'k3', datetime as 'time_stamp' from {entity}
where shift = :shift and cast(datetime as date)= cast(:shiftEnd as date) order by datetime asc
