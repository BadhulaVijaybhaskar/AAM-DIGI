#!/bin/bash
# AAM Database Migration Runner
set -e

echo "🔄 Starting AAM database migrations..."

# Check if POSTGRES_DSN is set
if [ -z "$POSTGRES_DSN" ]; then
    echo "❌ POSTGRES_DSN environment variable not set"
    exit 1
fi

# Run migrations in order
MIGRATION_DIR="/aam/infra/migrations"
if [ ! -d "$MIGRATION_DIR" ]; then
    MIGRATION_DIR="./migrations"
fi

echo "📁 Looking for migrations in: $MIGRATION_DIR"

for migration in "$MIGRATION_DIR"/*.sql; do
    if [ -f "$migration" ]; then
        echo "🔄 Running migration: $(basename "$migration")"
        psql "$POSTGRES_DSN" -f "$migration"
        echo "✅ Completed: $(basename "$migration")"
    fi
done

echo "✅ All migrations completed successfully"