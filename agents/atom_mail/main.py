#!/usr/bin/env python3
"""
Atom Mail Agent - Phase B
Generates email campaigns, drip sequences, and nurture workflows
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

app = FastAPI(title="Atom Mail Agent", version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

crm_client: Optional[CRMClient] = None
mock_gpt: MockGPT = MockGPT()

class EmailProposal(BaseModel):
    campaign_id: str
    email_type: str = "promotional"  # promotional, newsletter, nurture, welcome
    subject_line: str
    target_segment: str = "all_leads"
    send_time: Optional[str] = None
    include_cta: bool = True

@app.on_event("startup")
async def startup():
    global crm_client
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    print("✅ Atom Mail Agent started")

@app.get("/health")
async def health():
    return {"status": "ok", "agent": "atom_mail", "timestamp": datetime.utcnow().isoformat()}

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/agent/propose")
async def propose_email_campaign(request: EmailProposal):
    """Generate email campaign proposal"""
    
    # Generate email content
    email_content = mock_gpt.generate_content(
        prompt=f"Create {request.email_type} email with subject: {request.subject_line}",
        content_type="email_subject",
        product="Atom Cloud",
        benefit="streamline development",
        urgency="Limited Time:"
    )
    
    # Generate subject line variants
    subject_variants = [
        f"🚀 {request.subject_line}",
        f"New: {request.subject_line}",
        f"Don't miss: {request.subject_line}"
    ]
    
    # Estimate metrics
    estimated_metrics = {
        "estimated_recipients": 1000,
        "estimated_open_rate": 0.22,
        "estimated_click_rate": 0.03,
        "estimated_conversions": 5,
        "send_cost": 0.10 * 1000  # $0.10 per 1000 emails
    }
    
    proposal = {
        "agent": "atom_mail",
        "campaign_id": request.campaign_id,
        "type": f"email_{request.email_type}",
        "payload_json": {
            "email_type": request.email_type,
            "subject_line": request.subject_line,
            "subject_variants": subject_variants,
            "email_content": email_content["content"],
            "target_segment": request.target_segment,
            "send_time": request.send_time or "09:00",
            "include_cta": request.include_cta
        },
        "est_metrics_json": estimated_metrics,
        "risk_score": 0.15
    }
    
    if crm_client:
        try:
            crm_response = await crm_client.post_proposal(proposal)
            return {"proposal_id": crm_response.get("id"), "status": "submitted"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    return {"proposal_id": str(uuid.uuid4()), "status": "dry_run", "proposal": proposal}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)