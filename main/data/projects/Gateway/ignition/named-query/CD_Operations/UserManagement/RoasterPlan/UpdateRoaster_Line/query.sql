UPDATE dbo.ShiftSchedule
SET [Resp.] = CASE
    WHEN CHARINDEX(' ', LTRIM([Resp.])) > 0
        THEN :line + SUBSTRING(LTRIM([Resp.]), CHARINDEX(' ', LTRIM([Resp.])), LEN(LTRIM([Resp.])))
    ELSE :line
END
WHERE [Emp.code] = :emp_code
  AND PlantKey = :plant_id;
