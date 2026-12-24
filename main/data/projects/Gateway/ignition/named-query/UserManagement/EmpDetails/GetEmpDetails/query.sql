select EmpNo,
EmpStatus, 
Title, 
Name, 
Department, 
Grade, 
PhoneNo, 
Email, 
Remarks 
FROM EMPMASTER_ABD2
where subDivision = :plant and active = 1
