from src.agent import DeepResearchAgent
from src.utils import setup_logging, save_report

# Setup
setup_logging("INFO")

# Initialize
agent = DeepResearchAgent()

# Investigate
report = agent.investigate("Sam Bankman-Fried")

# Save
save_report(report, "Sam Bankman-Fried_report.json")
