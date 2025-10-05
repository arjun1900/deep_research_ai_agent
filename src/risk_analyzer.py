"""
AI-powered risk pattern recognition and analysis
Uses AI models exclusively to identify red flags and assess risks
"""
from typing import Dict, List, Any
import logging
import json

logger = logging.getLogger(__name__)


class RiskAnalyzer:
    """Analyzes information for risk patterns using AI models"""

    def __init__(self, model_orchestrator):
        self.model_orchestrator = model_orchestrator
        self.risk_factors = []
        self.red_flags = []
        self.inconsistencies = []
        self.overall_risk_level = "LOW"
        self.risk_score = 0

    def analyze_risks(
            self,
            facts: Dict[str, Any],
            search_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Comprehensive AI-powered risk analysis"""

        # Prepare context for AI analysis
        facts_summary = self._summarize_facts(facts)
        search_summary = self._summarize_search_results(search_results)

        # Use Gemini for comprehensive risk assessment
        logger.info("Performing comprehensive risk assessment with Gemini...")
        risk_assessment = self._ai_comprehensive_risk_analysis(facts_summary, search_summary)

        # Use GPT for deep pattern analysis
        logger.info("Analyzing patterns with GPT...")
        pattern_analysis = self._ai_pattern_recognition(facts_summary, search_summary)

        # Use GPT for inconsistency detection
        logger.info("Detecting inconsistencies with GPT...")
        inconsistency_analysis = self._ai_inconsistency_detection(facts_summary)

        # Synthesize all AI analyses
        logger.info("Synthesizing risk analyses...")
        self._synthesize_risk_analyses(risk_assessment, pattern_analysis, inconsistency_analysis)

        # Use AI to calculate final risk level
        logger.info("Calculating final risk level...")
        self._ai_calculate_risk_level(facts_summary, search_summary)

        # Calculate numerical risk score
        self.risk_score = self._calculate_risk_score()

        logger.info(f"Risk analysis complete. Level: {self.overall_risk_level}, Score: {self.risk_score}")

        return self.get_risk_report()

    def _summarize_facts(self, facts: Dict[str, Any]) -> str:
        """Summarize facts for AI processing"""
        summary = "EXTRACTED FACTS:\n\n"

        for category, items in facts.items():
            summary += f"\n{category.upper()}:\n"
            if isinstance(items, dict):
                for key, value in items.items():
                    summary += f"  - {key}: {value}\n"
            elif isinstance(items, list):
                for item in items:
                    summary += f"  - {str(item)}\n"

        return summary

    def _summarize_search_results(self, search_results: List[Dict[str, Any]]) -> str:
        """Summarize search results for AI processing"""
        summary = "SEARCH RESULTS SNIPPETS:\n\n"

        for idx, result in enumerate(search_results):
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            url = result.get("link", "")

            summary += f"[Source {idx + 1}]\n"
            summary += f"Title: {title}\n"
            summary += f"Snippet: {snippet}\n"
            summary += f"URL: {url}\n\n"

        return summary

    def _ai_comprehensive_risk_analysis(self, facts_summary: str, search_summary: str) -> str:
        """Use Gemini for comprehensive risk assessment"""

        prompt = f"""Conduct a comprehensive risk assessment based on the following information:

{facts_summary}

{search_summary}

Analyze and identify:

1. RED FLAGS (Critical Issues):
   - Legal problems (lawsuits, criminal charges, investigations)
   - Ethical violations
   - Financial misconduct
   - Fraudulent activities
   - Regulatory violations
   - Reputation damage

2. RISK FACTORS (Concerning Patterns):
   - Unstable employment history
   - Failed ventures
   - Controversial associations
   - Questionable business practices
   - High-risk industry involvement
   - Lack of transparency

3. BEHAVIORAL PATTERNS:
   - Pattern of conflicts
   - History of disputes
   - Problematic decision-making
   - Risk-taking behavior

For each risk identified:
- Describe the risk clearly
- Assess severity (CRITICAL/HIGH/MEDIUM/LOW)
- Provide supporting evidence from the information
- Explain potential implications

Be thorough and objective. Flag anything concerning."""

        try:
            return self.model_orchestrator.invoke_model(
                "gemini",
                prompt,
                """You are a risk assessment specialist. 
                    Analyze the provided information for potential red flags, inconsistencies, 
                    or concerning patterns. Provide a risk level and detailed justification."""
            )
        except Exception as e:
            logger.error(f"Gemini risk assessment failed: {e}")
            return f"Risk assessment unavailable due to error: {str(e)}"

    def _ai_pattern_recognition(self, facts_summary: str, search_summary: str) -> str:
        """Use Gemini for deep pattern recognition"""

        prompt = f"""Analyze the following information for concerning patterns and hidden risks:

{facts_summary}

{search_summary}

Focus on:

1. TIMELINE ANALYSIS:
   - Unusual gaps in employment or activity
   - Rapid changes in position or status
   - Unexplained transitions

2. ASSOCIATION PATTERNS:
   - Connections to problematic entities
   - Relationships with known risk factors
   - Network of concerning individuals

3. FINANCIAL PATTERNS:
   - Unexplained wealth changes
   - High-risk financial activities
   - Bankruptcy or financial distress indicators

4. BEHAVIORAL CONSISTENCY:
   - Contradictions in stated vs actual behavior
   - Pattern of similar issues across time
   - Recurring themes of concern

5. REPUTATION INDICATORS:
   - Media coverage tone and themes
   - Public perception shifts
   - Controversy frequency

Identify subtle patterns that might not be obvious from individual facts."""

        try:
            return self.model_orchestrator.invoke_model(
                "gpt",
                prompt,
                """You are an expert research analyst specializing in deep investigations. 
                    Analyze the provided information carefully and provide comprehensive insights. 
                    Focus on connections, patterns, and implications that may not be immediately obvious."""
            )
        except Exception as e:
            logger.error(f"GPT pattern analysis failed: {e}")
            return f"Pattern analysis unavailable due to error: {str(e)}"

    def _ai_inconsistency_detection(self, facts_summary: str) -> str:
        """Use GPT to detect inconsistencies"""

        prompt = f"""Analyze the following facts for inconsistencies, contradictions, or suspicious discrepancies:

{facts_summary}

Look for:

1. FACTUAL INCONSISTENCIES:
   - Conflicting dates or timelines
   - Contradictory statements
   - Impossible overlaps (e.g., two positions at same time)

2. LOGICAL INCONSISTENCIES:
   - Claims that don't align with known facts
   - Implausible career progressions
   - Inconsistent narratives

3. DATA QUALITY ISSUES:
   - Missing expected information
   - Unusually sparse or vague details
   - Gaps that should be explained

4. VERIFICATION CONCERNS:
   - Unverifiable claims
   - Lack of corroborating information
   - Single-source important facts

Rate each inconsistency:
- Severity (HIGH/MEDIUM/LOW)
- Type of inconsistency
- Specific details
- Potential explanation"""

        try:
            return self.model_orchestrator.invoke_model(
                "gpt",
                prompt,
                """You are an expert research analyst specializing in deep investigations. 
                    Your primary mission is to analyze a supplied facts for inconsistencies, contradictions, 
                    or suspicious discrepancies and to surface connections, patterns, 
                    and implications that may not be immediately obvious.""")
        except Exception as e:
            logger.error(f"GPT inconsistency detection failed: {e}")
            return f"Inconsistency detection unavailable due to error: {str(e)}"

    def _synthesize_risk_analyses(
            self,
            risk_assessment: str,
            pattern_analysis: str,
            inconsistency_analysis: str
    ):
        """Synthesize all AI analyses into structured risk factors"""

        synthesis_prompt = f"""Synthesize these risk analyses into a strict JSON dictionary with the following schema:
        
{{
  "red_flags": [
    {{"type": "", "severity": "", "description": "...", "evidence": ["..."]}}
  ],
  "risk_factors": [
    {{"category": "", "severity": "", "description": "...", "implications": "..."}}
  ]
}}

1. RED FLAGS (Critical issues requiring immediate attention):
Format each as:
- Type: [type of issue]
- Description: [clear description]
- Severity: [CRITICAL/HIGH/MEDIUM/LOW]
- Evidence: [supporting evidence]

2. RISK FACTORS (Concerning patterns or indicators):
Format each as:
- Category: [category]
- Description: [clear description]
- Severity: [HIGH/MEDIUM/LOW]
- Implications: [potential impact]

COMPREHENSIVE RISK ASSESSMENT:
{risk_assessment}

PATTERN RECOGNITION:
{pattern_analysis}

INCONSISTENCY DETECTION:
{inconsistency_analysis}

Rules:
- Always include ALL keys shown above, even if empty.
- Populate lists/dicts only with extracted information. If nothing is found, leave them empty.
- Ensure valid JSON (double quotes, no trailing commas).
- Do not add extra keys outside this schema.
- Provide the structured data as plain JSON only, without ```json``` or any code fences.

Format as clear, parseable structured text."""

        try:
            synthesis = self.model_orchestrator.invoke_model(
                "gpt",
                synthesis_prompt,
                "You are a risk synthesis expert. Combine multiple analyses into clear, actionable risk lists."
            )

            # Parse synthesis into structured data
            self._parse_synthesis_json(synthesis)

        except Exception as e:
            logger.error(f"Risk synthesis failed: {e}")

    def _parse_synthesis_json(self, synthesis: str):
        try:
            data = json.loads(synthesis)
            self.red_flags = [x for x in data.get("red_flags", [])]
            self.risk_factors = [x for x in data.get("risk_factors", [])]
            # print(f"Parsed {len(self.red_flags)} red flags, {len(self.risk_factors)} risk factors")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON synthesis")

    def _ai_calculate_risk_level(self, facts_summary: str, search_summary: str):
        """Use AI to calculate overall risk level"""

        prompt = f"""Based on all available information, determine the overall risk level:

SUMMARY OF INFORMATION:
{facts_summary}

SEARCH RESULTS:
{search_summary}

IDENTIFIED CONCERNS:
- Red Flags Found: {len(self.red_flags)}
- Risk Factors Found: {len(self.risk_factors)}

Red Flag Details:
{str(self.red_flags)}

Risk Factor Details:
{str(self.risk_factors)}

Determine the overall risk level based on severity and number of concerns:

- CRITICAL: Severe risks present, major red flags, immediate concerns, significant legal/ethical issues
- HIGH: Multiple significant risks, several concerning factors, notable problems identified
- MEDIUM: Some risks present, warrants caution, minor concerns identified
- LOW: Minimal or no significant risks, standard profile

Consider:
- Severity of individual risks
- Number and pattern of concerns
- Context and potential explanations
- Overall risk profile

Return ONLY ONE WORD from: CRITICAL, HIGH, MEDIUM, LOW

Risk Level:"""

        try:
            response = self.model_orchestrator.invoke_model("gemini", prompt)

            # Extract risk level from response
            response_upper = response.upper().strip()

            # Check for risk level keywords
            if 'CRITICAL' in response_upper:
                self.overall_risk_level = 'CRITICAL'
            elif 'HIGH' in response_upper:
                self.overall_risk_level = 'HIGH'
            elif 'MEDIUM' in response_upper:
                self.overall_risk_level = 'MEDIUM'
            elif 'LOW' in response_upper:
                self.overall_risk_level = 'LOW'
            else:
                # Default to MEDIUM if can't determine
                self.overall_risk_level = 'MEDIUM'
                logger.warning(f"Could not determine risk level from AI response, defaulting to MEDIUM")

            logger.info(f"AI-determined risk level: {self.overall_risk_level}")

        except Exception as e:
            logger.error(f"Risk level calculation failed: {e}")

    def get_risk_report(self) -> Dict[str, Any]:
        """Generate comprehensive AI-based risk report"""

        try:
            # Use AI to generate executive summary
            summary = self._ai_generate_risk_summary()

            # Use AI to generate recommendations
            recommendations = self._ai_generate_recommendations()

        except Exception as e:
            logger.error(f"Error generating risk report sections: {e}")
            summary = f"Risk Level: {self.overall_risk_level}. {len(self.red_flags)} red flags and {len(self.risk_factors)} risk factors identified."
            recommendations = ["Conduct detailed manual review", "Verify all flagged items",
                               "Seek expert consultation if needed"]

        return {
            "overall_risk_level": self.overall_risk_level,
            "risk_score": self.risk_score,
            "red_flags": self.red_flags,
            "risk_factors": self.risk_factors,
            "inconsistencies": self.inconsistencies,
            "summary": summary,
            "recommendations": recommendations
        }

    def _calculate_risk_score(self) -> int:
        """Calculate numerical risk score"""
        score = 0

        # Score based on red flags
        score += len(self.red_flags) * 10

        # Score based on risk factors
        score += len(self.risk_factors) * 3

        # Adjust based on overall level
        if self.overall_risk_level == 'CRITICAL':
            score = max(score, 75)
        elif self.overall_risk_level == 'HIGH':
            score = max(score, 50)
        elif self.overall_risk_level == 'MEDIUM':
            score = max(score, 25)

        return min(score, 100)

    def _ai_generate_risk_summary(self) -> str:
        """Use AI to generate human-readable risk summary"""

        prompt = f"""Generate a concise executive risk summary in 3-4 sentences:

Risk Level: {self.overall_risk_level}
Risk Score: {self.risk_score}/100
Red Flags: {len(self.red_flags)}
Risk Factors: {len(self.risk_factors)}

Key Red Flags:
{str(self.red_flags)}

Key Risk Factors:
{str(self.risk_factors)}

Write a brief, professional summary suitable for executive review. Focus on the most important findings."""

        try:
            return self.model_orchestrator.invoke_model("gpt", prompt)
        except Exception as e:
            logger.error(f"Summary generation failed: {e}")
            return f"Risk Level: {self.overall_risk_level} (Score: {self.risk_score}/100). {len(self.red_flags)} critical red flags and {len(self.risk_factors)} risk factors identified. Detailed review recommended."

    def _ai_generate_recommendations(self) -> List[str]:
        """Use AI to generate actionable recommendations"""

        prompt = f"""Based on this risk profile, generate 3-5 specific, actionable recommendations:

Risk Level: {self.overall_risk_level}
Risk Score: {self.risk_score}/100
Red Flags: {len(self.red_flags)}
Risk Factors: {len(self.risk_factors)}

Key Issues:
{str(self.red_flags)}
{str(self.risk_factors)}

Provide specific, actionable recommendations. Return as a numbered list.
Each recommendation should be concrete and implementable."""

        try:
            response = self.model_orchestrator.invoke_model("gpt", prompt)

            # Parse recommendations
            recommendations = []
            lines = response.split('\n')
            for line in lines:
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Remove numbering and clean up
                    rec = line.lstrip('0123456789.-•) ').strip()
                    if rec and len(rec) > 10:  # Filter out very short lines
                        recommendations.append(rec)

            # Ensure we have at least some recommendations
            if not recommendations:
                recommendations = [
                    "Conduct thorough due diligence review",
                    "Verify all identified concerns with primary sources",
                    "Consider engaging specialized risk assessment services"
                ]

            return recommendations[:5]  # Limit to 5

        except Exception as e:
            logger.error(f"Recommendation generation failed: {e}")
            return [
                "Conduct detailed manual review of all findings",
                "Verify identified risks with independent sources",
                "Consult with legal and compliance experts",
                "Implement enhanced monitoring procedures"
            ]
