SELECT AVG(t.Act_Cyc_Time)
FROM {table_name} t
WHERE t.Time_stamp BETWEEN :start AND :end
