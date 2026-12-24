  update  CD2_ChangeoverType_Logs
  set End_Time = :endtime
  where 
      SOP_ID = :ID 
      AND Changeover_Type = :phase  