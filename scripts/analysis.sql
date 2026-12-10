-- SQLite-compatible example. Import the published CSV as complaints first.
-- Unit: complaint record, not person or confirmed incident.
SELECT substr(date_received,1,7) AS received_month,
       product,
       count(*) AS complaints,
       sum(CASE WHEN timely='Yes' THEN 1 ELSE 0 END) AS timely_yes,
       sum(CASE WHEN timely IN ('Yes','No') THEN 1 ELSE 0 END) AS known_timeliness,
       round(100.0*sum(CASE WHEN timely='Yes' THEN 1 ELSE 0 END)/
         nullif(sum(CASE WHEN timely IN ('Yes','No') THEN 1 ELSE 0 END),0),2) AS timely_pct
FROM complaints
GROUP BY substr(date_received,1,7),product
ORDER BY received_month,complaints DESC;
