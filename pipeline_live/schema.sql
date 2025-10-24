-- This file should contain all code required to create & seed database tables.
-- This file contains all of the DDL SQL commands to create the database, tables and relationships for the museum
DROP DATABASE IF EXISTS museum;
CREATE DATABASE museum;

-- Connect to the museum database
\c museum;

-- Create lookup table for rating types
CREATE TABLE rating_types (
    rating_value INT PRIMARY KEY,
    rating_description TEXT NOT NULL
);

-- Create lookup table for button types
CREATE TABLE button_types (
    button_type_id INT PRIMARY KEY,
    button_description TEXT NOT NULL
);

-- Create exhibitions table (master data)
CREATE TABLE exhibitions (
    exhibition_id INT PRIMARY KEY,
    exhibition_name VARCHAR(255) NOT NULL,
    floor VARCHAR(10) NOT NULL,
    department VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    description TEXT
);

-- Create kiosk_interactions table (transactional data)
CREATE TABLE kiosk_interactions (
    interaction_id INT GENERATED ALWAYS AS IDENTITY,
    interaction_at TIMESTAMP NOT NULL,
    exhibition_id INT NOT NULL,
    rating_value INT CHECK (rating_value IS NULL OR rating_value BETWEEN 0 AND 5), -- Validate rating_value is in valid range (0-4)
    button_type_id INT CHECK (button_type_id IS NULL OR button_type_id BETWEEN 0 AND 1), -- Validate button_type_id is in valid range (0-1)

    PRIMARY KEY (interaction_id),
    FOREIGN KEY (exhibition_id) REFERENCES exhibitions(exhibition_id),
    FOREIGN KEY (rating_value) REFERENCES rating_types(rating_value),
    FOREIGN KEY (button_type_id) REFERENCES button_types(button_type_id),

    -- Ensure either rating OR button, not both or neither
    CHECK (
        (rating_value IS NOT NULL AND button_type_id IS NULL) OR
        (rating_value IS NULL AND button_type_id IS NOT NULL)
    )
    
);

-- Seed rating_types (master data)
INSERT INTO rating_types (rating_value, rating_description) VALUES
(0, 'Terrible'),
(1, 'Bad'),
(2, 'Neutral'),
(3, 'Good'),
(4, 'Amazing');

-- Seed button_types (master data)
INSERT INTO button_types (button_type_id, button_description) VALUES
(0, 'Assistance'),
(1, 'Emergency');

-- Exhibitions will be inserted next (we'll do this with Python)