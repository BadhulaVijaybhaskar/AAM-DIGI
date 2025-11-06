#!/usr/bin/env python3
"""
LinkedIn Organic Connector - Real API integration
"""
import os
import aiohttp
from typing import Dict, Any

class LinkedInConnector:
    def __init__(self):
        self.access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
        self.person_id = os.getenv("LINKEDIN_PERSON_ID")
        self.base_url = "https://api.linkedin.com/v2"
    
    async def create_post(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Create LinkedIn organic post"""
        
        if not self.access_token or not self.person_id:
            return self._mock_create_post(proposal)
        
        try:
            payload = proposal["payload_json"]
            
            # Create share
            share_data = {
                "author": f"urn:li:person:{self.person_id}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": payload.get("content", payload.get("main_content", ""))
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/ugcPosts"
                
                async with session.post(url, json=share_data, headers=headers) as resp:
                    if resp.status == 201:
                        result = await resp.json()
                        post_id = result["id"]
                        
                        return {
                            "success": True,
                            "platform": "linkedin_organic",
                            "external_ids": {
                                "post_id": post_id,
                                "url": f"https://linkedin.com/feed/update/{post_id}"
                            },
                            "message": f"LinkedIn post created: {post_id}",
                            "status": "published"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"LinkedIn API error: {error_text}",
                            "platform": "linkedin_organic"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "platform": "linkedin_organic"
            }
    
    async def delete_post(self, post_id: str) -> Dict[str, Any]:
        """Delete LinkedIn post"""
        if not self.access_token:
            return {"success": True, "message": "Mock delete completed"}
        
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/ugcPosts/{post_id}"
                
                async with session.delete(url, headers=headers) as resp:
                    if resp.status == 204:
                        return {
                            "success": True,
                            "message": f"Post {post_id} deleted",
                            "platform": "linkedin_organic"
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"LinkedIn API error: {error_text}",
                            "platform": "linkedin_organic"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "platform": "linkedin_organic"
            }
    
    def _mock_create_post(self, proposal: Dict) -> Dict[str, Any]:
        """Mock post creation for testing"""
        post_id = f"linkedin-{proposal['id'][:8]}"
        
        return {
            "success": True,
            "platform": "linkedin_organic",
            "external_ids": {
                "post_id": post_id,
                "url": f"https://linkedin.com/feed/update/{post_id}"
            },
            "message": f"Mock LinkedIn post created: {post_id}",
            "status": "published"
        }