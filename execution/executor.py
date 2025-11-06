#!/usr/bin/env python3
"""
Proposal Executor - Deploys proposals to external platforms
"""
import os
import json
import aiohttp
from typing import Dict, Any

class ProposalExecutor:
    def __init__(self):
        self.crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
        self.connectors = {
            "google_ads": "http://localhost:8010",
            "meta_ads": "http://localhost:8011", 
            "linkedin_ads": "http://localhost:8012",
            "blog_post": "http://localhost:8020",
            "social_post": "http://localhost:8021"
        }
    
    async def execute_with_connectors(self, proposal_id: str, execution_id: str, mode: str = "live", connector_registry=None) -> Dict[str, Any]:
        """Execute a proposal using real platform connectors"""
        
        # Get proposal details
        proposal = await self._get_proposal(proposal_id)
        if not proposal:
            return {"success": False, "error": "Proposal not found"}
        
        if mode == "dry_run":
            platform = self._determine_platform(proposal["type"])
            return {
                "success": True,
                "platform": platform,
                "external_ids": {"dry_run_id": f"dry-{execution_id[:8]}"},
                "message": f"Dry run completed for {platform}"
            }
        
        if not connector_registry:
            return await self.execute(proposal_id, execution_id, mode)
        
        platform = self._determine_platform(proposal["type"])
        if not platform:
            return {"success": False, "error": f"No platform handler for {proposal['type']}"}
        
        try:
            result = await connector_registry.execute_proposal(platform, proposal)
            result["execution_id"] = execution_id
            return result
        except Exception as e:
            return {"success": False, "error": f"Connector execution failed: {str(e)}"}
    
    async def execute(self, proposal_id: str, execution_id: str, mode: str = "live") -> Dict[str, Any]:
        """Execute a proposal by deploying to appropriate platform (fallback method)"""
        
        # Get proposal details
        proposal = await self._get_proposal(proposal_id)
        if not proposal:
            return {"success": False, "error": "Proposal not found"}
        
        platform = self._determine_platform(proposal["type"])
        if not platform:
            return {"success": False, "error": f"No platform handler for {proposal['type']}"}
        
        # Execute based on type
        if proposal["type"] in ["google_ads_campaign", "meta_ads_campaign", "linkedin_ads_campaign"]:
            return await self._execute_ads_campaign(proposal, execution_id, mode)
        elif proposal["type"] in ["blog_post", "article"]:
            return await self._execute_content(proposal, execution_id, mode)
        elif proposal["type"] in ["social_post"]:
            return await self._execute_social(proposal, execution_id, mode)
        else:
            return {"success": False, "error": f"Unknown proposal type: {proposal['type']}"}
    
    async def _get_proposal(self, proposal_id: str) -> Dict[str, Any]:
        """Fetch proposal details from CRM"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.crm_url}/crm/proposals/{proposal_id}") as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
        except Exception as e:
            print(f"Failed to fetch proposal: {e}")
            return None
    
    def _determine_platform(self, proposal_type: str) -> str:
        """Determine which platform to deploy to"""
        platform_map = {
            "google_ads_campaign": "google_ads",
            "meta_ads_campaign": "meta_ads",
            "linkedin_ads_campaign": "linkedin_ads",
            "blog_post": "blog_post",
            "article": "blog_post",
            "social_post": "social_post"
        }
        return platform_map.get(proposal_type)
    
    async def _execute_ads_campaign(self, proposal: Dict, execution_id: str, mode: str) -> Dict[str, Any]:
        """Execute ads campaign deployment"""
        
        if mode == "dry_run":
            return {
                "success": True,
                "platform": self._determine_platform(proposal["type"]),
                "external_ids": {"campaign_id": f"dry-run-{execution_id[:8]}"},
                "message": "Dry run completed"
            }
        
        payload = proposal["payload_json"]
        platform = self._determine_platform(proposal["type"])
        
        # Mock deployment for now
        external_campaign_id = f"{platform}-{execution_id[:8]}"
        
        return {
            "success": True,
            "platform": platform,
            "external_ids": {
                "campaign_id": external_campaign_id,
                "ad_group_id": f"ag-{execution_id[:8]}"
            },
            "message": f"Campaign deployed to {platform}",
            "budget": payload.get("budget", 0),
            "status": "active"
        }
    
    async def _execute_content(self, proposal: Dict, execution_id: str, mode: str) -> Dict[str, Any]:
        """Execute content publishing"""
        
        if mode == "dry_run":
            return {
                "success": True,
                "platform": "content_cms",
                "external_ids": {"post_id": f"dry-run-{execution_id[:8]}"},
                "message": "Dry run completed"
            }
        
        payload = proposal["payload_json"]
        
        # Mock content publishing
        external_post_id = f"post-{execution_id[:8]}"
        
        return {
            "success": True,
            "platform": "content_cms",
            "external_ids": {
                "post_id": external_post_id,
                "url": f"https://blog.example.com/posts/{external_post_id}"
            },
            "message": "Content published successfully",
            "topic": payload.get("topic", ""),
            "status": "published"
        }
    
    async def _execute_social(self, proposal: Dict, execution_id: str, mode: str) -> Dict[str, Any]:
        """Execute social media posting"""
        
        if mode == "dry_run":
            return {
                "success": True,
                "platform": "social_media",
                "external_ids": {"post_id": f"dry-run-{execution_id[:8]}"},
                "message": "Dry run completed"
            }
        
        payload = proposal["payload_json"]
        
        # Mock social posting
        external_post_id = f"social-{execution_id[:8]}"
        
        return {
            "success": True,
            "platform": "social_media",
            "external_ids": {
                "post_id": external_post_id,
                "platform": payload.get("platform", "linkedin")
            },
            "message": "Social post published successfully",
            "status": "published"
        }