WITH checks AS (
 SELECT rowid AS source_row, *,
   COUNT(*) OVER (PARTITION BY site, sample) > 1 AS duplicate_key,
   reading IS NULL AS missing_value,
   COALESCE(reading < 0, 0) AS negative,
   COALESCE(unit NOT IN ('ng/mL','µg/L'), 1) AS bad_unit,
   COALESCE(date(collected, '+0 days') != collected, 1) AS bad_date
 FROM raw
)
SELECT *, MAX(duplicate_key,missing_value,negative,bad_unit,bad_date) AS flagged,
 CASE WHEN bad_unit=0 AND negative=0 THEN reading END AS ng_per_ml
FROM checks ORDER BY source_row;
