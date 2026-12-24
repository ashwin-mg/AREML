SELECT
    [Operator Code]   AS emp_code,
    [Operator Name]   AS emp_name,
    [Line]            AS Line,
    [Machine Number]  AS machine_no,
    [Sup]             AS supervisor,
    [Shift Incharge]  AS Shift_Incharge,
    [Remarks]         AS Remarks,
    [Shift]           AS Shift
FROM dbo.DailyRoasterManagment
WHERE PlantKey = :plant_id
  AND [enable] = 1
  AND [ActionDate] =
    CASE
        WHEN :ActionDate IS NULL THEN
            (
                SELECT MAX(ActionDate)
                FROM dbo.DailyRoasterManagment
                WHERE PlantKey = :plant_id
                  AND enable = 1
                  AND ActionDate IS NOT NULL
            )
        ELSE CAST(:ActionDate AS DATE)
    END;
