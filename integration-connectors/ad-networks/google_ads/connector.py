#!/usr/bin/env python3
"""
Google Ads Connector - Real API integration
"""
import os
from typing import Dict, Any, Optional
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException

class GoogleAdsConnector:
    def __init__(self):
        self.client = None
        self.customer_id = os.getenv("GOOGLE_ADS_CUSTOMER_ID")
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Google Ads client"""
        try:
            # Load credentials from environment or file
            credentials = {
                "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN"),
                "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID"),
                "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET"),
                "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN"),
                "use_proto_plus": True
            }
            
            if all(credentials.values()):
                self.client = GoogleAdsClient.load_from_dict(credentials)
            else:
                print("Google Ads credentials not configured, using mock mode")
        except Exception as e:
            print(f"Failed to initialize Google Ads client: {e}")
    
    async def create_campaign(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Create Google Ads campaign"""
        
        if not self.client or not self.customer_id:
            return self._mock_create_campaign(proposal)
        
        try:
            payload = proposal["payload_json"]
            
            # Create campaign
            campaign_service = self.client.get_service("CampaignService")
            campaign_operation = self.client.get_type("CampaignOperation")
            
            campaign = campaign_operation.create
            campaign.name = payload.get("campaign_name", f"AAM Campaign {proposal['id'][:8]}")
            campaign.advertising_channel_type = self.client.enums.AdvertisingChannelTypeEnum.SEARCH
            campaign.status = self.client.enums.CampaignStatusEnum.PAUSED
            
            # Set budget
            budget_amount = int(payload.get("budget", 1000) * 1000000)  # Convert to micros
            campaign.campaign_budget = self._create_budget(budget_amount)
            
            # Execute campaign creation
            response = campaign_service.mutate_campaigns(
                customer_id=self.customer_id,
                operations=[campaign_operation]
            )
            
            campaign_id = response.results[0].resource_name.split('/')[-1]
            
            # Create ad group if keywords provided
            ad_group_id = None
            if payload.get("keywords"):
                ad_group_id = await self._create_ad_group(campaign_id, payload)
            
            return {
                "success": True,
                "platform": "google_ads",
                "external_ids": {
                    "campaign_id": campaign_id,
                    "ad_group_id": ad_group_id
                },
                "message": f"Google Ads campaign created: {campaign_id}",
                "status": "paused"
            }
            
        except GoogleAdsException as e:
            return {
                "success": False,
                "error": f"Google Ads API error: {e.error.message}",
                "platform": "google_ads"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "platform": "google_ads"
            }
    
    def _create_budget(self, amount_micros: int) -> str:
        """Create campaign budget"""
        budget_service = self.client.get_service("CampaignBudgetService")
        budget_operation = self.client.get_type("CampaignBudgetOperation")
        
        budget = budget_operation.create
        budget.name = f"AAM Budget {amount_micros}"
        budget.delivery_method = self.client.enums.BudgetDeliveryMethodEnum.STANDARD
        budget.amount_micros = amount_micros
        
        response = budget_service.mutate_campaign_budgets(
            customer_id=self.customer_id,
            operations=[budget_operation]
        )
        
        return response.results[0].resource_name
    
    async def _create_ad_group(self, campaign_id: str, payload: Dict) -> str:
        """Create ad group with keywords"""
        ad_group_service = self.client.get_service("AdGroupService")
        ad_group_operation = self.client.get_type("AdGroupOperation")
        
        ad_group = ad_group_operation.create
        ad_group.name = "AAM Ad Group"
        ad_group.campaign = f"customers/{self.customer_id}/campaigns/{campaign_id}"
        ad_group.type_ = self.client.enums.AdGroupTypeEnum.SEARCH_STANDARD
        ad_group.cpc_bid_micros = 1000000  # $1.00 default bid
        
        response = ad_group_service.mutate_ad_groups(
            customer_id=self.customer_id,
            operations=[ad_group_operation]
        )
        
        return response.results[0].resource_name.split('/')[-1]
    
    async def pause_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """Pause Google Ads campaign"""
        if not self.client:
            return {"success": True, "message": "Mock pause completed"}
        
        try:
            campaign_service = self.client.get_service("CampaignService")
            campaign_operation = self.client.get_type("CampaignOperation")
            
            campaign = campaign_operation.update
            campaign.resource_name = f"customers/{self.customer_id}/campaigns/{campaign_id}"
            campaign.status = self.client.enums.CampaignStatusEnum.PAUSED
            
            campaign_operation.update_mask.paths.append("status")
            
            response = campaign_service.mutate_campaigns(
                customer_id=self.customer_id,
                operations=[campaign_operation]
            )
            
            return {
                "success": True,
                "message": f"Campaign {campaign_id} paused",
                "platform": "google_ads"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "platform": "google_ads"
            }
    
    def _mock_create_campaign(self, proposal: Dict) -> Dict[str, Any]:
        """Mock campaign creation for testing"""
        payload = proposal["payload_json"]
        campaign_id = f"gads-{proposal['id'][:8]}"
        
        return {
            "success": True,
            "platform": "google_ads",
            "external_ids": {
                "campaign_id": campaign_id,
                "ad_group_id": f"ag-{proposal['id'][:8]}"
            },
            "message": f"Mock Google Ads campaign created: {campaign_id}",
            "budget": payload.get("budget", 0),
            "status": "paused"
        }