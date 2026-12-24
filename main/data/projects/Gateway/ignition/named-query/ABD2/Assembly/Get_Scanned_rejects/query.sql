  select Sum(RejectionCount) as Rejection from RejectionTracker r
  left join line l on r.LineKey = l.LineKey
  where l.Lineid = 'ABD2_L'+:linekey +'_COS' and cast([date] as date) =  cast(:date as date)  and [shift] =  :shift 
  and [status] = 'Scanned'