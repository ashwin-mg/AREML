SELECT  Max(s.MoldName), Max(entrytimestamp), s.formUID  FROM CD2_ChangeOverSOP s
left join cd2_machines m on m.machinekey = s.machinekey
left join cd2_line l on l.linekey = s.linekey
where m.machineID =  :machineID and  l.linename =  :lineName and entrytimestamp between :starttime and  :endtime 
group by s.formUID

