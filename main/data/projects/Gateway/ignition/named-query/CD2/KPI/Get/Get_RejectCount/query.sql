  select sum(RejectionCount) as reject
  from CD2_RejectionTracker r
  left join CD2_Machines m on m.MachineKey = r.MachineKey
  left join CD2_Line l on l.LineKey = m.LineKey
  where [date] = :date   and [shift] in (select value from string_split(:shift,',') ) and m.MachineID = :machineID  and l.LineName =  :line_name 