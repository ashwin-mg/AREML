SELECT 
    max(Act_Cyc_Time) as Max_CycleTime,
    min(Act_Cyc_Time) as Min_CycleTime,
    stdevp(Act_Cyc_Time) as Standard_Deviation,
    ROUND(SUM(Act_Cyc_Time), 2) AS uptime,
    COUNT(Act_Cyc_Time) AS cycle_count
FROM {table_name}
WHERE time_stamp between  :startdatetime and  :enddatetime and Act_Cyc_Time !=0 and (part_count <> 0 or part_count is null)

