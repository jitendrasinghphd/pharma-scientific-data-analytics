WITH audit AS (
 SELECT *, COUNT(*) OVER(PARTITION BY Subject,Time)>1 AS repeated_key,
 (Time=0 AND conc>0) AS check_baseline,
 (conc<0 OR Time<0 OR Dose<=0 OR Wt<=0) AS invalid_range,
 (Subject IS NULL OR Time IS NULL OR conc IS NULL OR Dose IS NULL OR Wt IS NULL) AS incomplete
 FROM raw
)
SELECT *,max(coalesce(check_baseline,0),repeated_key,coalesce(invalid_range,0),incomplete) AS review
FROM audit ORDER BY Subject,Time
