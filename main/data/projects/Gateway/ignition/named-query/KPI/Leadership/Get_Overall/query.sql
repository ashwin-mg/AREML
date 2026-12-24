select top 1 shift, s.performance, l.linename, s.actualproduction, s.targetproduction,cast(s.starttime as date) as 'date' from shift_performance s left join line l on s.linekey = l.linekey
where  starttime >= DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()) - 1, 0)  -- first day of previous month
    AND starttime < DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()), 0) order by s.performance desc