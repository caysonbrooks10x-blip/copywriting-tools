"""
Core copywriting engine with Ollama integration and rule-based fallback.
"""

import json
import random
import re
import subprocess
import sys
from typing import Optional, Dict, List, Any

# Try to import ollama, but make it optional
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


# ============================================================================
# RULE-BASED COPY TEMPLATES
# ============================================================================

HEADLINE_TEMPLATES = [
    "Transform Your {pain_point} Into {benefit} — Starting Today",
    "The Ultimate Guide to {topic}: Everything You Need to Know",
    "Why {audience} Are Switching to {solution} (And What You Should Know)",
    "Stop Struggling with {pain_point}. Start {benefit}.",
    "How to {goal} in {timeframe} — {method}",
    "Introducing {product}: The {adjective} Way to {benefit}",
    "What No One Tells You About {topic}",
    "The {number}-Step {method} to {benefit}",
    "{audience}: Here's Why {solution} Changes Everything",
    "Finally, {solution} That Actually Works for {audience}",
]

SUBHEADLINE_TEMPLATES = [
    "Discover the secrets behind {benefit} and how it can transform your {context}",
    "Join thousands of {audience} who have already experienced {benefit}",
    "A proven approach to {goal} that delivers results in as little as {timeframe}",
    "Designed specifically for {audience} who want to {goal}",
    "The missing piece you've been looking for in {topic}",
]

CTA_TEMPLATES = [
    "Get Started Free — No Credit Card Required",
    "Try It Now and See Results in 30 Days or Your Money Back",
    "Claim Your Free Trial Today",
    "Start Your Journey to {benefit} — Click Here",
    "Limited Time: Sign Up Now for {discount} Off",
    "Join {count}+ Happy Customers",
    "Discover More — No Commitment Required",
]

BENEFIT_BULLETS = [
    "Save {time_amount} per week with automated workflows",
    "Achieve {metric} improvement in just {timeframe}",
    "Reduce {pain_point} by up to {percentage}%",
    "Get instant access to {feature} — no setup required",
    "Join {count}+ satisfied users who transformed their {context}",
    "24/7 support from our expert {audience} team",
    "Zero hidden fees — transparent pricing, always",
    "Scale from startup to enterprise without switching tools",
]

PRODUCT_DESCRIPTIONS = [
    "{product} is the {adjective} solution for {audience} who want to {benefit}.",
    "Built by {audience} for {audience}, {product} delivers {metric} results.",
    "Experience the difference with {product} — where {feature} meets {benefit}.",
    "More than just a tool: {product} is your partner in achieving {goal}.",
    "Designed to solve {pain_point}, {product} empowers you to {goal} effortlessly.",
]

SOCIAL_PROOF = [
    "{count}+ {audience} already trust us",
    "Rated {rating} stars by over {count} reviewers",
    "Used by teams at {company_list}",
    "Featured in {publication_list}",
    "{percentage}% of customers report {benefit} within {timeframe}",
]


# ============================================================================
# RULE-BASED COPY ENGINE
# ============================================================================

class RuleBasedCopyEngine:
    """Generate marketing copy using templates and randomization."""

    def __init__(self):
        self.fillers = {
            'pain_point': [
                'manual tasks', 'siloed data', 'slow workflows', 'team confusion',
                'costly errors', 'steep learning curves', 'compliance headaches',
                'scaling challenges', 'customer churn', 'low engagement'
            ],
            'benefit': [
                'unprecedented efficiency', 'seamless collaboration', 'rapid growth',
                'total clarity', 'measurable ROI', 'effortless scaling',
                'real-time insights', 'customer loyalty', 'team alignment', 'peace of mind'
            ],
            'topic': [
                'modern marketing', 'digital transformation', 'customer success',
                'team productivity', 'data-driven decisions', 'agile workflows'
            ],
            'audience': [
                'startups', 'small businesses', 'enterprise teams', 'freelancers',
                'marketing professionals', 'product managers', 'developers'
            ],
            'solution': [
                'our platform', 'this approach', 'the right tool', 'our solution',
                'modern automation', 'intelligent workflows'
            ],
            'product': [
                'ProFlow', 'CloudSync', 'DataVault', 'TeamHub', 'AutoScale',
                'GrowthKit', 'LaunchPad', 'InsightPro'
            ],
            'adjective': [
                'powerful', 'intuitive', 'game-changing', 'revolutionary',
                'enterprise-grade', 'cutting-edge', 'proven', 'all-in-one'
            ],
            'timeframe': [
                '30 days', 'just 2 weeks', 'as little as one week',
                'under 24 hours', '30 minutes a day', '90 days'
            ],
            'method': [
                'science-backed', 'battle-tested', 'industry-proven',
                'expert-developed', 'data-driven', 'customer-approved'
            ],
            'goal': [
                'double your productivity', 'cut costs by half', 'triple your reach',
                'scale without limits', 'transform your workflow', 'boost engagement'
            ],
            'metric': [
                '3x', '5x', '10x', '40%', '60%', '200%', 'remarkable', 'measurable'
            ],
            'context': [
                'business', 'daily operations', 'team dynamics', 'bottom line',
                'customer experience', 'growth strategy'
            ],
            'discount': [
                '20%', '30%', '50%', 'first month free', 'exclusive bonus'
            ],
            'count': [
                '1,000', '5,000', '10,000', '50,000', '100,000', '1M+'
            ],
            'percentage': [
                '85', '90', '95', '87', '92', '78'
            ],
            'time_amount': [
                '10 hours', '5 hours', '15 hours', '20 hours', '8 hours'
            ],
            'feature': [
                'advanced analytics', 'smart automation', 'real-time sync',
                'AI-powered insights', 'custom integrations', 'one-click export'
            ],
            'rating': [
                '4.8', '4.9', '5.0', '4.7', '4.6'
            ],
            'company_list': [
                'Fortune 500 companies', 'top SaaS startups', 'leading agencies',
                'global enterprises', 'industry innovators'
            ],
            'publication_list': [
                'TechCrunch', 'Forbes', 'Wired', 'The Verge', 'Fast Company'
            ],
            'number': [
                '3', '5', '7', '4', '6'
            ]
        }

    def _fill_template(self, template: str) -> str:
        """Fill a template with random values for unfilled placeholders."""
        result = template
        max_iterations = 10
        
        for _ in range(max_iterations):
            match = re.search(r'\{(\w+)\}', result)
            if not match:
                break
            key = match.group(1)
            if key in self.fillers:
                replacement = random.choice(self.fillers[key])
                result = result.replace('{' + key + '}', replacement, 1)
            else:
                result = result.replace('{' + key + '}', f'[{key}]', 1)
        
        return result

    def generate_headline(self, style: str = 'direct') -> str:
        """Generate a marketing headline."""
        if style == 'question':
            templates = [t for t in HEADLINE_TEMPLATES if '?' in t or 'Why' in t or 'What' in t]
        elif style == 'how':
            templates = [t for t in HEADLINE_TEMPLATES if 'How' in t]
        elif style == 'announcement':
            templates = [t for t in HEADLINE_TEMPLATES if 'Introducing' in t]
        else:
            templates = HEADLINE_TEMPLATES
        
        return self._fill_template(random.choice(templates))

    def generate_subheadline(self) -> str:
        """Generate a subheadline."""
        return self._fill_template(random.choice(SUBHEADLINE_TEMPLATES))

    def generate_cta(self, style: str = 'standard') -> str:
        """Generate a call-to-action."""
        if style == 'urgency':
            templates = [t for t in CTA_TEMPLATES if 'Limited' in t or 'Now' in t]
        elif style == 'social':
            templates = [t for t in CTA_TEMPLATES if 'Join' in t]
        else:
            templates = CTA_TEMPLATES
        return self._fill_template(random.choice(templates))

    def generate_benefits_list(self, count: int = 4) -> List[str]:
        """Generate a list of benefit bullets."""
        results = []
        used_templates = []
        for _ in range(count):
            available = [t for t in BENEFIT_BULLETS if t not in used_templates]
            if not available:
                available = BENEFIT_BULLETS
            template = random.choice(available)
            used_templates.append(template)
            results.append(self._fill_template(template))
        return results

    def generate_product_description(self) -> str:
        """Generate a product description."""
        return self._fill_template(random.choice(PRODUCT_DESCRIPTIONS))

    def generate_social_proof(self) -> str:
        """Generate social proof text."""
        return self._fill_template(random.choice(SOCIAL_PROOF))

    def generate_email_subject(self) -> str:
        """Generate email subject lines."""
        subjects = [
            "Quick question about {goal}",
            "Don't miss this: {benefit} inside",
            "Last chance: {discount} ends tonight",
            "The secret to {benefit} (revealed)",
            "We noticed you're interested in {topic}",
            "Your {context} transformation starts here",
            "Breaking: {solution} just got better",
        ]
        return self._fill_template(random.choice(subjects))

    def generate_social_post(self, platform: str = 'twitter') -> str:
        """Generate social media posts."""
        if platform == 'linkedin':
            templates = [
                "Thrilled to share that we've helped {count}+ {audience} achieve {benefit}. "
                "The journey wasn't easy, but the results speak for themselves. {goal}? "
                "Let's connect.",
                "After years of solving {pain_point}, we realized the real secret: "
                "{benefit}. Here's what we learned...",
            ]
        elif platform == 'twitter':
            templates = [
                "Hot take: {benefit} is the future. {count}+ teams agree. "
                "What's your biggest {pain_point}? Drop it below.",
                "Just helped a client {goal}. In {timeframe}. The {method} approach works.",
            ]
        else:
            templates = [
                "Exciting news! {product} now delivers {benefit} like never before.",
            ]
        return self._fill_template(random.choice(templates))

    def generate_full_landing_copy(self) -> Dict[str, Any]:
        """Generate complete landing page copy."""
        return {
            'headline': self.generate_headline(),
            'subheadline': self.generate_subheadline(),
            'hero_description': self.generate_product_description(),
            'benefits': self.generate_benefits_list(5),
            'cta_primary': self.generate_cta('urgency'),
            'cta_secondary': self.generate_cta('standard'),
            'social_proof': self.generate_social_proof(),
        }


# ============================================================================
# OLLAMA COPY ENGINE
# ============================================================================

class OllamaCopyEngine:
    """Generate copy using Ollama LLM with rule-based fallback."""

    def __init__(self, model: str = 'llama3.2'):
        self.model = model
        self.rule_engine = RuleBasedCopyEngine()
        self._test_connection()

    def _test_connection(self):
        """Test if Ollama is available."""
        if not OLLAMA_AVAILABLE:
            print("Ollama package not available, using rule-based engine")
            return
        
        try:
            subprocess.run(['ollama', 'list'], capture_output=True, timeout=5)
            print(f"Ollama available, using model: {self.model}")
        except Exception as e:
            print(f"Ollama not available ({e}), falling back to rule-based engine")

    def _call_ollama(self, prompt: str) -> Optional[str]:
        """Call Ollama API."""
        if not OLLAMA_AVAILABLE:
            return None
        
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={'temperature': 0.8, 'max_tokens': 500}
            )
            return response['response'].strip()
        except Exception as e:
            print(f"Ollama error: {e}")
            return None

    def generate_copy(self, copy_type: str, **kwargs) -> str:
        """Generate copy using Ollama or fallback to rule-based."""
        # Try Ollama first
        if OLLAMA_AVAILABLE:
            prompt = self._build_prompt(copy_type, **kwargs)
            result = self._call_ollama(prompt)
            if result:
                return result

        # Fallback to rule-based
        return self._generate_rule_based(copy_type, **kwargs)

    def _build_prompt(self, copy_type: str, **kwargs) -> str:
        """Build prompt for Ollama."""
        base_prompts = {
            'headline': f"Generate a compelling marketing headline. Style: {kwargs.get('style', 'direct')}. "
                       f"Topic: {kwargs.get('topic', 'productivity')}. Audience: {kwargs.get('audience', 'professionals')}. "
                       f"Make it catchy, benefit-focused, and under 10 words.",
            
            'email_subject': f"Generate 5 email subject lines for a campaign about {kwargs.get('topic', 'our product')}. "
                           f"Mix of curiosity, urgency, and value propositions. Number each one.",
            
            'landing_page': f"Generate compelling landing page copy for a SaaS product. "
                           f"Product: {kwargs.get('product', 'a productivity tool')}. "
                           f"Target: {kwargs.get('audience', 'busy professionals')}. "
                           f"Include: headline, subheadline, 3 benefit bullets, and CTA.",
            
            'social_post': f"Write an engaging {kwargs.get('platform', 'Twitter')} post about {kwargs.get('topic', 'our product')}. "
                          f"Include a hook, value proposition, and call to action. Keep it {kwargs.get('platform', 'Twitter')}-appropriate length.",
            
            'product_description': f"Write a compelling product description for {kwargs.get('product', 'a SaaS tool')}. "
                                   f"Target audience: {kwargs.get('audience', 'professionals')}. "
                                   f"Focus on benefits, not features. 2-3 sentences max.",
        }
        
        return base_prompts.get(copy_type, f"Generate marketing copy: {copy_type}")

    def _generate_rule_based(self, copy_type: str, **kwargs) -> str:
        """Generate copy using rules."""
        generators = {
            'headline': lambda: self.rule_engine.generate_headline(kwargs.get('style', 'direct')),
            'email_subject': lambda: self.rule_engine.generate_email_subject(),
            'landing_page': lambda: self._format_landing_page(self.rule_engine.generate_full_landing_copy()),
            'social_post': lambda: self.rule_engine.generate_social_post(kwargs.get('platform', 'twitter')),
            'product_description': lambda: self.rule_engine.generate_product_description(),
        }
        
        generator = generators.get(copy_type)
        if generator:
            return generator()
        
        # Default fallback
        return self.rule_engine.generate_headline()

    def _format_landing_page(self, copy: Dict) -> str:
        """Format landing page copy for display."""
        lines = [
            "=" * 60,
            "LANDING PAGE COPY",
            "=" * 60,
            f"\nHEADLINE:\n{copy['headline']}",
            f"\nSUBHEADLINE:\n{copy['subheadline']}",
            f"\nHERO DESCRIPTION:\n{copy['hero_description']}",
            "\nKEY BENEFITS:",
        ]
        for i, benefit in enumerate(copy['benefits'], 1):
            lines.append(f"  {i}. {benefit}")
        
        lines.extend([
            f"\nPRIMARY CTA: {copy['cta_primary']}",
            f"SECONDARY CTA: {copy['cta_secondary']}",
            f"\nSOCIAL PROOF: {copy['social_proof']}",
            "=" * 60,
        ])
        
        return '\n'.join(lines)


# ============================================================================
# MAIN API
# ============================================================================

def create_engine(use_ollama: bool = True, model: str = 'llama3.2') -> OllamaCopyEngine:
    """Create a copy engine instance."""
    return OllamaCopyEngine(model=model)


if __name__ == '__main__':
    # Demo
    engine = create_engine()
    print("\n=== HEADLINE ===")
    print(engine.generate_copy('headline', style='direct'))
    print("\n=== EMAIL SUBJECT ===")
    print(engine.generate_copy('email_subject', topic='productivity'))
    print("\n=== SOCIAL POST ===")
    print(engine.generate_copy('social_post', platform='twitter'))
    print("\n=== LANDING PAGE ===")
    print(engine.generate_copy('landing_page'))
