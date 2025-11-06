#!/usr/bin/env python3
"""
Atom Social Agent - Phase B
Generates social media posts for LinkedIn, Twitter, YouTube
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST
from fastapi.responses import Response

import sys
sys.path.append('/aam')
from common.http_client import CRMClient
from common.mock_gpt import MockGPT

# Metrics
PROPOSE_DURATION = Histogram('aam_agent_propose_duration_seconds', 
                            'Time spent generating proposals', ['agent'])
PROPOSALS_GENERATED = Counter('aam_proposals_generated_total', 
                             'Total proposals generated', ['agent', 'type'])

app = FastAPI(title="Atom Social Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
crm_client: Optional[CRMClient] = None
mock_gpt: MockGPT = MockGPT()

class SocialProposal(BaseModel):
    campaign_id: str
    platform: str = "linkedin"  # linkedin, twitter, youtube
    content_type: str = "post"  # post, thread, video
    topic: str
    tone: str = "professional"  # professional, casual, technical
    include_hashtags: bool = True
    schedule_time: Optional[str] = None

@app.on_event("startup")
async def startup():
    global crm_client
    
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    
    print("✅ Atom Social Agent started")

@app.on_event("shutdown")
async def shutdown():
    if crm_client:
        await crm_client.close()

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent": "atom_social",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/agent/propose")
async def propose_social_content(request: SocialProposal):
    """Generate social media content proposal"""
    with PROPOSE_DURATION.labels(agent="atom_social").time():
        
        # Generate social content using mock GPT
        social_content = mock_gpt.generate_content(
            prompt=f"Create {request.platform} {request.content_type} about {request.topic}",
            content_type="social_post",
            topic=request.topic,
            product="Atom Cloud",
            benefit="streamline development",
            key_point=f"{request.topic} is transforming how developers work"
        )
        
        # Generate variants for A/B testing
        content_variants = mock_gpt.generate_variants(
            prompt=f"Create {request.content_type} for {request.platform} about {request.topic}",
            content_type="social_post",
            count=2,
            topic=request.topic,
            product="Atom Cloud"
        )
        
        # Add hashtags if requested
        hashtags = []
        if request.include_hashtags:
            hashtags = self._generate_hashtags(request.topic, request.platform)
        
        # Calculate optimal posting time if not specified
        if not request.schedule_time:
            optimal_time = self._calculate_optimal_time(request.platform)
        else:
            optimal_time = request.schedule_time
        
        # Estimate engagement metrics
        base_engagement = {
            "linkedin": {"views": 500, "likes": 25, "comments": 5, "shares": 3},
            "twitter": {"views": 300, "likes": 15, "retweets": 3, "replies": 2},
            "youtube": {"views": 200, "likes": 10, "comments": 2, "shares": 1}
        }
        
        platform_metrics = base_engagement.get(request.platform, base_engagement["linkedin"])
        
        estimated_metrics = {
            "estimated_reach": platform_metrics["views"],
            "estimated_engagement_rate": 0.05,
            "estimated_clicks": max(1, int(platform_metrics["views"] * 0.02)),
            "optimal_posting_time": optimal_time,
            "hashtag_reach": len(hashtags) * 50 if hashtags else 0
        }
        
        # Calculate risk score
        risk_score = 0.1  # Low risk for organic social
        if request.platform == "twitter" and len(social_content["content"]) > 280:
            risk_score += 0.2
        if not request.include_hashtags:
            risk_score += 0.1
        
        # Create proposal
        proposal = {
            "agent": "atom_social",
            "campaign_id": request.campaign_id,
            "type": f"{request.platform}_{request.content_type}",
            "payload_json": {
                "platform": request.platform,
                "content_type": request.content_type,
                "topic": request.topic,
                "tone": request.tone,
                "main_content": social_content["content"],
                "variants": [v["content"] for v in content_variants],
                "hashtags": hashtags,
                "schedule_time": optimal_time,
                "character_count": len(social_content["content"])
            },
            "est_metrics_json": estimated_metrics,
            "risk_score": min(risk_score, 1.0)
        }
        
        # Submit to CRM
        if crm_client:
            try:
                crm_response = await crm_client.post_proposal(proposal)
                proposal_id = crm_response.get("id")
                
                # Log the task
                await crm_client.post_log({
                    "agent": "atom_social",
                    "task": "propose_social_content",
                    "payload_json": request.dict(),
                    "result_json": {"proposal_id": proposal_id, "status": "success"}
                })
                
                PROPOSALS_GENERATED.labels(agent="atom_social", type=request.platform).inc()
                
                return {"proposal_id": proposal_id, "status": "submitted"}
                
            except Exception as e:
                # Log error
                await crm_client.post_log({
                    "agent": "atom_social",
                    "task": "propose_social_content",
                    "payload_json": request.dict(),
                    "result_json": {"error": str(e), "status": "failed"}
                })
                raise HTTPException(status_code=500, detail=f"Failed to submit proposal: {e}")
        
        # DRY_RUN mode - return proposal directly
        return {
            "proposal_id": str(uuid.uuid4()),
            "status": "dry_run",
            "proposal": proposal
        }

    def _generate_hashtags(self, topic: str, platform: str) -> List[str]:
        """Generate relevant hashtags for the topic and platform"""
        base_hashtags = {
            "linkedin": ["#technology", "#innovation", "#business", "#cloudcomputing", "#atomcloud"],
            "twitter": ["#tech", "#cloud", "#dev", "#startup", "#atomcloud"],
            "youtube": ["#tutorial", "#tech", "#howto", "#cloud", "#development"]
        }
        
        topic_hashtags = {
            "AI": ["#artificialintelligence", "#machinelearning", "#ai"],
            "cloud": ["#cloudcomputing", "#aws", "#serverless"],
            "development": ["#coding", "#programming", "#developer"],
            "marketing": ["#digitalmarketing", "#growth", "#automation"]
        }
        
        hashtags = base_hashtags.get(platform, base_hashtags["linkedin"])
        
        # Add topic-specific hashtags
        for key, tags in topic_hashtags.items():
            if key.lower() in topic.lower():
                hashtags.extend(tags[:2])  # Add max 2 topic-specific tags
        
        return hashtags[:5]  # Limit to 5 hashtags
    
    def _calculate_optimal_time(self, platform: str) -> str:
        """Calculate optimal posting time for platform"""
        optimal_times = {
            "linkedin": "09:00",  # Business hours
            "twitter": "12:00",   # Lunch time
            "youtube": "14:00"    # Afternoon
        }
        
        base_time = optimal_times.get(platform, "10:00")
        
        # Schedule for next business day
        tomorrow = datetime.now() + timedelta(days=1)
        if tomorrow.weekday() >= 5:  # Weekend
            tomorrow += timedelta(days=2)  # Move to Monday
        
        return f"{tomorrow.strftime('%Y-%m-%d')} {base_time}"

@app.get("/agent/platforms")
async def get_social_platforms():
    """Get supported social media platforms"""
    return {
        "linkedin": {
            "content_types": ["post", "article", "video"],
            "character_limits": {"post": 3000, "article": 125000},
            "optimal_times": ["09:00", "12:00", "17:00"]
        },
        "twitter": {
            "content_types": ["post", "thread"],
            "character_limits": {"post": 280, "thread": 280},
            "optimal_times": ["12:00", "15:00", "18:00"]
        },
        "youtube": {
            "content_types": ["video", "short", "community_post"],
            "character_limits": {"community_post": 8000},
            "optimal_times": ["14:00", "16:00", "20:00"]
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)