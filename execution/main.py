#!/usr/bin/env python3
"""
AAM Execution Engine - Phase D
Deploys approved proposals to external platforms
"""
import os
import uuid
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncpg
import redis.asyncio as redis
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST
from fastapi.responses import Response

from .executor import ProposalExecutor
from .rollback import RollbackManager

# Add integration-connectors to path
import sys
sys.path.append('/aam')
from integration_connectors.connector_registry import registry

# Metrics
EXECUTIONS_TOTAL = Counter('aam_executions_total', 'Total executions', ['status', 'platform'])
EXECUTION_DURATION = Histogram('aam_execution_duration_seconds', 'Execution duration')

app = FastAPI(title="AAM Execution Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
executor: Optional[ProposalExecutor] = None
rollback_manager: Optional[RollbackManager] = None
redis_client: Optional[redis.Redis] = None
db_pool: Optional[asyncpg.Pool] = None

class ExecutionRequest(BaseModel):
    proposal_id: str
    approved_by: str
    execution_mode: str = "live"  # live, test, dry_run

class RollbackRequest(BaseModel):
    execution_id: str
    user_id: str
    reason: str

@app.on_event("startup")
async def startup():
    global executor, rollback_manager, redis_client, db_pool
    
    # Initialize components
    executor = ProposalExecutor()
    rollback_manager = RollbackManager()
    
    # Initialize Redis
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.from_url(redis_url)
    
    # Initialize Database
    if os.getenv("DRY_RUN") != "true":
        postgres_dsn = os.getenv("POSTGRES_DSN")
        if postgres_dsn:
            db_pool = await asyncpg.create_pool(postgres_dsn)
    
    print("✅ Execution Engine started")

@app.on_event("shutdown")
async def shutdown():
    if redis_client:
        await redis_client.close()
    if db_pool:
        await db_pool.close()

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "execution_engine",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/execution/execute")
async def execute_proposal(request: ExecutionRequest):
    """Execute an approved proposal"""
    
    with EXECUTION_DURATION.time():
        # Get proposal details from CRM
        crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
        
        # Create execution record
        execution_id = str(uuid.uuid4())
        idempotency_token = f"exec-{request.proposal_id}-{execution_id[:8]}"
        
        execution_data = {
            "id": execution_id,
            "proposal_id": request.proposal_id,
            "status": "queued",
            "idempotency_token": idempotency_token,
            "started_at": datetime.utcnow().isoformat()
        }
        
        # Store in database
        if db_pool:
            async with db_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO executions (id, proposal_id, external_ids, status, idempotency_token, started_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                """, execution_id, request.proposal_id, '{}', 'queued', 
                    idempotency_token, datetime.utcnow())
        
        try:
            # Execute the proposal using connectors
            result = await executor.execute_with_connectors(
                proposal_id=request.proposal_id,
                execution_id=execution_id,
                mode=request.execution_mode,
                connector_registry=registry
            )
            
            # Update status
            final_status = "completed" if result["success"] else "failed"
            
            if db_pool:
                async with db_pool.acquire() as conn:
                    await conn.execute("""
                        UPDATE executions 
                        SET status = $1, external_ids = $2, finished_at = $3, error_message = $4
                        WHERE id = $5
                    """, final_status, str(result.get("external_ids", {})), 
                        datetime.utcnow(), result.get("error"), execution_id)
            
            EXECUTIONS_TOTAL.labels(status=final_status, platform=result.get("platform", "unknown")).inc()
            
            return {
                "execution_id": execution_id,
                "status": final_status,
                "external_ids": result.get("external_ids", {}),
                "message": result.get("message", "")
            }
            
        except Exception as e:
            # Update status to failed
            if db_pool:
                async with db_pool.acquire() as conn:
                    await conn.execute("""
                        UPDATE executions 
                        SET status = 'failed', finished_at = $1, error_message = $2
                        WHERE id = $3
                    """, datetime.utcnow(), str(e), execution_id)
            
            EXECUTIONS_TOTAL.labels(status="failed", platform="unknown").inc()
            raise HTTPException(status_code=500, detail=f"Execution failed: {e}")

@app.post("/execution/rollback")
async def rollback_execution(request: RollbackRequest):
    """Rollback a completed execution"""
    
    try:
        result = await rollback_manager.rollback(
            execution_id=request.execution_id,
            user_id=request.user_id,
            reason=request.reason
        )
        
        # Log rollback
        if db_pool:
            async with db_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO rollbacks (id, execution_id, user_id, reason, status, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                """, str(uuid.uuid4()), request.execution_id, request.user_id,
                    request.reason, "completed", datetime.utcnow())
        
        return {
            "rollback_id": result["rollback_id"],
            "status": "completed",
            "message": result.get("message", "Rollback completed")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rollback failed: {e}")

@app.get("/execution/{execution_id}/status")
async def get_execution_status(execution_id: str):
    """Get execution status and details"""
    
    if not db_pool:
        return {"status": "unknown", "message": "Database not available"}
    
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT * FROM executions WHERE id = $1
        """, execution_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        return dict(row)

@app.get("/execution/queue")
async def get_execution_queue():
    """Get current execution queue"""
    
    if not db_pool:
        return []
    
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT id, proposal_id, status, started_at 
            FROM executions 
            WHERE status IN ('queued', 'running')
            ORDER BY started_at
        """)
        
        return [dict(row) for row in rows]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)