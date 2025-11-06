"""
HTTP Client with Retry and Rate Limiting
For agent-to-CRM communication with reliability
"""
import asyncio
import time
from typing import Dict, Any, Optional
import httpx
from dataclasses import dataclass

class TokenBucket:
    def __init__(self, rate: int, capacity: int = None):
        self.rate = rate  # tokens per second
        self.capacity = capacity or rate
        self.tokens = self.capacity
        self.last_update = time.time()
    
    async def acquire(self, tokens: int = 1):
        """Acquire tokens from bucket"""
        now = time.time()
        # Add tokens based on elapsed time
        elapsed = now - self.last_update
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        self.last_update = now
        
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        
        # Wait for tokens to be available
        wait_time = (tokens - self.tokens) / self.rate
        await asyncio.sleep(wait_time)
        self.tokens = 0
        return True

class ExponentialBackoff:
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
    
    async def execute(self, func):
        """Execute function with exponential backoff retry"""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return await func()
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = self.base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise last_exception

class CRMClient:
    def __init__(self, base_url: str, rate_limit: int = 10):
        self.base_url = base_url.rstrip('/')
        self.rate_limiter = TokenBucket(rate_limit)
        self.retry_config = ExponentialBackoff(max_retries=3)
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def post_proposal(self, proposal: Dict) -> Dict:
        """Post proposal to CRM with retry and rate limiting"""
        await self.rate_limiter.acquire()
        
        async def _request():
            response = await self.client.post(
                f"{self.base_url}/crm/proposals",
                json=proposal
            )
            response.raise_for_status()
            return response.json()
        
        return await self.retry_config.execute(_request)
    
    async def post_log(self, log_data: Dict) -> Dict:
        """Post agent task log to CRM"""
        await self.rate_limiter.acquire()
        
        async def _request():
            response = await self.client.post(
                f"{self.base_url}/crm/logs",
                json=log_data
            )
            response.raise_for_status()
            return response.json()
        
        return await self.retry_config.execute(_request)
    
    async def get_proposal(self, proposal_id: str) -> Dict:
        """Get proposal details"""
        await self.rate_limiter.acquire()
        
        async def _request():
            response = await self.client.get(
                f"{self.base_url}/crm/proposals/{proposal_id}"
            )
            response.raise_for_status()
            return response.json()
        
        return await self.retry_config.execute(_request)
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()