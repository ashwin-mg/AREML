UPDATE EmployeeTable
SET NAME = :name,
    DEPARTMENT = :department,
    GRADE = :grade,
    PHONENO = :phoneNo,
    EMAIL = :email,
    REMARKS = :remarks,
    SUBDIVISION = :subdivision
WHERE EMPNO = :empNo;
