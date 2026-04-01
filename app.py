#!/usr/bin/env python3
"""
Web UI for the copywriting tools suite using Flask.
"""

import os
import json
from flask import Flask, render_template, request, jsonify, Response
from copywriter import create_engine, OLLAMA_AVAILABLE, RuleBasedCopyEngine

app = Flask(__name__)
app.config['SECRET_KEY'] = 'copywriting-tools-secret-key-change-in-production'

# Global engine instance
engine = None


def get_engine():
    global engine
    if engine is None:
        model = request.args.get('model', 'llama3.2') if request else 'llama3.2'
        engine = create_engine(model=model)
    return engine


# ============================================================================
# HTML TEMPLATES
# ============================================================================

INDEX_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Copywriting Tools Suite</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #e0e0e0;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        header {
            text-align: center;
            padding: 40px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            margin-bottom: 40px;
        }
        h1 { color: #fff; font-size: 2.5em; margin-bottom: 10px; }
        .subtitle { color: #888; font-size: 1.1em; }
        .status {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            margin-top: 15px;
        }
        .status.available { background: #10b981; color: #fff; }
        .status.unavailable { background: #f59e0b; color: #000; }
        
        .tools-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 25px;
            margin-bottom: 40px;
        }
        .tool-card {
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 25px;
            border: 1px solid rgba(255,255,255,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .tool-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        .tool-card h3 {
            color: #fff;
            margin-bottom: 10px;
            font-size: 1.3em;
        }
        .tool-card p { color: #999; margin-bottom: 20px; font-size: 0.95em; }
        
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; color: #aaa; font-size: 0.9em; }
        input, select, textarea {
            width: 100%;
            padding: 12px;
            background: rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 8px;
            color: #fff;
            font-size: 1em;
        }
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #6366f1;
        }
        button {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            color: #fff;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: opacity 0.2s;
        }
        button:hover { opacity: 0.9; }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        
        .result {
            margin-top: 20px;
            padding: 20px;
            background: rgba(0,0,0,0.3);
            border-radius: 8px;
            border-left: 4px solid #6366f1;
            display: none;
        }
        .result.show { display: block; }
        .result-text { white-space: pre-wrap; line-height: 1.6; }
        .result-text li { margin: 8px 0; padding-left: 10px; }
        
        .loading {
            display: inline-block;
            width: 20px; height: 20px;
            border: 2px solid #fff;
            border-radius: 50%;
            border-top-color: transparent;
            animation: spin 1s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        
        .footer {
            text-align: center;
            padding: 30px;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid rgba(255,255,255,0.1);
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>✍️ Copywriting Tools Suite</h1>
            <p class="subtitle">AI-powered marketing copy generation with rule-based fallback</p>
            <span class="status ''' + ('available">✓ Ollama Connected' if OLLAMA_AVAILABLE else 'unavailable">⚠ Rule-Based Mode') + '''</span>
        </header>
        
        <div class="tools-grid">
            <!-- Headline Generator -->
            <div class="tool-card">
                <h3>🎯 Headline Generator</h3>
                <p>Create compelling headlines in various styles</p>
                <form onsubmit="generateHeadline(event)">
                    <div class="form-group">
                        <label>Style</label>
                        <select id="headline-style">
                            <option value="direct">Direct & Benefit-Focused</option>
                            <option value="question">Question-Based</option>
                            <option value="how">How-To Format</option>
                            <option value="announcement">Announcement</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Count</label>
                        <input type="number" id="headline-count" value="3" min="1" max="10">
                    </div>
                    <button type="submit">Generate Headlines</button>
                </form>
                <div class="result" id="headline-result">
                    <div class="result-text" id="headline-output"></div>
                </div>
            </div>
            
            <!-- Email Subject Lines -->
            <div class="tool-card">
                <h3>📧 Email Subject Lines</h3>
                <p>Generate high-converting email subject lines</p>
                <form onsubmit="generateEmail(event)">
                    <div class="form-group">
                        <label>Campaign Topic</label>
                        <input type="text" id="email-topic" placeholder="e.g., New feature launch" value="productivity boost">
                    </div>
                    <div class="form-group">
                        <label>Count</label>
                        <input type="number" id="email-count" value="5" min="1" max="10">
                    </div>
                    <button type="submit">Generate Subjects</button>
                </form>
                <div class="result" id="email-result">
                    <div class="result-text" id="email-output"></div>
                </div>
            </div>
            
            <!-- Landing Page -->
            <div class="tool-card">
                <h3>🚀 Landing Page Copy</h3>
                <p>Generate complete landing page content</p>
                <form onsubmit="generateLanding(event)">
                    <div class="form-group">
                        <label>Product Name</label>
                        <input type="text" id="landing-product" placeholder="Your product name" value="CloudSync">
                    </div>
                    <div class="form-group">
                        <label>Target Audience</label>
                        <input type="text" id="landing-audience" placeholder="e.g., SaaS startups" value="marketing teams">
                    </div>
                    <button type="submit">Generate Copy</button>
                </form>
                <div class="result" id="landing-result">
                    <div class="result-text" id="landing-output"></div>
                </div>
            </div>
            
            <!-- Social Media -->
            <div class="tool-card">
                <h3>📱 Social Media Posts</h3>
                <p>Create engaging posts for Twitter, LinkedIn, or Facebook</p>
                <form onsubmit="generateSocial(event)">
                    <div class="form-group">
                        <label>Platform</label>
                        <select id="social-platform">
                            <option value="twitter">Twitter/X</option>
                            <option value="linkedin">LinkedIn</option>
                            <option value="facebook">Facebook</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Topic</label>
                        <input type="text" id="social-topic" placeholder="Post topic" value="workflow automation">
                    </div>
                    <div class="form-group">
                        <label>Count</label>
                        <input type="number" id="social-count" value="2" min="1" max="5">
                    </div>
                    <button type="submit">Generate Posts</button>
                </form>
                <div class="result" id="social-result">
                    <div class="result-text" id="social-output"></div>
                </div>
            </div>
            
            <!-- Product Description -->
            <div class="tool-card">
                <h3>📦 Product Description</h3>
                <p>Write compelling product descriptions</p>
                <form onsubmit="generateProduct(event)">
                    <div class="form-group">
                        <label>Product Name</label>
                        <input type="text" id="product-name" placeholder="Your product" value="ProFlow">
                    </div>
                    <div class="form-group">
                        <label>Target Audience</label>
                        <input type="text" id="product-audience" placeholder="e.g., freelancers" value="busy professionals">
                    </div>
                    <button type="submit">Generate Description</button>
                </form>
                <div class="result" id="product-result">
                    <div class="result-text" id="product-output"></div>
                </div>
            </div>
            
            <!-- Bulk Generator -->
            <div class="tool-card">
                <h3>⚡ Quick Generate All</h3>
                <p>Generate samples of all copy types at once</p>
                <form onsubmit="generateAll(event)">
                    <div class="form-group">
                        <label>Product/Brand Name</label>
                        <input type="text" id="all-product" placeholder="Your brand" value="GrowthKit">
                    </div>
                    <button type="submit">Generate Everything</button>
                </form>
                <div class="result" id="all-result">
                    <div class="result-text" id="all-output"></div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>Powered by Ollama (when available) with intelligent rule-based fallback</p>
        </div>
    </div>
    
    <script>
        function showLoading(btn) {
            btn.innerHTML = '<span class="loading"></span> Generating...';
            btn.disabled = true;
        }
        
        function hideLoading(btn, text) {
            btn.innerHTML = text;
            btn.disabled = false;
        }
        
        function showResult(id, outputId, content) {
            const result = document.getElementById(id);
            const output = document.getElementById(outputId);
            output.innerHTML = content;
            result.classList.add('show');
        }
        
        async function generateHeadline(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/headline?' + new URLSearchParams({
                    style: document.getElementById('headline-style').value,
                    count: document.getElementById('headline-count').value
                }));
                const data = await res.json();
                showResult('headline-result', 'headline-output', 
                    data.headlines.map((h, i) => `${i+1}. ${h}`).join('\\n'));
            } catch (err) {
                showResult('headline-result', 'headline-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Headlines');
        }
        
        async function generateEmail(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/email?' + new URLSearchParams({
                    topic: document.getElementById('email-topic').value,
                    count: document.getElementById('email-count').value
                }));
                const data = await res.json();
                showResult('email-result', 'email-output',
                    data.subjects.map((s, i) => `${i+1}. ${s}`).join('\\n'));
            } catch (err) {
                showResult('email-result', 'email-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Subjects');
        }
        
        async function generateLanding(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/landing?' + new URLSearchParams({
                    product: document.getElementById('landing-product').value,
                    audience: document.getElementById('landing-audience').value
                }));
                const data = await res.json();
                showResult('landing-result', 'landing-output', data.copy);
            } catch (err) {
                showResult('landing-result', 'landing-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Copy');
        }
        
        async function generateSocial(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/social?' + new URLSearchParams({
                    platform: document.getElementById('social-platform').value,
                    topic: document.getElementById('social-topic').value,
                    count: document.getElementById('social-count').value
                }));
                const data = await res.json();
                showResult('social-result', 'social-output',
                    data.posts.map((p, i) => `--- Post ${i+1} ---\\n${p}`).join('\\n'));
            } catch (err) {
                showResult('social-result', 'social-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Posts');
        }
        
        async function generateProduct(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/product?' + new URLSearchParams({
                    name: document.getElementById('product-name').value,
                    audience: document.getElementById('product-audience').value
                }));
                const data = await res.json();
                showResult('product-result', 'product-output', data.description);
            } catch (err) {
                showResult('product-result', 'product-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Description');
        }
        
        async function generateAll(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            showLoading(btn);
            
            try {
                const res = await fetch('/api/all?' + new URLSearchParams({
                    product: document.getElementById('all-product').value
                }));
                const data = await res.json();
                showResult('all-result', 'all-output', data.content);
            } catch (err) {
                showResult('all-result', 'all-output', 'Error: ' + err.message);
            }
            
            hideLoading(btn, 'Generate Everything');
        }
    </script>
</body>
</html>
'''


# ============================================================================
# API ROUTES
# ============================================================================

@app.route('/')
def index():
    return INDEX_HTML


@app.route('/api/headline')
def api_headline():
    style = request.args.get('style', 'direct')
    count = int(request.args.get('count', 3))
    
    eng = get_engine()
    headlines = [eng.generate_copy('headline', style=style) for _ in range(count)]
    
    return jsonify({'headlines': headlines})


@app.route('/api/email')
def api_email():
    topic = request.args.get('topic', 'productivity')
    count = int(request.args.get('count', 5))
    
    eng = get_engine()
    subjects = []
    for _ in range(count):
        eng.rule_engine.fillers['topic'] = [topic] + eng.rule_engine.fillers['topic']
        subject = eng.generate_copy('email_subject', topic=topic)
        subjects.append(subject)
    
    return jsonify({'subjects': subjects})


@app.route('/api/landing')
def api_landing():
    product = request.args.get('product', 'ProFlow')
    audience = request.args.get('audience', 'professionals')
    
    eng = get_engine()
    eng.rule_engine.fillers['product'] = [product] + eng.rule_engine.fillers['product']
    eng.rule_engine.fillers['audience'] = [audience] + eng.rule_engine.fillers['audience']
    
    copy = eng.rule_engine.generate_full_landing_copy()
    
    formatted = f'''HEADLINE:
{copy['headline']}

SUBHEADLINE:
{copy['subheadline']}

HERO DESCRIPTION:
{copy['hero_description']}

KEY BENEFITS:
''' + '\n'.join(f'{i+1}. {b}' for i, b in enumerate(copy['benefits'])) + f'''

PRIMARY CTA: {copy['cta_primary']}
SECONDARY CTA: {copy['cta_secondary']}

SOCIAL PROOF: {copy['social_proof']}'''
    
    return jsonify({'copy': formatted})


@app.route('/api/social')
def api_social():
    platform = request.args.get('platform', 'twitter')
    topic = request.args.get('topic', 'our product')
    count = int(request.args.get('count', 2))
    
    eng = get_engine()
    eng.rule_engine.fillers['topic'] = [topic] + eng.rule_engine.fillers['topic']
    
    posts = [eng.generate_copy('social_post', platform=platform, topic=topic) for _ in range(count)]
    
    return jsonify({'posts': posts})


@app.route('/api/product')
def api_product():
    name = request.args.get('name', 'ProFlow')
    audience = request.args.get('audience', 'professionals')
    
    eng = get_engine()
    eng.rule_engine.fillers['product'] = [name] + eng.rule_engine.fillers['product']
    eng.rule_engine.fillers['audience'] = [audience] + eng.rule_engine.fillers['audience']
    
    description = eng.generate_copy('product_description', product=name, audience=audience)
    
    return jsonify({'description': description})


@app.route('/api/all')
def api_all():
    product = request.args.get('product', 'GrowthKit')
    
    eng = get_engine()
    eng.rule_engine.fillers['product'] = [product] + eng.rule_engine.fillers['product']
    
    headline = eng.generate_copy('headline')
    subject = eng.generate_copy('email_subject')
    description = eng.generate_copy('product_description')
    
    twitter_post = eng.generate_copy('social_post', platform='twitter')
    linkedin_post = eng.generate_copy('social_post', platform='linkedin')
    
    content = f'''====================================
HEADLINES
====================================
{headline}

====================================
EMAIL SUBJECT LINE
====================================
{subject}

====================================
PRODUCT DESCRIPTION
====================================
{description}

====================================
SOCIAL POSTS
====================================
[Twitter]
{twitter_post}

[LinkedIn]
{linkedin_post}

===================================='''
    
    return jsonify({'content': content})


@app.route('/api/status')
def api_status():
    return jsonify({
        'ollama_available': OLLAMA_AVAILABLE,
        'model': 'llama3.2'
    })


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    args = parser.parse_args()
    
    print(f"Starting Copywriting Tools Web UI...")
    print(f"Ollama status: {'Available' if OLLAMA_AVAILABLE else 'Not available (using rule-based)'}")
    print(f"Open http://{args.host}:{args.port} in your browser")
    
    app.run(host=args.host, port=args.port, debug=args.debug)
