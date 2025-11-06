#!/usr/bin/env python3
"""
Billing Engine - Usage tracking and billing calculations
"""
import os
from typing import Dict, Any, List
from datetime import datetime, timedelta
import asyncpg

class BillingEngine:
    def __init__(self):
        self.db_pool = None
        self.pricing_rules = self._load_pricing_rules()
    
    async def initialize(self, db_pool: asyncpg.Pool):
        """Initialize billing engine with database pool"""
        self.db_pool = db_pool
    
    def _load_pricing_rules(self) -> Dict[str, Dict]:
        """Load pricing rules for connectors"""
        
        return {
            "google_ads": {
                "model": "usage",
                "rate": 0.02,
                "unit": "per_click",
                "minimum": 5.00
            },
            "meta_ads": {
                "model": "usage", 
                "rate": 0.015,
                "unit": "per_impression",
                "minimum": 5.00
            },
            "linkedin_organic": {
                "model": "subscription",
                "rate": 29.99,
                "unit": "per_month",
                "minimum": 0
            },
            "openai": {
                "model": "usage",
                "rate": 0.001,
                "unit": "per_token",
                "minimum": 1.00
            },
            "brevo": {
                "model": "usage",
                "rate": 0.001,
                "unit": "per_email",
                "minimum": 2.00
            }
        }
    
    async def calculate_usage_cost(self, tenant_id: str, connector_id: str, usage_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cost for usage"""
        
        pricing = self.pricing_rules.get(connector_id)
        if not pricing:
            return {"cost": 0, "error": "No pricing rule found"}
        
        if pricing["model"] == "subscription":
            # Subscription billing handled separately
            return {"cost": 0, "message": "Subscription billing"}
        
        # Usage-based billing
        usage_amount = usage_data.get("amount", 0)
        unit_cost = pricing["rate"]
        
        total_cost = usage_amount * unit_cost
        minimum_cost = pricing.get("minimum", 0)
        
        final_cost = max(total_cost, minimum_cost)
        
        return {
            "cost": round(final_cost, 4),
            "usage_amount": usage_amount,
            "unit_cost": unit_cost,
            "minimum_applied": final_cost == minimum_cost,
            "connector_id": connector_id,
            "tenant_id": tenant_id
        }
    
    async def record_usage_billing(self, tenant_id: str, connector_id: str, usage_data: Dict[str, Any]) -> str:
        """Record usage and calculate billing"""
        
        cost_calculation = await self.calculate_usage_cost(tenant_id, connector_id, usage_data)
        
        billing_id = f"bill_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{tenant_id[:8]}"
        
        billing_record = {
            "id": billing_id,
            "tenant_id": tenant_id,
            "connector_id": connector_id,
            "billing_type": "usage",
            "amount": cost_calculation["cost"],
            "usage_data": usage_data,
            "calculation": cost_calculation,
            "created_at": datetime.utcnow()
        }
        
        if self.db_pool:
            async with self.db_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO billing_records (id, tenant_id, connector_id, billing_type, amount, usage_data, calculation, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                """, billing_id, tenant_id, connector_id, "usage", cost_calculation["cost"],
                    str(usage_data), str(cost_calculation), datetime.utcnow())
        
        return billing_id
    
    async def generate_monthly_invoice(self, tenant_id: str, month: str = None) -> Dict[str, Any]:
        """Generate monthly invoice for tenant"""
        
        if not month:
            month = datetime.utcnow().strftime("%Y-%m")
        
        if not self.db_pool:
            return self._mock_invoice(tenant_id, month)
        
        # Get billing records for the month
        start_date = datetime.strptime(f"{month}-01", "%Y-%m-%d")
        end_date = start_date + timedelta(days=32)
        end_date = end_date.replace(day=1) - timedelta(days=1)
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT connector_id, SUM(amount) as total_amount, COUNT(*) as usage_count
                FROM billing_records 
                WHERE tenant_id = $1 
                AND created_at >= $2 
                AND created_at <= $3
                GROUP BY connector_id
            """, tenant_id, start_date, end_date)
            
            line_items = []
            total_amount = 0
            
            for row in rows:
                connector_id = row["connector_id"]
                amount = float(row["total_amount"])
                usage_count = row["usage_count"]
                
                pricing = self.pricing_rules.get(connector_id, {})
                
                line_items.append({
                    "connector_id": connector_id,
                    "connector_name": connector_id.replace("_", " ").title(),
                    "usage_count": usage_count,
                    "unit_price": pricing.get("rate", 0),
                    "amount": amount,
                    "billing_model": pricing.get("model", "usage")
                })
                
                total_amount += amount
            
            # Add subscription fees
            subscription_fees = await self._calculate_subscription_fees(tenant_id, month)
            total_amount += subscription_fees["amount"]
            
            if subscription_fees["amount"] > 0:
                line_items.append(subscription_fees)
            
            invoice = {
                "invoice_id": f"INV-{tenant_id[:8]}-{month}",
                "tenant_id": tenant_id,
                "month": month,
                "line_items": line_items,
                "subtotal": round(total_amount, 2),
                "tax": round(total_amount * 0.08, 2),  # 8% tax
                "total": round(total_amount * 1.08, 2),
                "generated_at": datetime.utcnow().isoformat(),
                "due_date": (datetime.utcnow() + timedelta(days=30)).isoformat()
            }
            
            return invoice
    
    async def _calculate_subscription_fees(self, tenant_id: str, month: str) -> Dict[str, Any]:
        """Calculate subscription fees for the month"""
        
        if not self.db_pool:
            return {"amount": 0, "subscriptions": []}
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT DISTINCT connector_id
                FROM connector_installs 
                WHERE tenant_id = $1 AND status = 'active'
            """, tenant_id)
            
            subscription_amount = 0
            subscriptions = []
            
            for row in rows:
                connector_id = row["connector_id"]
                pricing = self.pricing_rules.get(connector_id, {})
                
                if pricing.get("model") == "subscription":
                    monthly_fee = pricing.get("rate", 0)
                    subscription_amount += monthly_fee
                    
                    subscriptions.append({
                        "connector_id": connector_id,
                        "monthly_fee": monthly_fee
                    })
            
            return {
                "connector_id": "subscriptions",
                "connector_name": "Subscription Fees",
                "usage_count": len(subscriptions),
                "amount": subscription_amount,
                "billing_model": "subscription",
                "subscriptions": subscriptions
            }
    
    def _mock_invoice(self, tenant_id: str, month: str) -> Dict[str, Any]:
        """Generate mock invoice for testing"""
        
        return {
            "invoice_id": f"INV-{tenant_id[:8]}-{month}",
            "tenant_id": tenant_id,
            "month": month,
            "line_items": [
                {
                    "connector_id": "google_ads",
                    "connector_name": "Google Ads",
                    "usage_count": 150,
                    "unit_price": 0.02,
                    "amount": 3.00,
                    "billing_model": "usage"
                },
                {
                    "connector_id": "openai",
                    "connector_name": "OpenAI GPT",
                    "usage_count": 5000,
                    "unit_price": 0.001,
                    "amount": 5.00,
                    "billing_model": "usage"
                }
            ],
            "subtotal": 8.00,
            "tax": 0.64,
            "total": 8.64,
            "generated_at": datetime.utcnow().isoformat(),
            "due_date": (datetime.utcnow() + timedelta(days=30)).isoformat()
        }
    
    async def get_tenant_billing_summary(self, tenant_id: str, days: int = 30) -> Dict[str, Any]:
        """Get billing summary for tenant"""
        
        if not self.db_pool:
            return {
                "tenant_id": tenant_id,
                "total_amount": 15.50,
                "period_days": days,
                "top_connectors": [
                    {"connector_id": "google_ads", "amount": 8.50},
                    {"connector_id": "openai", "amount": 7.00}
                ]
            }
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        async with self.db_pool.acquire() as conn:
            # Total amount
            total_row = await conn.fetchrow("""
                SELECT COALESCE(SUM(amount), 0) as total_amount
                FROM billing_records 
                WHERE tenant_id = $1 AND created_at >= $2
            """, tenant_id, start_date)
            
            # Top connectors
            connector_rows = await conn.fetch("""
                SELECT connector_id, SUM(amount) as amount
                FROM billing_records 
                WHERE tenant_id = $1 AND created_at >= $2
                GROUP BY connector_id
                ORDER BY amount DESC
                LIMIT 5
            """, tenant_id, start_date)
            
            return {
                "tenant_id": tenant_id,
                "total_amount": float(total_row["total_amount"]),
                "period_days": days,
                "top_connectors": [
                    {"connector_id": row["connector_id"], "amount": float(row["amount"])}
                    for row in connector_rows
                ]
            }

# Global billing engine instance
billing_engine = BillingEngine()