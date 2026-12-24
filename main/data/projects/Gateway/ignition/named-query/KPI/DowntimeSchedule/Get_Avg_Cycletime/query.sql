SELECT Act_CT_Avg  AS cycletime, time_Stamp AS timestamp
FROM {table_name}
WHERE time_Stamp BETWEEN :starttime AND :endtime
Order by timestamp asc
