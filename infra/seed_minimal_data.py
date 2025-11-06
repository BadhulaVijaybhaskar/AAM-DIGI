#!/usr/bin/env python3
"""
Minimal Test Data Seeder
Creates deterministic test data for AAM system validation
"""
import os
import asyncio
import asyncpg
from datetime import datetime, date, timedelta
import uuid

async def seed_data():
    """Seed minimal test data"""
    postgres_dsn = os.getenv("POSTGRES_DSN")
    if not postgres_dsn:
        print("❌ POSTGRES_DSN not set")
        return
    
    print("🌱 Seeding minimal test data...")
    
    try:
        conn = await asyncpg.connect(postgres_dsn)
        
        # Test campaign
        campaign_id = "550e8400-e29b-41d4-a716-446655440000"
        await conn.execute("""
            INSERT INTO campaigns (id, name, phase, start_date, end_date, budget_limit, status)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            ON CONFLICT (id) DO UPDATE SET
                name = EXCLUDED.name,
                updated_at = NOW()
        """, campaign_id, "Test Campaign", "active", 
            date.today(), date.today() + timedelta(days=30), 5000.0, "active")
        
        # Test lead
        lead_id = "550e8400-e29b-41d4-a716-446655440001"
        await conn.execute("""
            INSERT INTO leads (id, name, email_hash, source, status)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (id) DO UPDATE SET
                name = EXCLUDED.name,
                updated_at = NOW()
        """, lead_id, "Test User", "sha256:test_hash", "organic", "new")
        
        # Test proposal
        proposal_id = "550e8400-e29b-41d4-a716-446655440002"
        await conn.execute("""
            INSERT INTO proposals (id, agent, campaign_id, type, payload_json, risk_score, status)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            ON CONFLICT (id) DO UPDATE SET
                payload_json = EXCLUDED.payload_json,
                updated_at = NOW()
        """, proposal_id, "atom_content", campaign_id, "blog_post", 
            '{"topic": "AI Marketing", "length": "medium"}', 0.2, "pending")
        
        # Test budget entry
        await conn.execute("""
            INSERT INTO budget_ledger (date, campaign_id, amount_requested, amount_approved, source)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT DO NOTHING
        """, date.today(), campaign_id, 500.0, 500.0, "test_seed")
        
        await conn.close()
        print("✅ Test data seeded successfully")
        
    except Exception as e:
        print(f"❌ Failed to seed data: {e}")

def seed_data_sync():
    """Synchronous wrapper for seeding"""
    if os.getenv("DRY_RUN") == "true":
        print("🔄 DRY_RUN mode - skipping database seeding")
        return
    
    asyncio.run(seed_data())

if __name__ == "__main__":
    seed_data_sync()