#!/usr/bin/env python3
"""
Test script for Phase C HITL workflow
"""
import asyncio
import aiohttp
import json

async def test_hitl_workflow():
    """Test the complete HITL workflow"""
    
    # 1. Create a test campaign
    campaign_data = {
        "name": "Test HITL Campaign",
        "phase": "active",
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "budget_limit": 5000.0
    }
    
    async with aiohttp.ClientSession() as session:
        # Create campaign
        async with session.post('http://localhost:8002/crm/campaigns', 
                               json=campaign_data) as resp:
            campaign = await resp.json()
            print(f"✅ Created campaign: {campaign['id']}")
        
        # 2. Generate proposal from content agent
        proposal_data = {
            "campaign_id": campaign['id'],
            "type": "blog_post",
            "topic": "Cloud Computing Best Practices",
            "length": "medium",
            "target_audience": "developers",
            "seo_keywords": ["cloud", "devops", "scalability"]
        }
        
        async with session.post('http://localhost:8003/agent/propose',
                               json=proposal_data) as resp:
            proposal_result = await resp.json()
            print(f"✅ Generated proposal: {proposal_result.get('proposal_id', 'dry_run')}")
        
        # 3. Check proposals in review queue
        async with session.get('http://localhost:8002/crm/proposals?status=pending') as resp:
            proposals = await resp.json()
            print(f"✅ Found {len(proposals)} pending proposals")
        
        if proposals:
            proposal_id = proposals[0]['id']
            
            # 4. Test approval decision
            decision_data = {
                "proposal_id": proposal_id,
                "user_id": "test_reviewer",
                "action": "approve",
                "reason": "Automated test approval"
            }
            
            async with session.post(f'http://localhost:8002/crm/proposals/{proposal_id}/decide',
                                   json=decision_data) as resp:
                decision = await resp.json()
                print(f"✅ Decision processed: {decision['action']}")

if __name__ == "__main__":
    asyncio.run(test_hitl_workflow())