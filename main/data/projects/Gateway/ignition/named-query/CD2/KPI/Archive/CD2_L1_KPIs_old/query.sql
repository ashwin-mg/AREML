WITH data AS (
    SELECT 
        TIMESTAMP, 
        M3_ACT_CYCLE_TIME,
        LAG(M3_Act_Cycle_Time) OVER (ORDER BY TIMESTAMP DESC) AS next_cycle_time
    FROM M3_Data
    WHERE TIMESTAMP >= :startdatetime 
)
SELECT  avg(m3_act_cycle_time)/1000.0 as avg_cycletime,
( (:standard_cycletime*1000.0) /avg(m3_act_cycle_time)) as performance, 
DATEDIFF(SECOND, :startdatetime , getdate() ) as time_difference,
(sum(m3_act_cycle_time)/1000)/DATEDIFF(SECOND, :startdatetime , getdate() ) as uptime_per, 
(sum(m3_act_cycle_time)/1000) as uptime,
count(m3_act_cycle_time) as production,
  :quality   as quality,
(( (:standard_cycletime*1000.0) /avg(m3_act_cycle_time))*(sum(m3_act_cycle_time)/1000)/DATEDIFF(SECOND, :startdatetime , getdate() )* :quality ) as 'OEE'
FROM data
WHERE M3_Act_Cycle_Time > next_cycle_time;
