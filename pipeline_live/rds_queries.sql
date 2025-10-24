-- See how many assisstances and emergencies per exhibit 

SELECT 
    exhibition_id,
    SUM(CASE WHEN button_type_id = 0 THEN 1 ELSE 0 END) AS assistance_count,
    SUM(CASE WHEN button_type_id = 1 THEN 1 ELSE 0 END) AS emergency_count
FROM kiosk_interactions
GROUP BY exhibition_id
ORDER BY exhibition_id;