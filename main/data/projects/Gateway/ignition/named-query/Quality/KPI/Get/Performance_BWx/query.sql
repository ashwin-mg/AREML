SELECT COUNT(DISTINCT [Time]) AS UniqueNonZero_BunchWtOp_Count
FROM {tableName}
WHERE cast(Bunch_wt_op as float) <> 0 and  datetime  > :startDate 