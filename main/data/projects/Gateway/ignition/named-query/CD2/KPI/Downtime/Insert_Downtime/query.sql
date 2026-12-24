INSERT INTO 
[CD2_DowntimeTracker]
([LineKey],[MachineKey],[Machine],[StartTime]
	,[Recipe],[Shift],[CreatedBy],[EntryTimestamp],[StdCycleTime]
     )
     VALUES
           ( :lineKey , :machineKey, :machine , :startTime , :recipe 
           , :shift , :createdBy , :entryTimeStamp , :stdCycleTime 
          )