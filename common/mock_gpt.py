"""
Mock GPT Implementation
Deterministic content generation for testing and development
"""
import json
import hashlib
from typing import Dict, List, Any

class MockGPT:
    def __init__(self):
        self.templates = {
            "blog_outline": {
                "short": "# {topic}\n\n## Introduction\n{topic} is transforming how businesses operate.\n\n## Key Benefits\n- Improved efficiency\n- Cost reduction\n- Better scalability\n\n## Conclusion\nAdopting {topic} gives competitive advantage.",
                "medium": "# {topic}: Complete Guide\n\n## Introduction\n{topic} represents a paradigm shift in modern technology.\n\n## Core Concepts\n### What is {topic}?\n{topic} enables organizations to streamline operations.\n\n### Why {topic} Matters\n- Enhanced productivity\n- Reduced operational costs\n- Improved scalability\n- Better user experience\n\n## Implementation Strategy\n1. Assessment phase\n2. Planning and design\n3. Development and testing\n4. Deployment and monitoring\n\n## Best Practices\n- Start with pilot projects\n- Focus on user training\n- Monitor performance metrics\n- Iterate based on feedback\n\n## Conclusion\n{topic} adoption requires careful planning but delivers significant ROI.",
                "long": "# The Complete Guide to {topic}\n\n## Executive Summary\n{topic} is revolutionizing how organizations approach digital transformation.\n\n## Introduction\nIn today's rapidly evolving digital landscape, {topic} has emerged as a critical technology for businesses seeking competitive advantage.\n\n## Understanding {topic}\n### Definition and Core Principles\n{topic} encompasses a set of technologies and methodologies designed to optimize business processes.\n\n### Historical Context\nThe evolution of {topic} can be traced back to early automation efforts in the 1990s.\n\n## Technical Architecture\n### System Components\n- Core processing engine\n- Data management layer\n- User interface components\n- Integration APIs\n\n### Scalability Considerations\n{topic} systems must be designed to handle varying workloads efficiently.\n\n## Implementation Roadmap\n### Phase 1: Discovery and Planning\n- Stakeholder alignment\n- Requirements gathering\n- Technology assessment\n\n### Phase 2: Development and Testing\n- Prototype development\n- User acceptance testing\n- Performance optimization\n\n### Phase 3: Deployment and Adoption\n- Phased rollout strategy\n- User training programs\n- Change management\n\n## ROI and Business Impact\n### Quantifiable Benefits\n- 30-50% reduction in processing time\n- 20-40% cost savings\n- Improved accuracy and compliance\n\n### Success Metrics\n- User adoption rates\n- Process efficiency gains\n- Customer satisfaction scores\n\n## Conclusion\n{topic} implementation requires strategic planning but delivers transformative results for organizations ready to embrace digital innovation."
            },
            "ad_copy": {
                "search": "Headline: {product} - {benefit}\nDescription: Transform your business with {product}. {cta}",
                "display": "🚀 {product}\n\n{benefit} in minutes, not hours.\n\n✅ Easy setup\n✅ Proven results\n✅ 24/7 support\n\n{cta}",
                "social": "Ready to {benefit}? {product} makes it simple.\n\n{cta} 👈"
            },
            "email_subject": {
                "promotional": "{urgency} {benefit} with {product}",
                "newsletter": "Weekly insights: {topic} trends and tips",
                "nurture": "How {product} helps you {benefit}"
            },
            "social_post": {
                "linkedin": "🔥 {topic} insight:\n\n{key_point}\n\nThis is why {product} focuses on {benefit}.\n\nWhat's your experience with {topic}? Share below! 👇\n\n#technology #innovation #business",
                "twitter": "🚀 {key_point}\n\nThat's the power of {product} for {benefit}.\n\n{cta}",
                "youtube": "📹 New video: \"{topic} - Complete Guide\"\n\nLearn how to {benefit} with {product}.\n\n🔗 Watch now: [link]\n\n#tutorial #tech #howto"
            }
        }
    
    def generate_content(self, prompt: str, content_type: str, **kwargs) -> Dict[str, Any]:
        """Generate deterministic content based on prompt and type"""
        
        # Create deterministic seed from prompt
        seed = hashlib.md5(prompt.encode()).hexdigest()[:8]
        
        # Extract parameters from kwargs
        topic = kwargs.get('topic', 'AI Technology')
        product = kwargs.get('product', 'Atom Cloud')
        benefit = kwargs.get('benefit', 'scale faster')
        length = kwargs.get('length', 'medium')
        urgency = kwargs.get('urgency', 'Limited Time:')
        cta = kwargs.get('cta', 'Get started today')
        key_point = kwargs.get('key_point', 'Innovation drives success')
        
        # Get template
        template_category = self.templates.get(content_type, {})
        if isinstance(template_category, dict):
            template = template_category.get(length, list(template_category.values())[0])
        else:
            template = template_category
        
        # Generate content
        try:
            content = template.format(
                topic=topic,
                product=product,
                benefit=benefit,
                urgency=urgency,
                cta=cta,
                key_point=key_point
            )
        except KeyError as e:
            content = f"Generated content for {content_type}: {prompt}"
        
        # Calculate token estimate (rough approximation)
        token_estimate = len(content.split()) * 1.3
        
        return {
            "content": content,
            "tokens_used": int(token_estimate),
            "confidence": 0.85,
            "seed": seed,
            "content_type": content_type,
            "parameters": kwargs
        }
    
    def generate_variants(self, prompt: str, content_type: str, count: int = 3, **kwargs) -> List[Dict[str, Any]]:
        """Generate multiple content variants"""
        variants = []
        
        for i in range(count):
            # Modify prompt slightly for each variant
            variant_prompt = f"{prompt} (variant {i+1})"
            variant = self.generate_content(variant_prompt, content_type, **kwargs)
            variant["variant_id"] = i + 1
            variants.append(variant)
        
        return variants
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text"""
        return int(len(text.split()) * 1.3)