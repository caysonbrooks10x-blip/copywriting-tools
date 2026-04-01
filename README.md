# Copywriting Tools Suite

AI-powered marketing copy generation with Ollama support and intelligent rule-based fallback.

## Features

- **Headline Generator** - Create compelling headlines in multiple styles
- **Email Subject Lines** - Generate high-converting email subjects
- **Landing Page Copy** - Complete landing page content generation
- **Social Media Posts** - Platform-optimized posts for Twitter, LinkedIn, Facebook
- **Product Descriptions** - Compelling product copy

## Quick Start

### CLI Installation

```bash
cd ~/portfolio-products/05-copywriting/copywriting-tools
pip install -r requirements.txt
```

### CLI Usage

```bash
# Generate headlines
python cli.py headline --count 5

# Generate email subjects
python cli.py email --topic "new feature launch"

# Generate landing page copy
python cli.py landing

# Generate social posts
python cli.py social --platform linkedin --count 3

# Generate product description
python cli.py product --name "MyProduct" --audience "startups"

# Generate everything at once
python cli.py all

# JSON output
python cli.py headline --json
```

### Web UI

```bash
# Start the web server
python app.py

# Open in browser: http://localhost:5000
```

Options:
- `--host HOST` - Host to bind (default: 0.0.0.0)
- `--port PORT` - Port to bind (default: 5000)
- `--debug` - Enable debug mode

## Ollama Integration

The tools automatically use Ollama when available for more sophisticated copy generation:

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull llama3.2

# The tools will automatically detect and use Ollama
```

If Ollama is not available, the tools fall back to an intelligent rule-based engine that still produces quality marketing copy.

## Architecture

```
copywriter.py   - Core engine with Ollama + rule-based fallback
cli.py          - Command-line interface
app.py          - Flask web application
requirements.txt
```

## Requirements

- Python 3.9+
- Flask (for web UI)
- Ollama + LLM model (optional, for AI-powered generation)
