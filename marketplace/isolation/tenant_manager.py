#!/usr/bin/env python3
"""
Tenant Manager - Multi-tenant isolation and resource management
"""
import os
import uuid
from typing import Dict, Any, List, Optional
import asyncpg
from datetime import datetime

class TenantManager:
    def __init__(self):
        self.db_pool = None
    
    async def initialize(self, db_pool: asyncpg.Pool):
        """Initialize tenant manager with database pool"""
        self.db_pool = db_pool
    
    async def create_tenant(self, name: str, email: str, plan: str = "basic") -> Dict[str, Any]:
        """Create new tenant"""
        
        tenant_id = str(uuid.uuid4())
        api_key = f"aam_{uuid.uuid4().hex[:16]}"
        
        tenant_data = {
            "id": tenant_id,
            "name": name,
            "email": email,
            "plan": plan,
            "api_key": api_key,
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "limits": self._get_plan_limits(plan)
        }
        
        if self.db_pool:
            async with self.db_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO tenants (id, name, email, plan, api_key, status, created_at, limits)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                """, tenant_id, name, email, plan, api_key, "active", 
                    datetime.utcnow(), str(tenant_data["limits"]))
        
        return tenant_data
    
    async def get_tenant(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Get tenant by ID"""
        
        if not self.db_pool:
            return self._mock_tenant(tenant_id)
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT * FROM tenants WHERE id = $1
            """, tenant_id)
            
            if row:
                return dict(row)
            return None
    
    async def get_tenant_by_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Get tenant by API key"""
        
        if not self.db_pool:
            return self._mock_tenant("mock-tenant-123")
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT * FROM tenants WHERE api_key = $1 AND status = 'active'
            """, api_key)
            
            if row:
                return dict(row)
            return None
    
    async def check_limits(self, tenant_id: str, resource_type: str, amount: int = 1) -> Dict[str, Any]:
        """Check if tenant can use resource within limits"""
        
        tenant = await self.get_tenant(tenant_id)
        if not tenant:
            return {"allowed": False, "reason": "Tenant not found"}
        
        limits = tenant.get("limits", {})
        if isinstance(limits, str):
            import json
            limits = json.loads(limits)
        
        # Check specific resource limits
        resource_limit = limits.get(resource_type, {})
        if not resource_limit:
            return {"allowed": True, "reason": "No limit set"}
        
        # Get current usage
        current_usage = await self._get_current_usage(tenant_id, resource_type)
        
        max_allowed = resource_limit.get("max", float('inf'))
        if current_usage + amount > max_allowed:
            return {
                "allowed": False,
                "reason": f"Limit exceeded: {current_usage + amount} > {max_allowed}",
                "current_usage": current_usage,
                "limit": max_allowed
            }
        
        return {
            "allowed": True,
            "current_usage": current_usage,
            "limit": max_allowed,
            "remaining": max_allowed - current_usage - amount
        }
    
    async def record_usage(self, tenant_id: str, resource_type: str, amount: int = 1, metadata: Dict = None):
        """Record resource usage for tenant"""
        
        usage_id = str(uuid.uuid4())
        
        if self.db_pool:
            async with self.db_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO tenant_usage (id, tenant_id, resource_type, amount, metadata, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                """, usage_id, tenant_id, resource_type, amount, 
                    str(metadata or {}), datetime.utcnow())
        
        return usage_id
    
    async def _get_current_usage(self, tenant_id: str, resource_type: str) -> int:
        """Get current usage for resource type"""
        
        if not self.db_pool:
            return 0
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT COALESCE(SUM(amount), 0) as total_usage
                FROM tenant_usage 
                WHERE tenant_id = $1 AND resource_type = $2
                AND created_at >= NOW() - INTERVAL '1 month'
            """, tenant_id, resource_type)
            
            return int(row["total_usage"]) if row else 0
    
    def _get_plan_limits(self, plan: str) -> Dict[str, Any]:
        """Get limits for plan"""
        
        plan_limits = {
            "basic": {
                "executions": {"max": 100, "period": "month"},
                "api_calls": {"max": 1000, "period": "month"},
                "connectors": {"max": 3, "period": "total"}
            },
            "pro": {
                "executions": {"max": 1000, "period": "month"},
                "api_calls": {"max": 10000, "period": "month"},
                "connectors": {"max": 10, "period": "total"}
            },
            "enterprise": {
                "executions": {"max": 10000, "period": "month"},
                "api_calls": {"max": 100000, "period": "month"},
                "connectors": {"max": -1, "period": "total"}  # Unlimited
            }
        }
        
        return plan_limits.get(plan, plan_limits["basic"])
    
    def _mock_tenant(self, tenant_id: str) -> Dict[str, Any]:
        """Mock tenant for testing"""
        
        return {
            "id": tenant_id,
            "name": "Mock Tenant",
            "email": "mock@example.com",
            "plan": "basic",
            "api_key": "aam_mock_api_key_123",
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "limits": self._get_plan_limits("basic")
        }
    
    async def list_tenants(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """List all tenants"""
        
        if not self.db_pool:
            return [self._mock_tenant("mock-tenant-1")]
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, name, email, plan, status, created_at
                FROM tenants 
                ORDER BY created_at DESC
                LIMIT $1 OFFSET $2
            """, limit, offset)
            
            return [dict(row) for row in rows]
    
    async def update_tenant_plan(self, tenant_id: str, new_plan: str) -> Dict[str, Any]:
        """Update tenant plan"""
        
        new_limits = self._get_plan_limits(new_plan)
        
        if self.db_pool:
            async with self.db_pool.acquire() as conn:
                await conn.execute("""
                    UPDATE tenants 
                    SET plan = $1, limits = $2, updated_at = $3
                    WHERE id = $4
                """, new_plan, str(new_limits), datetime.utcnow(), tenant_id)
        
        return {
            "tenant_id": tenant_id,
            "new_plan": new_plan,
            "new_limits": new_limits,
            "updated_at": datetime.utcnow().isoformat()
        }

# Global tenant manager instance
tenant_manager = TenantManager()