#!/usr/bin/env python3
"""
Environment Variable Validation
Validates required environment variables and fails fast if missing
"""
import os
import sys

REQUIRED_ENVS = [
    "POSTGRES_DSN",
    "REDIS_URL", 
    "VAULT_ADDR",
    "VAULT_TOKEN",
    "JWT_SECRET",
    "POLICY_MODE"
]

OPTIONAL_ENVS = [
    "DRY_RUN",
    "MONTHLY_BUDGET_CAP",
    "SEED_TOKEN"
]

def validate_env():
    """Validate environment variables"""
    missing = []
    present = []
    
    print("🔍 Validating environment variables...")
    
    for env in REQUIRED_ENVS:
        if os.getenv(env):
            present.append(env)
            print(f"✅ {env}: {'*' * min(len(os.getenv(env)), 8)}")
        else:
            missing.append(env)
            print(f"❌ {env}: MISSING")
    
    for env in OPTIONAL_ENVS:
        value = os.getenv(env)
        if value:
            print(f"ℹ️  {env}: {value}")
        else:
            print(f"⚪ {env}: not set (optional)")
    
    if missing:
        print(f"\n❌ BLOCKED: Missing required environment variables: {missing}")
        print("\n💡 Copy infra/secrets.example to .env and fill in values")
        
        # In DRY_RUN mode, warn but don't exit
        if os.getenv("DRY_RUN") == "true":
            print("⚠️  Running in DRY_RUN mode - continuing with warnings")
            return True
        else:
            sys.exit(1)
    
    print(f"\n✅ All {len(REQUIRED_ENVS)} required environment variables present")
    return True

if __name__ == "__main__":
    validate_env()