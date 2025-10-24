#!/bin/bash

# Database connection details
DB_HOST="c20-bruce-museum-database.c57vkec7dkkx.eu-west-2.rds.amazonaws.com"
DB_PORT="5432"
DB_NAME="museum"
DB_USER="postgres"

echo "🗑️  Resetting kiosk interactions data..."

# Connect to database and truncate the kiosk_interactions table
psql -h $DB_HOST -p $DB_PORT -d $DB_NAME -U $DB_USER -f truncate_database.sql

echo "✅ Database reset complete!"
echo "   - Kiosk interactions: DELETED"
echo "   - Exhibitions: PRESERVED"
echo "   - Rating types: PRESERVED"
echo "   - Button types: PRESERVED"