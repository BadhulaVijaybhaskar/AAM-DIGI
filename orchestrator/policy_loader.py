"""
Policy Loader - Load and enforce AAM system policies
Reads AAM_SYSTEM_POLICY_UNIFIED_v1.0.1.md and provides policy status
"""
import os
from datetime import datetime
from typing import Dict, List

class PolicyLoader:
    def __init__(self):
        self.mode = os.getenv("POLICY_MODE", "internal")
        self.loaded_at = datetime.utcnow()
        self.enforced_policies = ["P-1", "P-2", "P-3", "P-4", "P-6"]
        self.policy_config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load policy configuration"""
        # In real implementation, would read AAM_SYSTEM_POLICY_UNIFIED_v1.0.1.md
        # For now, return basic policy structure
        
        base_policies = {
            "P-1": {
                "name": "Data Privacy",
                "description": "Use synthetic data, customer_hash for identifiers",
                "enforced": True
            },
            "P-2": {
                "name": "Security",
                "description": "Secrets in Vault, no hardcoded credentials",
                "enforced": True
            },
            "P-3": {
                "name": "Budget Control",
                "description": "BudgetEnforcer validates all spend requests",
                "enforced": True
            },
            "P-4": {
                "name": "Observability",
                "description": "Health/metrics endpoints required",
                "enforced": True
            },
            "P-6": {
                "name": "Performance",
                "description": "Response times < 5s (internal target)",
                "enforced": True
            }
        }
        
        if self.mode == "marketplace":
            # Add marketplace-specific policies
            base_policies.update({
                "P-5": {
                    "name": "Multi-tenant Isolation",
                    "description": "Full tenant isolation with RLS",
                    "enforced": True
                },
                "P-7": {
                    "name": "Audit Trail",
                    "description": "Complete audit logging for all actions",
                    "enforced": True
                },
                "P-8": {
                    "name": "AI Ethics",
                    "description": "Bias detection and fairness checks",
                    "enforced": True
                }
            })
        
        return {
            "mode": self.mode,
            "policies": base_policies,
            "loaded_at": self.loaded_at.isoformat()
        }
    
    def status(self) -> Dict:
        """Get current policy status"""
        return {
            "mode": self.mode,
            "enforced_policies": self.enforced_policies,
            "loaded_at": self.loaded_at.isoformat(),
            "total_policies": len(self.policy_config.get("policies", {})),
            "active_policies": len([p for p in self.policy_config.get("policies", {}).values() if p.get("enforced")])
        }
    
    def validate_policy_compliance(self, action: str, context: Dict) -> Dict:
        """Validate if action complies with policies"""
        violations = []
        
        # P-3: Budget validation required
        if action in ["execute_campaign", "approve_spend"] and "budget_check" not in context:
            violations.append("P-3: Budget validation required")
        
        # P-2: No hardcoded secrets
        if "credentials" in context and any(
            key in str(context["credentials"]).lower() 
            for key in ["password", "secret", "key", "token"]
        ):
            violations.append("P-2: Hardcoded credentials detected")
        
        # P-1: PII protection
        if "user_data" in context and any(
            field in context["user_data"] 
            for field in ["email", "phone", "address"]
        ):
            violations.append("P-1: PII data should be hashed")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "action": action,
            "checked_at": datetime.utcnow().isoformat()
        }
    
    def get_policy_details(self, policy_id: str) -> Dict:
        """Get details for specific policy"""
        policies = self.policy_config.get("policies", {})
        if policy_id not in policies:
            return {"error": f"Policy {policy_id} not found"}
        
        return policies[policy_id]