#!/usr/bin/env python3
"""
Brevo (Sendinblue) Email Marketing Connector
"""
import os
import aiohttp
from typing import Dict, Any, List

class BrevoConnector:
    def __init__(self):
        self.api_key = os.getenv("BREVO_API_KEY")
        self.base_url = "https://api.brevo.com/v3"
    
    async def send_campaign(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Send email campaign via Brevo"""
        
        if not self.api_key:
            return self._mock_send_campaign(proposal)
        
        try:
            payload = proposal["payload_json"]
            
            # Create email campaign
            campaign_data = {
                "name": payload.get("campaign_name", f"AAM Campaign {proposal['id'][:8]}"),
                "subject": payload.get("subject", "Important Update"),
                "htmlContent": payload.get("html_content", payload.get("content", "")),
                "sender": {
                    "name": payload.get("sender_name", "AAM System"),
                    "email": payload.get("sender_email", "noreply@example.com")
                },
                "recipients": {
                    "listIds": payload.get("list_ids", [1])  # Default list
                },
                "scheduledAt": payload.get("scheduled_at")  # Optional scheduling
            }
            
            headers = {
                "api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/emailCampaigns"
                
                async with session.post(url, json=campaign_data, headers=headers) as resp:
                    if resp.status == 201:
                        result = await resp.json()
                        campaign_id = result["id"]
                        
                        # Send the campaign
                        send_result = await self._send_campaign_now(session, campaign_id, headers)
                        
                        return {
                            "success": True,
                            "platform": "brevo",
                            "external_ids": {
                                "campaign_id": campaign_id
                            },
                            "message": f"Brevo campaign sent: {campaign_id}",
                            "status": "sent" if send_result else "created"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"Brevo API error: {error_text}",
                            "platform": "brevo"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "platform": "brevo"
            }
    
    async def _send_campaign_now(self, session: aiohttp.ClientSession, campaign_id: str, headers: Dict) -> bool:
        """Send campaign immediately"""
        try:
            url = f"{self.base_url}/emailCampaigns/{campaign_id}/sendNow"
            
            async with session.post(url, headers=headers) as resp:
                return resp.status == 204
        except:
            return False
    
    async def create_contact_list(self, name: str, contacts: List[Dict]) -> Dict[str, Any]:
        """Create contact list in Brevo"""
        
        if not self.api_key:
            return {"success": True, "list_id": f"mock-list-{name[:8]}", "message": "Mock list created"}
        
        try:
            list_data = {
                "name": name,
                "folderId": 1
            }
            
            headers = {
                "api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                # Create list
                url = f"{self.base_url}/contacts/lists"
                
                async with session.post(url, json=list_data, headers=headers) as resp:
                    if resp.status == 201:
                        result = await resp.json()
                        list_id = result["id"]
                        
                        # Add contacts to list
                        if contacts:
                            await self._add_contacts_to_list(session, list_id, contacts, headers)
                        
                        return {
                            "success": True,
                            "list_id": list_id,
                            "message": f"Contact list created: {list_id}",
                            "contacts_added": len(contacts)
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"Brevo API error: {error_text}"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }
    
    async def _add_contacts_to_list(self, session: aiohttp.ClientSession, list_id: str, contacts: List[Dict], headers: Dict):
        """Add contacts to list"""
        try:
            contact_data = {
                "jsonBody": contacts,
                "listIds": [int(list_id)]
            }
            
            url = f"{self.base_url}/contacts/import"
            
            async with session.post(url, json=contact_data, headers=headers) as resp:
                return resp.status == 202
        except:
            return False
    
    async def delete_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """Delete email campaign"""
        if not self.api_key:
            return {"success": True, "message": "Mock delete completed"}
        
        try:
            headers = {
                "api-key": self.api_key
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/emailCampaigns/{campaign_id}"
                
                async with session.delete(url, headers=headers) as resp:
                    if resp.status == 204:
                        return {
                            "success": True,
                            "message": f"Campaign {campaign_id} deleted",
                            "platform": "brevo"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"Brevo API error: {error_text}",
                            "platform": "brevo"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "platform": "brevo"
            }
    
    def _mock_send_campaign(self, proposal: Dict) -> Dict[str, Any]:
        """Mock campaign sending for testing"""
        campaign_id = f"brevo-{proposal['id'][:8]}"
        
        return {
            "success": True,
            "platform": "brevo",
            "external_ids": {
                "campaign_id": campaign_id
            },
            "message": f"Mock Brevo campaign sent: {campaign_id}",
            "status": "sent"
        }