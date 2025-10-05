"""
Utility functions for Deep Research AI Agent
"""
import json
import os
from datetime import datetime
from typing import Dict, Any
import logging
from pathlib import Path
import sys


def setup_logging(log_level: str = "INFO") -> None:
    """Setup logging configuration"""
    log_dir = "outputs/logs"
    os.makedirs(log_dir, exist_ok=True)

    log_file = f"{log_dir}/agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    # Convert string log level to logging constant
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Remove any existing handlers
    root_logger.handlers = []

    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)

    # Console handler with color support
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # Log initial message
    logging.info(f"Logging initialized - Level: {log_level}")
    logging.info(f"Log file: {log_file}")

    # Suppress verbose logs from external libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('httpcore').setLevel(logging.WARNING)


def save_report(report: Dict[str, Any], target_name: str) -> str:
    """Save investigation report to file"""
    report_dir = "outputs/reports"
    os.makedirs(report_dir, exist_ok=True)

    # Sanitize filename
    safe_name = "".join(c for c in target_name if c.isalnum() or c in (' ', '-', '_')).strip()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{report_dir}/{safe_name}_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    logging.info(f"Report saved to: {filename}")
    return filename


def load_persona(persona_name: str) -> Dict[str, Any]:
    """Load test persona from data file"""
    persona_file = "data/personas.json"

    if not os.path.exists(persona_file):
        logging.warning(f"Persona file not found: {persona_file}")
        return {}

    with open(persona_file, 'r', encoding='utf-8') as f:
        personas = json.load(f)

    return personas.get(persona_name, {})


def load_expected_findings(persona_name: str) -> Dict[str, Any]:
    """Load expected findings for evaluation"""
    findings_file = "data/expected_findings.json"

    if not os.path.exists(findings_file):
        logging.warning(f"Expected findings file not found: {findings_file}")
        return {}

    with open(findings_file, 'r', encoding='utf-8') as f:
        findings = json.load(f)

    return findings.get(persona_name, {})


def evaluate_findings(
        actual: Dict[str, Any],
        expected: Dict[str, Any]
) -> Dict[str, Any]:
    """Evaluate agent findings against expected results"""

    results = {
        "accuracy_score": 0.0,
        "completeness_score": 0.0,
        "found_facts": [],
        "missed_facts": [],
        "extra_facts": []
    }

    # Check for expected facts
    expected_facts = expected.get("critical_facts", [])
    found_count = 0

    actual_facts_str = json.dumps(actual).lower()

    for fact in expected_facts:
        fact_lower = fact.lower()
        if fact_lower in actual_facts_str:
            results["found_facts"].append(fact)
            found_count += 1
        else:
            results["missed_facts"].append(fact)

    # Calculate scores
    if expected_facts:
        results["completeness_score"] = found_count / len(expected_facts)

    # Accuracy check (simplified)
    total_extracted = len(actual.get("facts", {}).get("professional", []))
    if total_extracted > 0:
        results["accuracy_score"] = min(found_count / total_extracted, 1.0)

    return results


def format_report_markdown(report: Dict[str, Any]) -> str:
    """Format report as markdown for easy reading"""

    md = f"""# Deep Research Report: {report['metadata']['target_name']}

**Generated:** {report['metadata']['generated_at']}  
**Sources Analyzed:** {report['metadata']['total_sources']}  
**Search Iterations:** {report['metadata']['search_iterations']}

## Executive Summary

{report.get('executive_summary', 'N/A')}

## Risk Assessment

**Overall Risk Level:** {report['risk_assessment']['overall_risk_level']}  
**Risk Score:** {report['risk_assessment']['risk_score']}/100

### Red Flags ({len(report['risk_assessment']['red_flags'])})

"""

    for i, flag in enumerate(report['risk_assessment']['red_flags'][:5], 1):
        md += f"{i}. **{flag.get('keyword', flag.get('type', 'Unknown'))}** (Severity: {flag.get('severity', 'N/A')})\n"
        md += f"   - Context: {flag.get('context', 'N/A')[:100]}...\n\n"

    md += f"""
### Risk Factors ({len(report['risk_assessment']['risk_factors'])})

"""

    for i, factor in enumerate(report['risk_assessment']['risk_factors'][:5], 1):
        md += f"{i}. {factor.get('description', 'N/A')} (Severity: {factor.get('severity', 'N/A')})\n"

    md += f"""

## Connection Analysis

**Total Entities:** {report['connections']['statistics']['total_nodes']}  
**Total Connections:** {report['connections']['statistics']['total_edges']}  
**Key Hubs:** {', '.join(report['connections']['statistics'].get('hubs', [])[:3])}

### Connection Insights

"""

    for insight in report['connections'].get('insights', [])[:5]:
        md += f"- {insight}\n"

    md += f"""

## Source Validation

**Total Sources:** {report['validation']['summary']['total_sources']}  
**High-Credibility Sources:** {report['validation']['summary']['high_credibility_sources']}  
**Validated Facts:** {report['validation']['summary']['validated_facts']}  
**Average Confidence:** {report['validation']['summary']['average_confidence']:.2%}

## Recommendations

"""

    for i, rec in enumerate(report.get('recommendations', []), 1):
        md += f"{i}. {rec}\n"

    return md


def create_directory_structure():
    """Create necessary directory structure"""
    directories = [
        "outputs",
        "outputs/reports",
        "outputs/logs",
        "data",
        "tests"
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

    logging.info("Directory structure created")
