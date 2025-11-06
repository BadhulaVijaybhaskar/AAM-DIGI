#!/usr/bin/env python3
"""
Test script for Phase E Integration Connectors
"""
import asyncio
import sys
import os

# Add integration-connectors to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

async def test_connectors():
    """Test integration connectors"""
    
    print("Testing Phase E Integration Connectors")
    print("=" * 50)
    
    try:
        from integration_connectors.connector_registry import registry
        
        # Test connector registry
        connectors = registry.list_connectors()
        print(f"Registered connectors: {len(connectors)}")
        for name, class_name in connectors.items():
            print(f"  - {name}: {class_name}")
        
        # Test mock proposal execution
        mock_proposal = {
            "id": "test-proposal-123",
            "type": "google_ads_campaign",
            "payload_json": {
                "campaign_name": "Test Campaign",
                "budget": 1000,
                "keywords": ["cloud", "serverless"],
                "target_audience": "developers"
            }
        }
        
        print("\nTesting Google Ads connector:")
        result = await registry.execute_proposal("google_ads", mock_proposal)
        print(f"  Result: {result['success']}")
        print(f"  Message: {result.get('message', 'No message')}")
        
        # Test LinkedIn connector
        linkedin_proposal = {
            "id": "test-linkedin-123",
            "type": "social_post",
            "payload_json": {
                "content": "Test LinkedIn post from AAM system",
                "platform": "linkedin"
            }
        }
        
        print("\nTesting LinkedIn connector:")
        result = await registry.execute_proposal("linkedin_organic", linkedin_proposal)
        print(f"  Result: {result['success']}")
        print(f"  Message: {result.get('message', 'No message')}")
        
        # Test OpenAI connector
        print("\nTesting OpenAI connector:")
        openai_connector = registry.get_connector("openai")
        if openai_connector:
            result = await openai_connector.generate_content(
                "Write a blog post about cloud computing",
                "blog_post",
                topic="cloud computing",
                target_audience="developers"
            )
            print(f"  Result: {result['success']}")
            print(f"  Content length: {len(result.get('content', ''))}")
        
        print("\n" + "=" * 50)
        print("Phase E Integration Connectors Test Complete!")
        
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_connectors())