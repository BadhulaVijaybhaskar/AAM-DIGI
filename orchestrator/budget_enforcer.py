"""
Budget Enforcer - Core budget validation and enforcement
Enforces ₹15,000/month marketing cap with daily limits
"""
import os
from datetime import datetime, date
from typing import Dict, Optional
from dataclasses import dataclass

@dataclass
class BudgetValidationResult:
    approved: bool
    reason: str
    remaining_daily: float = 0
    remaining_monthly: float = 0

class BudgetEnforcer:
    def __init__(self, monthly_cap: float = 15000):
        self.monthly_cap = monthly_cap
        self.daily_cap = monthly_cap / 30  # Simple daily allocation
        
    def validate_spend(
        self, 
        proposal_id: str, 
        requested_amount: float,
        current_daily_spend: float = 0,
        current_monthly_spend: float = 0
    ) -> Dict:
        """
        Validate if spend request is within budget limits
        Returns approval decision with reasoning
        """
        
        # Check daily limit
        if current_daily_spend + requested_amount > self.daily_cap:
            return {
                "approved": False,
                "reason": f"Request ₹{requested_amount} would exceed daily cap ₹{self.daily_cap}. Current daily spend: ₹{current_daily_spend}",
                "remaining_daily": max(0, self.daily_cap - current_daily_spend),
                "remaining_monthly": max(0, self.monthly_cap - current_monthly_spend),
                "proposal_id": proposal_id
            }
        
        # Check monthly limit
        if current_monthly_spend + requested_amount > self.monthly_cap:
            return {
                "approved": False,
                "reason": f"Request ₹{requested_amount} would exceed monthly cap ₹{self.monthly_cap}. Current monthly spend: ₹{current_monthly_spend}",
                "remaining_daily": max(0, self.daily_cap - current_daily_spend),
                "remaining_monthly": max(0, self.monthly_cap - current_monthly_spend),
                "proposal_id": proposal_id
            }
        
        # Approve request
        return {
            "approved": True,
            "reason": "Within budget limits",
            "remaining_daily": self.daily_cap - current_daily_spend - requested_amount,
            "remaining_monthly": self.monthly_cap - current_monthly_spend - requested_amount,
            "approved_amount": requested_amount,
            "proposal_id": proposal_id
        }
    
    def get_budget_status(self, current_daily_spend: float = 0, current_monthly_spend: float = 0) -> Dict:
        """Get current budget status"""
        return {
            "monthly_cap": self.monthly_cap,
            "daily_cap": self.daily_cap,
            "current_daily_spend": current_daily_spend,
            "current_monthly_spend": current_monthly_spend,
            "remaining_daily": max(0, self.daily_cap - current_daily_spend),
            "remaining_monthly": max(0, self.monthly_cap - current_monthly_spend),
            "daily_utilization": (current_daily_spend / self.daily_cap) * 100,
            "monthly_utilization": (current_monthly_spend / self.monthly_cap) * 100,
            "status": "healthy" if current_monthly_spend < self.monthly_cap * 0.8 else "warning"
        }
    
    def emergency_pause_check(self, current_monthly_spend: float) -> bool:
        """Check if emergency pause is needed (95% of monthly budget used)"""
        return current_monthly_spend >= (self.monthly_cap * 0.95)
    
    def calculate_remaining_days_budget(self, current_monthly_spend: float) -> float:
        """Calculate budget available for remaining days in month"""
        today = date.today()
        days_in_month = 30  # Simplified
        days_remaining = days_in_month - today.day
        
        if days_remaining <= 0:
            return 0
        
        remaining_monthly = max(0, self.monthly_cap - current_monthly_spend)
        return remaining_monthly / days_remaining