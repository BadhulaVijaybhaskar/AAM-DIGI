#!/usr/bin/env python3
"""
Meta Ads Connector - Real API integration
"""
import os
import aiohttp
from typing import Dict, Any

class MetaAdsConnector:
    def __init__(self):
        self.access_token = os.getenv("META_ACCESS_TOKEN")
        self.ad_account_id = os.getenv("META_AD_ACCOUNT_ID")
        self.base_url = "https://graph.facebook.com/v18.0"
    
    async def create_campaign(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Create Meta Ads campaign"""
        
        if not self.access_token or not self.ad_account_id:
            return self._mock_create_campaign(proposal)
        
        try:
            payload = proposal["payload_json"]
            
            # Create campaign
            campaign_data = {
                "name": payload.get("campaign_name", f"AAM Campaign {proposal['id'][:8]}"),
                "objective": "CONVERSIONS",
                "status": "PAUSED",
                "access_token": self.access_token
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/act_{self.ad_account_id}/campaigns"
                
                async with session.post(url, data=campaign_data) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        campaign_id = result["id"]
                        
                        # Create ad set
                        ad_set_id = await self._create_ad_set(session, campaign_id, payload)
                        
                        return {
                            "success": True,
                            "platform": "meta_ads",
                            "external_ids": {
                                "campaign_id": campaign_id,
                                "ad_set_id": ad_set_id
                            },
                            "message": f"Meta Ads campaign created: {campaign_id}",
                            "status": "paused"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"Meta API error: {error_text}",
                            "platform": "meta_ads"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "platform": "meta_ads"
            }
    
    async def _create_ad_set(self, session: aiohttp.ClientSession, campaign_id: str, payload: Dict) -> str:
        """Create ad set for campaign"""
        
        ad_set_data = {
            "name": "AAM Ad Set",
            "campaign_id": campaign_id,
            "daily_budget": int(payload.get("budget", 1000) / 30 * 100),  # Convert to cents
            "billing_event": "IMPRESSIONS",
            "optimization_goal": "CONVERSIONS",
            "targeting": {
                "geo_locations": {
                    "countries": payload.get("geo_targeting", ["US"])
                },
                "age_min": 25,
                "age_max": 65
            },
            "status": "PAUSED",
            "access_token": self.access_token
        }
        
        url = f"{self.base_url}/act_{self.ad_account_id}/adsets"
        
        async with session.post(url, json=ad_set_data) as resp:
            if resp.status == 200:
                result = await resp.json()
                return result["id"]
            return None
    
    async def pause_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """Pause Meta Ads campaign"""
        if not self.access_token:
            return {"success": True, "message": "Mock pause completed"}
        
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/{campaign_id}"
                data = {
                    "status": "PAUSED",
                    "access_token": self.access_token
                }
                
                async with session.post(url, data=data) as resp:
                    if resp.status == 200:
                        return {
                            "success": True,
                            "message": f"Campaign {campaign_id} paused",
                            "platform": "meta_ads"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"Meta API error: {error_text}",
                            "platform": "meta_ads"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "platform": "meta_ads"
            }
    
    def _mock_create_campaign(self, proposal: Dict) -> Dict[str, Any]:
        """Mock campaign creation for testing"""
        payload = proposal["payload_json"]
        campaign_id = f"meta-{proposal['id'][:8]}"
        
        return {
            "success": True,
            "platform": "meta_ads",
            "external_ids": {
                "campaign_id": campaign_id,
                "ad_set_id": f"as-{proposal['id'][:8]}"
            },
            "message": f"Mock Meta Ads campaign created: {campaign_id}",
            "budget": payload.get("budget", 0),
            "status": "paused"
        }