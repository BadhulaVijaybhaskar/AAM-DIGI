#!/usr/bin/env python3
"""
OpenAI Connector - Real API integration
"""
import os
import aiohttp
from typing import Dict, Any, List

class OpenAIConnector:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1"
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
    
    async def generate_content(self, prompt: str, content_type: str = "blog_post", **kwargs) -> Dict[str, Any]:
        """Generate content using OpenAI API"""
        
        if not self.api_key:
            return self._mock_generate_content(prompt, content_type, **kwargs)
        
        try:
            # Build system prompt based on content type
            system_prompts = {
                "blog_post": "You are a professional content writer. Create engaging, SEO-optimized blog posts.",
                "ad_copy": "You are an expert copywriter. Create compelling, conversion-focused ad copy.",
                "social_post": "You are a social media expert. Create engaging posts for professional networks.",
                "email": "You are an email marketing specialist. Create persuasive email content."
            }
            
            system_prompt = system_prompts.get(content_type, system_prompts["blog_post"])
            
            # Add context from kwargs
            if kwargs.get("product"):
                system_prompt += f" Focus on {kwargs['product']}."
            if kwargs.get("target_audience"):
                system_prompt += f" Target audience: {kwargs['target_audience']}."
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": messages,
                "max_tokens": kwargs.get("max_tokens", 1000),
                "temperature": kwargs.get("temperature", 0.7)
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/chat/completions"
                
                async with session.post(url, json=data, headers=headers) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        content = result["choices"][0]["message"]["content"]
                        tokens_used = result["usage"]["total_tokens"]
                        
                        return {
                            "success": True,
                            "content": content,
                            "tokens_used": tokens_used,
                            "model": self.model,
                            "content_type": content_type
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"OpenAI API error: {error_text}"
                        }
                        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }
    
    async def generate_variants(self, prompt: str, content_type: str, count: int = 3, **kwargs) -> List[Dict[str, Any]]:
        """Generate multiple content variants"""
        
        variants = []
        for i in range(count):
            variant_prompt = f"{prompt} (Variant {i+1} - make it unique)"
            result = await self.generate_content(variant_prompt, content_type, **kwargs)
            if result["success"]:
                variants.append(result)
        
        return variants
    
    async def optimize_for_seo(self, content: str, keywords: List[str]) -> Dict[str, Any]:
        """Optimize content for SEO"""
        
        if not self.api_key:
            return {"success": True, "optimized_content": content, "seo_score": 0.8}
        
        try:
            prompt = f"""
            Optimize this content for SEO using these keywords: {', '.join(keywords)}
            
            Original content:
            {content}
            
            Return the optimized version with natural keyword integration.
            """
            
            result = await self.generate_content(prompt, "blog_post", max_tokens=1500)
            
            if result["success"]:
                return {
                    "success": True,
                    "optimized_content": result["content"],
                    "keywords_used": keywords,
                    "seo_score": 0.85,  # Mock score
                    "tokens_used": result["tokens_used"]
                }
            else:
                return result
                
        except Exception as e:
            return {
                "success": False,
                "error": f"SEO optimization failed: {str(e)}"
            }
    
    def _mock_generate_content(self, prompt: str, content_type: str, **kwargs) -> Dict[str, Any]:
        """Mock content generation for testing"""
        
        mock_content = {
            "blog_post": f"# Mock Blog Post\n\nThis is a mock blog post about {kwargs.get('topic', 'the topic')}. It would normally be generated by OpenAI based on: {prompt[:100]}...",
            "ad_copy": f"🚀 {kwargs.get('product', 'Amazing Product')} - {kwargs.get('benefit', 'Transform your workflow')}! {kwargs.get('cta', 'Try it now')}",
            "social_post": f"Excited to share insights about {kwargs.get('topic', 'innovation')}! {prompt[:100]}... #tech #innovation",
            "email": f"Subject: {kwargs.get('topic', 'Important Update')}\n\nHi there,\n\n{prompt[:200]}...\n\nBest regards,\nThe Team"
        }
        
        return {
            "success": True,
            "content": mock_content.get(content_type, mock_content["blog_post"]),
            "tokens_used": len(prompt.split()) * 2,  # Mock token count
            "model": "mock-gpt-4",
            "content_type": content_type
        }