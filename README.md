# Geopolitical Update System

A minimal v1 system for daily geopolitical news collection and  report generation.

## Overview

This system automatically collects news from RSS feeds for US, Israel, and Iran, analyzes geopolitical perspectives and impacts using LLMs and generates structured daily Word reports.


- **Report Generator**: Compiles analysis into structured Word documents

### Data Flow
1. Collect RSS articles for configured countries
2. Deduplicate and normalize article data
3. Run LLM analysis agents (today's updates, perspectives, impacts)
4. Generate Word report with structured sections

### Prerequisites
- Python 3.9+
- Hugging Face account with API token/ Groq Account with API token

### Installation

1. Clone/setup project
2. Create virtual environment: `python3 -m venv .venv`
3. Activate: `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env`:
   ```
   HUGGINGFACE_API_TOKEN=your_hf_token
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-supabase-anon-key
   ```

### Configuration

- `config/countries.yml`: RSS feeds and keywords per country
- `.env`: API keys and database credentials

## Usage

### Manual Run
```bash
source .venv/bin/activate
python src/main.py
```

## Limitations

- RSS feeds may have rate limits or anti-bot measures
- LLM free tier has usage limits

## Future Improvements (v2)

- Add more countries/regions
- Dashboard UI
- Historical trend analysis
