"""
Main entry point for Deep Research AI Agent
"""
import argparse
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent import DeepResearchAgent
from src.utils import (
    setup_logging,
    save_report,
    load_persona,
    load_expected_findings,
    evaluate_findings,
    format_report_markdown,
    create_directory_structure
)
import logging


def run_investigation(target_name: str, save_output: bool = True, log_level: str = "INFO") -> dict:
    """Run investigation on target"""
    logger = logging.getLogger(__name__)
    logger.info(f"=" * 60)
    logger.info(f"Starting investigation: {target_name}")
    logger.info(f"=" * 60)

    # Initialize agent
    agent = DeepResearchAgent()

    # Execute investigation
    report = agent.investigate(target_name)

    # Save report if requested
    if save_output:
        report_file = save_report(report, target_name)

        # Also save markdown version
        md_content = format_report_markdown(report)
        md_file = report_file.replace('.json', '.md')
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        logger.info(f"Markdown report saved to: {md_file}")

    # Print summary
    print("\n" + "=" * 60)
    print(f"INVESTIGATION COMPLETE: {target_name}")
    print("=" * 60)
    print(f"\nRisk Level: {report['risk_assessment']['overall_risk_level']}")
    print(f"Risk Score: {report['risk_assessment']['risk_score']}/100")
    print(f"Red Flags: {len(report['risk_assessment']['red_flags'])}")
    print(f"Entities Mapped: {report['connections']['statistics']['total_nodes']}")
    print(f"Validated Facts: {report['validation']['summary']['validated_facts']}")
    print(f"Average Confidence: {report['validation']['summary']['average_confidence']:.2%}")
    print("\n" + "=" * 60)

    return report


def run_evaluation(log_level: str = "INFO"):
    """Run evaluation on test personas"""
    logger = logging.getLogger(__name__)
    logger.info("Starting evaluation mode")

    # Load test personas
    personas_file = Path("data/personas.json")
    if not personas_file.exists():
        logger.error("Personas file not found. Please create data/personas.json")
        return

    with open(personas_file, 'r') as f:
        personas = json.load(f)

    results = {}

    for persona_name, persona_data in personas.items():
        logger.info(f"\nEvaluating persona: {persona_name}")
        print(f"\n{'=' * 60}")
        print(f"EVALUATING: {persona_name}")
        print(f"{'=' * 60}")

        # Run investigation
        report = run_investigation(persona_data['name'], save_output=True, log_level=log_level)

        # Load expected findings
        expected = load_expected_findings(persona_name)

        if expected:
            # Evaluate results
            evaluation = evaluate_findings(report, expected)
            results[persona_name] = evaluation

            print(f"\nEvaluation Results for {persona_name}:")
            print(f"  Completeness Score: {evaluation['completeness_score']:.2%}")
            print(f"  Accuracy Score: {evaluation['accuracy_score']:.2%}")
            print(f"  Found Facts: {len(evaluation['found_facts'])}/{len(expected.get('critical_facts', []))}")
            print(f"  Missed Facts: {len(evaluation['missed_facts'])}")

    # Save evaluation results
    eval_file = "outputs/evaluation_results.json"
    with open(eval_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n{'=' * 60}")
    print(f"Evaluation complete. Results saved to: {eval_file}")
    print(f"{'=' * 60}")


def interactive_mode(log_level: str = "INFO"):
    """Interactive mode for live demonstrations"""
    logger = logging.getLogger(__name__)
    logger.info("Starting interactive mode")

    print("\n" + "=" * 60)
    print("DEEP RESEARCH AI AGENT - Interactive Mode")
    print("=" * 60)
    print("\nEnter target name to investigate (or 'quit' to exit)")

    while True:
        target = input("\nTarget name: ").strip()

        if target.lower() in ['quit', 'exit', 'q']:
            print("Exiting interactive mode...")
            break

        if not target:
            print("Please enter a valid target name")
            continue

        try:
            run_investigation(target, save_output=True, log_level=log_level)
        except Exception as e:
            logger.error(f"Investigation failed: {e}", exc_info=True)
            print(f"\nError during investigation: {e}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Deep Research AI Agent - Comprehensive Entity Investigation"
    )

    parser.add_argument(
        '--persona',
        type=str,
        help='Target person/entity to investigate'
    )

    parser.add_argument(
        '--evaluate',
        action='store_true',
        help='Run evaluation on test personas'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Start interactive mode'
    )

    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )

    args = parser.parse_args()

    # Setup directories and logging FIRST
    create_directory_structure()
    setup_logging(args.log_level)

    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("Deep Research AI Agent Starting...")
    logger.info("=" * 60)

    # Execute based on mode
    try:
        if args.evaluate:
            run_evaluation(args.log_level)
        elif args.interactive:
            interactive_mode(args.log_level)
        elif args.persona:
            run_investigation(args.persona, save_output=True, log_level=args.log_level)
        else:
            parser.print_help()
            print("\nNo action specified. Use --help for usage information.")
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        print("\nOperation cancelled by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\nFatal error: {e}")
        print("Check logs for details")


if __name__ == "__main__":
    main()
