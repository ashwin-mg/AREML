select
	case when unit = 'H' then standardtime*60
	else standardtime
end as std
 from downtimeschedule_master 
 where line = :line and shift = :shift and lower(type) = :type 