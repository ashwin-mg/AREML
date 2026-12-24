INSERT INTO [CD2_PNTracking]
           ([MoldName]
           ,[STARTTIME]
           ,[LineKey]
           ,[MachineKey])
     select
           :mold_name 
           ,:starttime    
            ,linekey 
 			,machinekey 
			from CD2_Machines where MachineName =  :machine_name 
           
        