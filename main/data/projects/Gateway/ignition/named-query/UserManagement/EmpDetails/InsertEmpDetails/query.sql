IF EXISTS (
    SELECT 1 FROM Empmaster_abd2 WHERE EMPNO =:empNo
    and Name = :name and grade :grage and title = :title and phoneNo = :phNo
    and department = :department and email = :email and remarks = :remarks and subdivision = :subdivision and active = 1
)
BEGIN
    -- Deactivate the old active record
    UPDATE EmployeeTable
    SET active = 0
    WHERE EMPNO = :empNo
      AND active = 1;

    -- Insert the new active record
    INSERT INTO empmaster_abd2
    (EMPNO, NAME, DEPARTMENT, GRADE, PHONENO, EMAIL, REMARKS, SUBDIVISION, IsActive)
    VALUES (:empNo, :name, :department, :grade, :phNo, :email,:remarks, :subdivision,active = 1);
END
ELSE
BEGIN
    -- Just insert if no active record exists
    INSERT INTO empmaster_abd2
    (EMPNO, NAME, DEPARTMENT, GRADE, PHONENO, EMAIL, REMARKS, SUBDIVISION, IsActive)
    VALUES (:empNo, :name, :department, :grade, :phNo, :email,:remarks, :subdivision,active = 1);
END
