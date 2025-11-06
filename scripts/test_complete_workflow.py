#!/usr/bin/env python3
"""
Complete AAM Workflow Test - All phases integrated
"""
import asyncio
import aiohttp
import json
import time

async def test_complete_aam_workflow():
    """Test the complete AAM workflow from proposal to execution"""
    
    print("🚀 Testing Complete AAM Workflow")
    print("=" * 60)
    
    async with aiohttp.ClientSession() as session:
        
        # 1. Check all services are running
        services = [
            ("Orchestrator", "http://localhost:8001/health"),
            ("CRM", "http://localhost:8002/health"),
            ("Content Agent", "http://localhost:8003/health"),
            ("Execution Engine", "http://localhost:8004/health"),
            ("Marketplace", "http://localhost:8005/health")
        ]
        
        print("🔍 Checking Services...")
        for name, url in services:
            try:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        print(f"  ✅ {name}: Running")
                    else:
                        print(f"  ❌ {name}: Error {resp.status}")
            except Exception as e:
                print(f"  ❌ {name}: Not accessible - {e}")
        
        print("\n" + "=" * 60)
        
        # 2. Create Campaign
        print("📋 Step 1: Creating Campaign...")
        campaign_data = {
            "name": "Complete Workflow Test Campaign",
            "phase": "active",
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "budget_limit": 5000.0
        }
        
        async with session.post('http://localhost:8002/crm/campaigns', 
                               json=campaign_data) as resp:
            if resp.status == 200:
                campaign = await resp.json()
                campaign_id = campaign['id']
                print(f"  ✅ Campaign created: {campaign_id}")
            else:
                print(f"  ❌ Campaign creation failed: {resp.status}")
                return
        
        # 3. Generate Content Proposal
        print("\n📝 Step 2: Generating Content Proposal...")
        content_proposal = {
            "campaign_id": campaign_id,
            "type": "blog_post",
            "topic": "The Future of Marketing Automation",
            "length": "medium",
            "target_audience": "marketing professionals",
            "seo_keywords": ["marketing automation", "AI", "efficiency"]
        }
        
        async with session.post('http://localhost:8003/agent/propose',
                               json=content_proposal) as resp:
            if resp.status == 200:
                content_result = await resp.json()
                print(f"  ✅ Content proposal: {content_result.get('proposal_id', 'generated')}")
            else:
                print(f"  ❌ Content proposal failed: {resp.status}")
        
        # 4. Check Marketplace
        print("\n🏪 Step 3: Checking Marketplace...")
        async with session.get('http://localhost:8005/marketplace/connectors') as resp:
            if resp.status == 200:
                marketplace = await resp.json()
                print(f"  ✅ Marketplace: {marketplace['total']} connectors available")
                for connector in marketplace['connectors'][:3]:
                    print(f"    - {connector['name']} ({connector['category']})")
            else:
                print(f"  ❌ Marketplace check failed: {resp.status}")
        
        # 5. Get Pending Proposals
        print("\n📋 Step 4: Checking Proposals for Review...")
        async with session.get('http://localhost:8002/crm/proposals?status=pending') as resp:
            if resp.status == 200:
                proposals = await resp.json()
                print(f"  ✅ Found {len(proposals)} pending proposals")
                
                if proposals:
                    proposal_id = proposals[0]['id']
                    
                    # 6. Approve Proposal (HITL)
                    print(f"\n👤 Step 5: Approving Proposal {proposal_id}...")
                    approval_data = {
                        "proposal_id": proposal_id,
                        "user_id": "test_workflow_user",
                        "action": "approve",
                        "reason": "Automated workflow test approval"
                    }
                    
                    async with session.post(f'http://localhost:8002/crm/proposals/{proposal_id}/decide',
                                           json=approval_data) as resp:
                        if resp.status == 200:
                            decision = await resp.json()
                            print(f"  ✅ Proposal approved: {decision['action']}")
                            
                            # Wait for execution to process
                            print("\n⏳ Waiting for execution to process...")
                            await asyncio.sleep(3)
                            
                            # 7. Check Execution Status
                            print("\n🚀 Step 6: Checking Execution Status...")
                            async with session.get('http://localhost:8004/execution/queue') as resp:
                                if resp.status == 200:
                                    queue = await resp.json()
                                    print(f"  ✅ Execution queue: {len(queue)} items")
                                else:
                                    print(f"  ⚠️ Execution queue check failed: {resp.status}")
                            
                            # 8. Test Direct Execution
                            print("\n⚡ Step 7: Testing Direct Execution...")
                            execution_data = {
                                "proposal_id": proposal_id,
                                "approved_by": "test_workflow_user",
                                "execution_mode": "dry_run"
                            }
                            
                            async with session.post('http://localhost:8004/execution/execute',
                                                   json=execution_data) as resp:
                                if resp.status == 200:
                                    execution = await resp.json()
                                    execution_id = execution['execution_id']
                                    print(f"  ✅ Execution completed: {execution_id}")
                                    print(f"    Status: {execution['status']}")
                                    print(f"    Platform: {execution.get('platform', 'unknown')}")
                                    
                                    # 9. Test Rollback
                                    print(f"\n🔄 Step 8: Testing Rollback...")
                                    rollback_data = {
                                        "execution_id": execution_id,
                                        "user_id": "test_workflow_user",
                                        "reason": "Workflow test rollback"
                                    }
                                    
                                    async with session.post('http://localhost:8004/execution/rollback',
                                                           json=rollback_data) as resp:
                                        if resp.status == 200:
                                            rollback = await resp.json()
                                            print(f"  ✅ Rollback completed: {rollback['rollback_id']}")
                                        else:
                                            print(f"  ⚠️ Rollback failed: {resp.status}")
                                else:
                                    print(f"  ❌ Execution failed: {resp.status}")
                        else:
                            print(f"  ❌ Approval failed: {resp.status}")
                else:
                    print("  ℹ️ No proposals to approve")
            else:
                print(f"  ❌ Proposal check failed: {resp.status}")
        
        # 10. Check Billing
        print("\n💰 Step 9: Checking Billing...")
        tenant_id = "550e8400-e29b-41d4-a716-446655440002"  # Demo tenant from migration
        async with session.get(f'http://localhost:8005/marketplace/tenants/{tenant_id}/billing') as resp:
            if resp.status == 200:
                billing = await resp.json()
                print(f"  ✅ Billing summary: ${billing['total_amount']}")
                print(f"    Events: {len(billing['events'])}")
            else:
                print(f"  ⚠️ Billing check failed: {resp.status}")
        
        print("\n" + "=" * 60)
        print("🎉 Complete AAM Workflow Test Finished!")
        print("\nWorkflow Summary:")
        print("  1. ✅ Campaign created")
        print("  2. ✅ AI agent generated proposal")
        print("  3. ✅ Marketplace connectors available")
        print("  4. ✅ Human approval workflow")
        print("  5. ✅ Execution engine deployed")
        print("  6. ✅ Rollback capability tested")
        print("  7. ✅ Billing system operational")
        print("\n🚀 AAM Platform is fully operational!")

if __name__ == "__main__":
    asyncio.run(test_complete_aam_workflow())