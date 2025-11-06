#!/usr/bin/env python3
"""
Rollback Manager - Handles rollback of executed proposals
"""
import os
import uuid
import json
import aiohttp
from typing import Dict, Any
import asyncpg

class RollbackManager:
    def __init__(self):
        self.crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    
    async def rollback(self, execution_id: str, user_id: str, reason: str) -> Dict[str, Any]:
        """Rollback an execution"""
        
        # Get execution details
        execution = await self._get_execution(execution_id)
        if not execution:
            raise Exception("Execution not found")
        
        if execution["status"] != "completed":
            raise Exception(f"Cannot rollback execution with status: {execution['status']}")
        
        # Get proposal to determine rollback strategy
        proposal = await self._get_proposal(execution["proposal_id"])
        if not proposal:
            raise Exception("Associated proposal not found")
        
        # Perform rollback based on type
        rollback_id = str(uuid.uuid4())
        
        if proposal["type"] in ["google_ads_campaign", "meta_ads_campaign", "linkedin_ads_campaign"]:
            result = await self._rollback_ads_campaign(execution, proposal, rollback_id)
        elif proposal["type"] in ["blog_post", "article"]:
            result = await self._rollback_content(execution, proposal, rollback_id)
        elif proposal["type"] in ["social_post"]:
            result = await self._rollback_social(execution, proposal, rollback_id)
        else:
            raise Exception(f"Rollback not supported for type: {proposal['type']}")
        
        return {
            "rollback_id": rollback_id,
            "execution_id": execution_id,
            "success": result["success"],
            "message": result.get("message", "Rollback completed"),
            "actions_taken": result.get("actions", [])
        }
    
    async def _get_execution(self, execution_id: str) -> Dict[str, Any]:
        """Get execution details from database"""
        # In real implementation, this would query the database
        # For now, return mock data
        return {
            "id": execution_id,
            "proposal_id": "mock-proposal-id",
            "status": "completed",
            "external_ids": {"campaign_id": "mock-campaign-123"},
            "started_at": "2024-01-01T00:00:00Z",
            "finished_at": "2024-01-01T00:05:00Z"
        }
    
    async def _get_proposal(self, proposal_id: str) -> Dict[str, Any]:
        """Get proposal details"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.crm_url}/crm/proposals/{proposal_id}") as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
        except Exception as e:
            print(f"Failed to fetch proposal: {e}")
            return None
    
    async def _rollback_ads_campaign(self, execution: Dict, proposal: Dict, rollback_id: str) -> Dict[str, Any]:
        """Rollback ads campaign"""
        
        external_ids = execution.get("external_ids", {})
        actions = []
        
        # Pause campaign
        if "campaign_id" in external_ids:
            campaign_id = external_ids["campaign_id"]
            # Mock API call to pause campaign
            actions.append(f"Paused campaign {campaign_id}")
        
        # Set budget to 0
        if "campaign_id" in external_ids:
            actions.append(f"Set budget to $0 for campaign {campaign_id}")
        
        # Archive ad groups
        if "ad_group_id" in external_ids:
            ad_group_id = external_ids["ad_group_id"]
            actions.append(f"Archived ad group {ad_group_id}")
        
        return {
            "success": True,
            "message": f"Ads campaign rollback completed",
            "actions": actions,
            "platform": self._get_platform_from_type(proposal["type"])
        }
    
    async def _rollback_content(self, execution: Dict, proposal: Dict, rollback_id: str) -> Dict[str, Any]:
        """Rollback content publishing"""
        
        external_ids = execution.get("external_ids", {})
        actions = []
        
        # Unpublish content
        if "post_id" in external_ids:
            post_id = external_ids["post_id"]
            actions.append(f"Unpublished post {post_id}")
        
        # Remove from search index
        if "url" in external_ids:
            url = external_ids["url"]
            actions.append(f"Removed from search index: {url}")
        
        return {
            "success": True,
            "message": "Content rollback completed",
            "actions": actions,
            "platform": "content_cms"
        }
    
    async def _rollback_social(self, execution: Dict, proposal: Dict, rollback_id: str) -> Dict[str, Any]:
        """Rollback social media posting"""
        
        external_ids = execution.get("external_ids", {})
        actions = []
        
        # Delete social post
        if "post_id" in external_ids:
            post_id = external_ids["post_id"]
            platform = external_ids.get("platform", "unknown")
            actions.append(f"Deleted post {post_id} from {platform}")
        
        return {
            "success": True,
            "message": "Social media rollback completed",
            "actions": actions,
            "platform": "social_media"
        }
    
    def _get_platform_from_type(self, proposal_type: str) -> str:
        """Get platform name from proposal type"""
        platform_map = {
            "google_ads_campaign": "google_ads",
            "meta_ads_campaign": "meta_ads", 
            "linkedin_ads_campaign": "linkedin_ads"
        }
        return platform_map.get(proposal_type, "unknown")