declare 
	@shiftStart datetime = :startdatetime ,
	@shiftEnd datetime  = :enddatetime ;

WITH Base AS
(
    SELECT
        time_stamp,
        mold_name,
        LAG(mold_name) OVER (ORDER BY time_stamp) AS PrevRecipe,
        LAG(mold_name) OVER (ORDER BY time_stamp) AS PrevTime
    FROM {table_name}  t
    WHERE  time_stamp BETWEEN @ShiftStart AND @ShiftEnd 
),
RecipeChanges AS
(
    -- Select only the rows where the recipe actually changed
    SELECT
        time_stamp AS ChangeTime,
        mold_name
    FROM Base
    WHERE mold_name <> PrevRecipe
       OR PrevRecipe IS NULL   -- first row in shift
),
Bounded AS
(
    -- Add shift start boundary if the recipe did not change right at shift start
    SELECT @ShiftStart AS ChangeTime,
           (SELECT TOP 1 mold_name 
            FROM  {table_name} t 
            WHERE time_stamp >= @ShiftStart 
            ORDER BY time_stamp ASC) AS recipe
    UNION ALL
    SELECT ChangeTime, mold_name FROM RecipeChanges
),
Final AS
(
    SELECT 
        recipe,
        ChangeTime AS StartTime,
        LEAD(ChangeTime) OVER (ORDER BY ChangeTime) AS NextTime
    FROM Bounded
)
SELECT 
   recipe,
    sum(DATEDIFF(SECOND, StartTime, ISNULL(NextTime, @ShiftEnd))) AS RunTime_Seconds
FROM Final
group by recipe;

