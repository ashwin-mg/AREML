select kpivalue as 'kpi',kpivaluetimerangeendtime as 'time_stamp' from kpi_value t1 join kpi_instance t2 
on t1.kpiinstancekey = t2.kpiinstancekey 
join kpi_definition t3 on t2.kpidefinitionkey = t3.kpidefinitionkey
where upper(t3.kpidefinitionname) = 'PLATE INVENTORY BEFORE COS' and upper(t2.kpiInstanceentitykey) = upper(:entity) and 
kpivaluetimerangestarttime = :shiftStart and kpivaluetimerangeEndtime <= :shiftEnd
and TRY_CAST(kpivalue AS FLOAT) IS NOT NULL
