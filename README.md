# Deep Research AI Agent

An autonomous multi-model AI agent for comprehensive entity investigation, risk assessment, and due diligence operations.

## 🎯 Overview

This agent conducts deep research on individuals or entities to uncover:
- Hidden connections and relationships
- Potential risks and red flags
- Professional and financial history
- Source-validated facts with confidence scoring
- Network mapping of associations

## ✨ Key Features

### Multi-Model Architecture
- **Claude Sonnet 4**: Deep analysis and reasoning
- **Azure OpenAI GPT-4.1**: Structured fact extraction
- **Vertex AI Gemini 2.0**: Risk pattern recognition

### Intelligent Search Strategy
- Consecutive search progression building on previous findings
- Dynamic query refinement based on discovered information
- Automated deep-dive into related entities and connections

### Comprehensive Analysis
- **Deep Fact Extraction**: Biographical, professional, financial details
- **Risk Pattern Recognition**: Red flags, inconsistencies, concerning associations
- **Connection Mapping**: Entity relationship graphs and network analysis
- **Source Validation**: Confidence scoring and cross-referencing

### LangGraph Orchestration
- State-based workflow management
- Modular node architecture
- Scalable and maintainable design

## 📋 Requirements

- Python 3.9+
- API Keys/Access for:
  - Anthropic (Claude)
  - Azure OpenAI (GPT-4.1)
  - Google Cloud Vertex AI (Gemini)
  - Serper (Web Search)

## 🚀 Installation

### 1. Clone the repository
```bash
git clone <repository-url>
cd deep-research-agent
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API keys

#### Option A: Azure OpenAI + Vertex AI (Recommended)
```bash
cp .env
# Edit .env and add your credentials
```

Required credentials:
```bash
ANTHROPIC_API_KEY=sk-ant-...
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4.1
GOOGLE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
SERPER_API_KEY=...
```

### 4. Create directory structure
```bash
python main.py --help  # This will auto-create directories
```

## 💻 Usage

### Basic Investigation
```bash
python main.py --persona "Elon Musk"
```

### Run Evaluation on Test Personas
```bash
python main.py --evaluate
```

### Interactive Mode
```bash
python main.py --interactive
```

### With Custom Log Level
```bash
python main.py --persona "John Doe" --log-level DEBUG
```

## 📊 Output

The agent generates comprehensive reports in both JSON and Markdown formats:

### Report Structure
```
outputs/
├── reports/
│   ├── Elon_Musk_20241002_143022.json
│   └── Elon_Musk_20241002_143022.md
└── logs/
    └── agent_20241002_143022.log
```

### Report Contents
- **Executive Summary**: AI-generated overview of findings
- **Risk Assessment**: Risk level, red flags, and risk factors
- **Connection Analysis**: Network map of entities and relationships
- **Source Validation**: Credibility scores and confidence ratings
- **Recommendations**: Actionable next steps

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│           Deep Research Agent               │
│         (LangGraph Orchestration)           │
└─────────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐        ┌──────────────┐
│ Multi-Model  │        │   Search     │
│ Orchestrator │◄──────►│  Strategy    │
└──────────────┘        └──────────────┘
        │                       │
        │         ┌─────────────┴──────────────┐
        │         │                            │
        ▼         ▼                            ▼
┌──────────────────────┐              ┌──────────────┐
│   Fact Extractor     │              │   Risk       │
│   Connection Mapper  │              │   Analyzer   │
│   Source Validator   │              └──────────────┘
└──────────────────────┘
```

### Workflow Nodes

1. **Initial Search**: Broad search queries on target
2. **Extract Facts**: AI powered fact extraction
3. **Deep Search**: Query refinement based on findings
4. **Analyze Risks**: Red flag detection and risk scoring
5. **Map Connections**: Entity relationship mapping
6. **Validate Sources**: Confidence scoring and verification
7. **Generate Report**: Comprehensive final report

## 🧪 Testing & Evaluation

### Test Personas

The system includes 3 pre-configured test personas:
1. **Elon Musk** - Complex business history with public controversies
2. **Elizabeth Holmes** - High-risk profile with fraud conviction
3. **Sam Bankman-Fried** - Recent major fraud case

### Evaluation Metrics

- **Completeness Score**: % of expected facts found
- **Accuracy Score**: Precision of extracted information
- **Confidence Score**: Average validation confidence
- **Risk Detection**: Red flags identified vs expected

### Running Evaluation
```bash
python main.py --evaluate
```

Results are saved to `outputs/evaluation_results.json`

## 🔧 Configuration

Edit `src/config.py` to customize:
- Model selection and parameters
- Search iteration limits
- Rate limiting
- Risk keywords and thresholds
- Confidence scoring parameters

## 📁 Project Structure

```
deep-research-agent/
├── src/
│   ├── agent.py              # Main LangGraph agent
│   ├── models.py             # Multi-model orchestration
│   ├── search_strategy.py    # Search progression logic
│   ├── fact_extractor.py     # Fact extraction
│   ├── risk_analyzer.py      # Risk assessment
│   ├── connection_mapper.py  # Connection mapping
│   ├── source_validator.py   # Source validation
│   ├── utils.py              # Utilities
│   └── config.py             # Configuration
├── data/
│   ├── personas.json         # Test personas
│   └── expected_findings.json # Evaluation benchmarks
├── outputs/
│   ├── reports/              # Investigation reports
│   └── logs/                 # Execution logs
├── docs/
│   ├── ARCHITECTURE.md       # System design
│   ├── SETUP.md              # Installation guide
├── requirements.txt
├── .gitignore
├── main.py                   # Entry point
├── run.py                    # CLI interface
└── README.md
```

## 🔒 Security

- API keys stored in environment variables
- `.env` file in `.gitignore`
- Service account key management for Vertex AI
- Azure Managed Identity support for production
- Rate limiting to prevent abuse

## 📈 Performance

| Metric | Target | Typical |
|--------|--------|---------|
| Investigation Time | < 5 min | 3-4 min |
| Facts Extracted | > 20 | 25-40 |
| Confidence Score | > 0.7 | 0.75-0.85 |
| Red Flags Detected | Variable | 2-10 |
| API Calls | < 50 | 30-45 |

## 🚨 Limitations

- Depends on publicly available information
- Search results limited by SerpAPI capabilities
- AI model outputs may require verification
- Rate limits may affect comprehensive searches
- Real-time data freshness depends on search engines
- Cannot access authenticated/paywalled sources

## 🤝 Contributing

This is an assessment project. For the live demonstration:
1. Review the codebase structure
2. Understand the LangGraph workflow
3. Be prepared to explain design decisions
4. Know the trade-offs made
5. Discuss scalability approaches

## 📄 License

This project is for assessment purposes.

## 👤 Author

AI Engineer Technical Assessment - Deep Research AI Agent

---

**Note**: This agent is designed for legitimate due diligence and risk assessment purposes. Always respect privacy laws and ethical guidelines when conducting research on individuals.