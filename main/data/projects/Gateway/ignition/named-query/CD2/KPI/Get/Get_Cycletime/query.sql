SELECT 
	Time_Stamp as 'timestamp',
	Act_Cyc_Time as 'cycletime'
		FROM {table_name} 
		WHERE [TIME_STAMP] between  :starttime   and  :endtime 
	order by Time_Stamp asc