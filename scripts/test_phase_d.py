#!/usr/bin/env python3
"""
Test script for Phase D Execution Engine
"""
import asyncio
import aiohttp
import json

async def test_execution_workflow():
    """Test the complete execution workflow"""
    
    print("Testing Phase D Execution Engine")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        
        # 1. Create a test campaign
        campaign_data = {
            "name": "Test Execution Campaign",
            "phase": "active",
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "budget_limit": 3000.0
        }
        
        async with session.post('http://localhost:8002/crm/campaigns', 
                               json=campaign_data) as resp:
            campaign = await resp.json()
            print(f"[OK] Created campaign: {campaign['id']}")
        
        # 2. Generate proposal from ads agent
        proposal_data = {
            "campaign_id": campaign['id'],
            "platform": "google_ads",
            "campaign_type": "search",
            "budget": 1000.0,
            "target_audience": "developers",
            "keywords": ["cloud computing", "serverless", "devops"],
            "geo_targeting": ["US", "CA"]
        }
        
        async with session.post('http://localhost:8003/agent/propose',
                               json=proposal_data) as resp:
            proposal_result = await resp.json()
            print(f"[OK] Generated ads proposal: {proposal_result.get('proposal_id', 'dry_run')}")
        
        # 3. Get pending proposals
        async with session.get('http://localhost:8002/crm/proposals?status=pending') as resp:
            proposals = await resp.json()
            print(f"[OK] Found {len(proposals)} pending proposals")
        
        if proposals:
            proposal_id = proposals[0]['id']
            
            # 4. Approve proposal (this should trigger execution)
            decision_data = {
                "proposal_id": proposal_id,
                "user_id": "test_approver",
                "action": "approve",
                "reason": "Automated test approval for execution"
            }
            
            async with session.post(f'http://localhost:8002/crm/proposals/{proposal_id}/decide',
                                   json=decision_data) as resp:
                decision = await resp.json()
                print(f"[OK] Proposal approved: {decision['action']}")
            
            # 5. Check execution status
            await asyncio.sleep(2)  # Wait for execution to process
            
            async with session.get('http://localhost:8004/execution/queue') as resp:
                if resp.status == 200:
                    queue = await resp.json()
                    print(f"[OK] Execution queue has {len(queue)} items")
                else:
                    print(f"[WARNING] Could not check execution queue: {resp.status}")
            
            # 6. Test direct execution
            execution_data = {
                "proposal_id": proposal_id,
                "approved_by": "test_user",
                "execution_mode": "dry_run"
            }
            
            async with session.post('http://localhost:8004/execution/execute',
                                   json=execution_data) as resp:
                if resp.status == 200:
                    execution = await resp.json()
                    print(f"[OK] Direct execution completed: {execution['execution_id']}")
                    
                    # 7. Test rollback
                    rollback_data = {
                        "execution_id": execution['execution_id'],
                        "user_id": "test_user",
                        "reason": "Test rollback"
                    }
                    
                    async with session.post('http://localhost:8004/execution/rollback',
                                           json=rollback_data) as resp:
                        if resp.status == 200:
                            rollback = await resp.json()
                            print(f"[OK] Rollback completed: {rollback['rollback_id']}")
                        else:
                            print(f"[WARNING] Rollback failed: {resp.status}")
                else:
                    print(f"[WARNING] Direct execution failed: {resp.status}")
    
    print("\n" + "=" * 50)
    print("Phase D Execution Engine Test Complete!")
    print("Services tested:")
    print("  - Proposal execution")
    print("  - Platform deployment (mock)")
    print("  - Rollback functionality")
    print("  - Integration with approval workflow")

if __name__ == "__main__":
    asyncio.run(test_execution_workflow())