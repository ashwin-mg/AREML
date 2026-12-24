declare @line nvarchar(30);
declare @plate_type nvarchar(30);
declare @plate_type1 nvarchar(30);
declare @plates int;
declare @starttime datetime;
set @starttime =  :startTime;
set @line = :line_id ;
set @plates = 50;
set @plate_type =:plateType;
SET @plate_type1 = CASE 
                      WHEN CHARINDEX('(', @plate_type) > 0 AND CHARINDEX(' ', @plate_type) > 0 THEN
                          LEFT(@plate_type, 
                               CASE WHEN CHARINDEX('(', @plate_type) < CHARINDEX(' ', @plate_type) 
                                    THEN CHARINDEX('(', @plate_type) - 1
                                    ELSE CHARINDEX(' ', @plate_type) - 1
                               END)
                      WHEN CHARINDEX('(', @plate_type) > 0 THEN LEFT(@plate_type, CHARINDEX('(', @plate_type) - 1)
                      WHEN CHARINDEX(' ', @plate_type) > 0 THEN LEFT(@plate_type, CHARINDEX(' ', @plate_type) - 1)
                      ELSE @plate_type
                   END;
SELECT 
     
      [plate_profile]
	  ,datediff (second,@starttime, getdate()) as elapsed_time
      ,round((60.0/cast([actual_running_speed(ppm)]as float)),2) as std_cycle_time
	  ,cast((datediff (second,@starttime, getdate()))/round((60.0/cast([actual_running_speed(ppm)]as float)),2)as int) as target_production
   
  FROM [AREML].[dbo].[Plp_PlateProfileToCycleTime]
  where line_id like '%'+@line+'%' and plate_profile like '%'+@plate_type1+'%'