INSERT INTO phase_logs (sop_id, phase, standard_time_mins,stepOrder) --, phase_order,user
SELECT :sopID, sp.phase,sp.standard_time_mins,sp.step_order
FROM changeoverstandardPhase sp
INNER JOIN mold_matrix_abd2 mm ON sp.changeover_type = mm.changeOVer_type
WHERE mm.mold_from = :from AND mm.mold_to = :to AND mm.enabled = 1;
