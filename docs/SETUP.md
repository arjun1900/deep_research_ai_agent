# Setup Guide

Complete installation and setup instructions for the Deep Research AI Agent.

## Prerequisites

### System Requirements
- **Python**: 3.9 or higher
- **Operating System**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: 500MB for dependencies

### Required API Keys

You'll need API keys from the following services:

1. **Anthropic Claude API**

2. **Azure OpenAI API**

3. **Vertex AI (Gemini)**

4. **Serper API**

## Installation Steps

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd deep-research-agent
```

### Step 2: Create Virtual Environment

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed langgraph-0.2.16 langchain-0.2.16 ...
```

### Step 4: Configure Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your favorite text editor:
```bash
nano .env
# or
vim .env
# or
code .env  # VS Code
```

3. Add your API keys:
```env
ANTHROPIC_API_KEY=sk-ant-...
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4.1
GOOGLE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
SERPER_API_KEY=...
```

4. Save and close the file

### Step 5: Create Directory Structure

The agent will auto-create directories, but you can manually create them:

```bash
mkdir -p outputs/reports
mkdir -p outputs/logs
mkdir -p data
mkdir -p tests
```

### Step 6: Verify Installation

Run a quick test:

```bash
python main.py --help
```

**Expected output:**
```
usage: main.py [-h] [--persona PERSONA] [--evaluate] [--interactive] [--log-level {DEBUG,INFO,WARNING,ERROR}]

Deep Research AI Agent - Comprehensive Entity Investigation

optional arguments:
  -h, --help            show this help message and exit
  --persona PERSONA     Target person/entity to investigate
  --evaluate            Run evaluation on test personas
  --interactive         Start interactive mode
  --log-level {DEBUG,INFO,WARNING,ERROR}
                        Logging level
```

## Configuration

### Basic Configuration

Edit `src/config.py` to customize:

```python
class Config:
    # Model Selection
    CLAUDE_MODEL = "claude-sonnet-4-20250514"
    GPT_MODEL = "gpt-4.1"
    GEMINI_MODEL = "gemini-2.0-flash-exp"
    
    # Search Limits
    MAX_SEARCH_ITERATIONS = 10
    MAX_RESULTS_PER_SEARCH = 10
    
    # Rate Limiting
    RATE_LIMIT_CALLS = 50
    RATE_LIMIT_PERIOD = 60  # seconds
```

### Advanced Configuration

#### Adjusting Model Parameters

In `src/models.py`, modify temperature and token limits:

```python
self.claude = ChatAnthropic(
    model=Config.CLAUDE_MODEL,
    temperature=0.0,  # Lower = more deterministic
    max_tokens=4096   # Increase for longer outputs
)
```

#### Customizing Risk Keywords

In `src/config.py`, add domain-specific keywords:

```python
RISK_KEYWORDS = [
    "fraud", "lawsuit", "criminal", "investigation",
    # Add your custom keywords
    "embezzlement", "bribery", "insider trading"
]
```

#### Tuning Confidence Thresholds

```python
MIN_CONFIDENCE_THRESHOLD = 0.6  # Facts below this are flagged
HIGH_CONFIDENCE_THRESHOLD = 0.85  # Facts above this are trusted
```

## Testing Setup

### Step 1: Prepare Test Data

Edit `data/personas.json` to add test personas:

```json
{
  "test_persona_1": {
    "name": "John Doe",
    "description": "Test person for evaluation",
    "known_companies": ["TechCorp"],
    "evaluation_focus": [
      "Professional history",
      "Company affiliations"
    ]
  }
}
```

### Step 2: Define Expected Findings

Edit `data/expected_findings.json`:

```json
{
  "test_persona_1": {
    "critical_facts": [
      "CEO of TechCorp",
      "Founded in 2015",
      "Based in San Francisco"
    ],
    "minimum_expected_red_flags": 0,
    "minimum_expected_connections": 5
  }
}
```

### Step 3: Run Tests

```bash
# Run evaluation
python main.py --evaluate
```

## Usage Examples

### Example 1: Basic Investigation

```bash
python main.py --persona "Elon Musk"
```

### Example 2: With Debug Logging

```bash
python main.py --persona "Elizabeth Holmes" --log-level DEBUG
```

### Example 3: Interactive Mode

```bash
python main.py --interactive
```

Then enter target names interactively:
```
Target name: Sam Bankman-Fried
[Investigation runs...]

Target name: quit
```

### Example 4: Programmatic Usage

Create a Python script:

```python
from agent import DeepResearchAgent
from utils import setup_logging, save_report

# Setup
setup_logging("INFO")

# Initialize
agent = DeepResearchAgent()

# Investigate
report = agent.investigate("Target Name")

# Save
save_report(report, "Target Name")

# Access results
print(f"Risk Level: {report['risk_assessment']['overall_risk_level']}")
print(f"Connections: {report['connections']['statistics']['total_nodes']}")
```

## Troubleshooting

### Issue: API Key Errors

**Error:**
```
ValueError: Missing required API keys in configuration
```

**Solution:**
1. Verify `.env` file exists in project root
2. Check API keys are properly formatted
3. Ensure no spaces around `=` in `.env`
4. Restart terminal/reload environment

### Issue: Module Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'langgraph'
```

**Solution:**
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue: SerpAPI Rate Limits

**Error:**
```
SerpAPI rate limit exceeded
```

**Solution:**
1. Check your SerpAPI dashboard for limits
2. Reduce `MAX_SEARCH_ITERATIONS` in config
3. Add delays between searches
4. Upgrade SerpAPI plan

### Issue: AI Model Errors

**Error:**
```
anthropic.RateLimitError: Rate limit exceeded
```

**Solution:**
1. Check API quota/billing
2. Add retry logic with exponential backoff
3. Reduce concurrent requests
4. Use tier-appropriate models

### Issue: Memory Errors

**Error:**
```
MemoryError: Unable to allocate array
```

**Solution:**
1. Reduce `MAX_RESULTS_PER_SEARCH`
2. Limit text chunk sizes
3. Process results in batches
4. Increase system RAM

## Performance Optimization

### 1. Caching Search Results

Implement caching to avoid duplicate searches:

```python
import functools
from cachetools import TTLCache

cache = TTLCache(maxsize=100, ttl=3600)

@functools.lru_cache(maxsize=100)
def cached_search(query):
    return search_with_serpapi(query)
```

### 2. Parallel Processing

Use threading for concurrent searches:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(search, q) for q in queries]
    results = [f.result() for f in futures]
```

### 3. Batch API Calls

Reduce API calls by batching:

```python
def batch_analyze(texts, batch_size=5):
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        combined = "\n---\n".join(batch)
        yield model.invoke(combined)
```

## Production Deployment

### Option 1: Docker Container

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py", "--interactive"]
```

Build and run:
```bash
docker build -t research-agent .
docker run -it --env-file .env research-agent
```

### Option 2: Cloud Function

Deploy as AWS Lambda, Google Cloud Function, or Azure Function:

1. Package dependencies
2. Set environment variables in cloud console
3. Configure API Gateway
4. Deploy function

### Option 3: REST API Service

Use FastAPI:

```python
from fastapi import FastAPI
from agent import DeepResearchAgent

app = FastAPI()
agent = DeepResearchAgent()

@app.post("/investigate")
async def investigate(target: str):
    report = agent.investigate(target)
    return report
```

Run:
```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

## Monitoring and Logging

### Log Configuration

Logs are saved to `outputs/logs/` with timestamps.

**Log Levels:**
- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages
- `WARNING`: Warning messages
- `ERROR`: Error messages

### Monitoring Metrics

Track these metrics for production:
- Investigation completion time
- API call counts
- Error rates
- Cache hit rates
- Cost per investigation

## Security Best Practices

1. **Never commit `.env` file**
   - Add to `.gitignore`
   - Use secret management tools

2. **Rotate API keys regularly**
   - Set expiration dates
   - Monitor usage

3. **Limit API access**
   - Use IP whitelisting
   - Implement rate limiting

4. **Sanitize inputs**
   - Validate target names
   - Prevent injection attacks

5. **Encrypt sensitive data**
   - Encrypt reports at rest
   - Use HTTPS for API calls

## Support and Resources

- **Documentation**: See `docs/` folder
- **Issues**: GitHub Issues (if applicable)

## Next Steps

After setup:
1. Run evaluation: `python main.py --evaluate`
2. Review sample reports in `outputs/reports/`
3. Customize for your use case
4. Review architecture in `docs/ARCHITECTURE.md`
5. Prepare for live demonstration

---

**Setup Complete!** You're ready to run deep research investigations.