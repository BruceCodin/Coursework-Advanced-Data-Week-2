-- Remove all kiosk interaction data
TRUNCATE TABLE kiosk_interactions RESTART IDENTITY CASCADE;

-- Verify it's empty
SELECT COUNT(*) as remaining_interactions FROM kiosk_interactions;