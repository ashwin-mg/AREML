SELECT KPIInstanceKey FROM KPI_Instance WHERE 
KPIInstanceEntityKey like '%'+:entityKey+'%' AND
UPPER(KPIDefinitionKey) = UPPER(:kpiDefinitionKey)