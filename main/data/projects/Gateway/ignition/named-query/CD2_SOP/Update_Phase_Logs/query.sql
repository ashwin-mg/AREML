  update  CD2_ChangeoverType_Logs
  set Start_Time = :starttime
  where 
      SOP_ID = :ID 
      AND Changeover_Type = :phase
      AND Start_Time IS Null;
