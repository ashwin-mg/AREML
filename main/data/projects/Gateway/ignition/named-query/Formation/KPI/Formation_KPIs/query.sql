 Select 
  Round(AVG(M3_Act_Cycle_Time),2) AS avg_cycletime, 
  round(SUM(M3_Act_Cycle_Time),2) AS uptime,
  ( (:standard_cycletime) /AVG(M3_Act_Cycle_Time)) as performance,
  DATEDIFF(SECOND, :startdatetime , getdate() ) as time_difference,
  sum(m3_act_cycle_time)/DATEDIFF(SECOND, :startdatetime , getdate() ) as uptime_per, 
  sum(m3_act_cycle_time)/DATEDIFF(SECOND, :startdatetime , getdate() ) + :planned_downtime as availability,
  round(DATEDIFF(SECOND, :startdatetime , getdate())- sum(m3_act_cycle_time),2) AS total_downtime,
  (count(m3_act_cycle_time)* :cavity) as production,
  :quality   as quality,
  (( (:standard_cycletime) /avg(m3_act_cycle_time))*(sum(m3_act_cycle_time))/DATEDIFF(SECOND, :startdatetime , getdate() )* :quality ) as 'OEE'
  from M3_Data
  where TIMESTAMP > :startdatetime
