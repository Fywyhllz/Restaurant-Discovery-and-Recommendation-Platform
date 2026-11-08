-- Add optional user-reported per-person spending and recommended dishes.
-- Safe for existing review rows; original CSV files remain unchanged.
ALTER TABLE review ADD COLUMN IF NOT EXISTS spend_per_person NUMERIC(10,2)
    CHECK (spend_per_person > 0 AND spend_per_person <= 100000);
ALTER TABLE review ADD COLUMN IF NOT EXISTS recommended_dishes VARCHAR(500);
