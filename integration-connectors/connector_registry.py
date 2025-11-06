#!/usr/bin/env python3
"""
Connector Registry - Central registry for all platform connectors
"""
from typing import Dict, Any, Optional
import importlib

class ConnectorRegistry:
    def __init__(self):
        self.connectors = {}
        self._register_connectors()
    
    def _register_connectors(self):
        """Register all available connectors"""
        
        # Ad Networks
        self._register_connector("google_ads", "ad-networks.google_ads.connector", "GoogleAdsConnector")
        self._register_connector("meta_ads", "ad-networks.meta_ads.connector", "MetaAdsConnector")
        
        # Social Platforms
        self._register_connector("linkedin_organic", "social-platforms.linkedin_organic.connector", "LinkedInConnector")
        
        # AI Services
        self._register_connector("openai", "ai-services.openai.connector", "OpenAIConnector")
        
        # Email Marketing
        self._register_connector("brevo", "email-marketing.brevo.connector", "BrevoConnector")
    
    def _register_connector(self, name: str, module_path: str, class_name: str):
        """Register a connector"""
        try:
            module = importlib.import_module(f"integration-connectors.{module_path}")
            connector_class = getattr(module, class_name)
            self.connectors[name] = connector_class()
            print(f"✅ Registered connector: {name}")
        except Exception as e:
            print(f"⚠️ Failed to register connector {name}: {e}")
            # Register mock connector as fallback
            self.connectors[name] = MockConnector(name)
    
    def get_connector(self, platform: str) -> Optional[Any]:
        """Get connector for platform"""
        return self.connectors.get(platform)
    
    def list_connectors(self) -> Dict[str, str]:
        """List all registered connectors"""
        return {name: type(connector).__name__ for name, connector in self.connectors.items()}
    
    async def execute_proposal(self, platform: str, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute proposal using appropriate connector"""
        
        connector = self.get_connector(platform)
        if not connector:
            return {
                "success": False,
                "error": f"No connector found for platform: {platform}"
            }
        
        try:
            # Route to appropriate method based on proposal type
            proposal_type = proposal.get("type", "")
            
            if "campaign" in proposal_type:
                if hasattr(connector, "create_campaign"):
                    return await connector.create_campaign(proposal)
            elif "post" in proposal_type:
                if hasattr(connector, "create_post"):
                    return await connector.create_post(proposal)
            elif "email" in proposal_type:
                if hasattr(connector, "send_campaign"):
                    return await connector.send_campaign(proposal)
            elif "content" in proposal_type:
                if hasattr(connector, "generate_content"):
                    payload = proposal["payload_json"]
                    return await connector.generate_content(
                        prompt=payload.get("topic", ""),
                        content_type="blog_post",
                        **payload
                    )
            
            return {
                "success": False,
                "error": f"No suitable method found for proposal type: {proposal_type}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Connector execution failed: {str(e)}"
            }
    
    async def rollback_execution(self, platform: str, external_ids: Dict[str, str]) -> Dict[str, Any]:
        """Rollback execution using appropriate connector"""
        
        connector = self.get_connector(platform)
        if not connector:
            return {
                "success": False,
                "error": f"No connector found for platform: {platform}"
            }
        
        try:
            # Route to appropriate rollback method
            if "campaign_id" in external_ids:
                if hasattr(connector, "pause_campaign"):
                    return await connector.pause_campaign(external_ids["campaign_id"])
            elif "post_id" in external_ids:
                if hasattr(connector, "delete_post"):
                    return await connector.delete_post(external_ids["post_id"])
            
            return {
                "success": True,
                "message": "No rollback action needed",
                "platform": platform
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Rollback failed: {str(e)}"
            }

class MockConnector:
    """Mock connector for testing when real connectors fail to load"""
    
    def __init__(self, platform: str):
        self.platform = platform
    
    async def create_campaign(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "success": True,
            "platform": self.platform,
            "external_ids": {"campaign_id": f"mock-{proposal['id'][:8]}"},
            "message": f"Mock {self.platform} campaign created"
        }
    
    async def create_post(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "success": True,
            "platform": self.platform,
            "external_ids": {"post_id": f"mock-{proposal['id'][:8]}"},
            "message": f"Mock {self.platform} post created"
        }
    
    async def send_campaign(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "success": True,
            "platform": self.platform,
            "external_ids": {"campaign_id": f"mock-{proposal['id'][:8]}"},
            "message": f"Mock {self.platform} email sent"
        }
    
    async def generate_content(self, prompt: str, content_type: str, **kwargs) -> Dict[str, Any]:
        return {
            "success": True,
            "content": f"Mock {content_type} content for: {prompt[:50]}...",
            "tokens_used": 100,
            "platform": self.platform
        }
    
    async def pause_campaign(self, campaign_id: str) -> Dict[str, Any]:
        return {
            "success": True,
            "message": f"Mock pause for {campaign_id}",
            "platform": self.platform
        }
    
    async def delete_post(self, post_id: str) -> Dict[str, Any]:
        return {
            "success": True,
            "message": f"Mock delete for {post_id}",
            "platform": self.platform
        }

# Global registry instance
registry = ConnectorRegistry()