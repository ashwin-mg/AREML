select mold_name as MoldName,
count(Act_Cyc_Time) as Production,
round(avg(Act_Cyc_Time),2,2) as AverageCycleTime
from {table_name} 
where Time_Stamp between  :startdatetime  and  :enddatetime 
and Act_Cyc_Time != 0 and (part_count <> 0 or part_count is null)
group by Mold_Name