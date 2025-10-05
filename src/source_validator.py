"""
AI-powered source validation and confidence scoring
Uses AI models exclusively to validate sources and assign confidence scores
"""
from typing import Dict, List, Any
import logging
import json

logger = logging.getLogger(__name__)


class SourceValidator:
    """Validates sources and assigns confidence scores using AI"""

    def __init__(self, model_orchestrator):
        self.model_orchestrator = model_orchestrator
        self.source_scores = {}
        self.validated_facts = []
        self.unverified_facts = []

    def validate_and_score(
            self,
            facts: Dict[str, Any],
            search_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Validate facts and assign confidence scores using AI"""

        # Use AI to assess source credibility
        self._ai_assess_sources(search_results)

        # Use AI to cross-reference facts
        self._ai_cross_reference_facts(facts, search_results)

        # Use AI to validate consistency
        self._ai_validate_consistency(facts)

        return self.get_validation_report()

    def _ai_assess_sources(self, search_results: List[Dict[str, Any]]):
        """Use AI to assess credibility of each source"""

        # Prepare sources for AI assessment
        sources_summary = self._prepare_sources_for_ai(search_results)

        assessment_prompt = f"""Assess the credibility of these sources. For each source, provide:
1. Credibility Score (0.0 to 1.0)
2. Credibility Factors (what makes it credible or not)
3. Source Type (news, official, social media, blog, academic, etc.)
4. Reliability Rating (HIGH/MEDIUM/LOW)

Sources to assess:
{sources_summary}

Consider:
- Domain reputation (government, educational, major news outlets are high credibility)
- Source type (official documents > news articles > blogs > social media)
- Recency and relevance
- Author credentials
- Publication standards
- Potential bias

Format each assessment clearly with source number, domain, score, and reasoning."""

        try:
            logger.info("Invoking GPT for source credibility assessment")
            ai_assessment = self.model_orchestrator.invoke_model(
                "gpt",
                assessment_prompt,
                "You are a source credibility expert. Assess information source reliability objectively."
            )

            # Parse AI assessment
            self._parse_source_assessments(ai_assessment, search_results)
        except Exception as e:
            logger.error(f"Error during AI source assessment: {e}")
            self.source_scores = {}

    def _prepare_sources_for_ai(self, search_results: List[Dict[str, Any]]) -> str:
        """Prepare sources in format for AI assessment"""
        summary = ""

        for idx, result in enumerate(search_results):
            title = result.get("title", "")
            url = result.get("link", "")
            snippet = result.get("snippet", "")

            # Extract domain
            domain = url.split('/')[2] if len(url.split('/')) > 2 else url

            summary += f"\n[Source {idx + 1}]\n"
            summary += f"Domain: {domain}\n"
            summary += f"Title: {title}\n"
            summary += f"URL: {url}\n"
            summary += f"Preview: {snippet}\n"

        return summary

    def _parse_source_assessments(
            self,
            ai_assessment: str,
            search_results: List[Dict[str, Any]]
    ):
        """Parse AI source assessments into structured data"""

        # Use AI to structure the assessments
        structure_prompt = f"""Convert these source assessments into a strict JSON dictionary with the following schema:

Return a list of JSON objects like this:       
[{{
    "source_number": [number],
    "domain": [domain],
    "credibility_score": [0.0-1.0],
    "reliability": [HIGH/MEDIUM/LOW],
    "source_type": [type],
    "reasoning": [brief reasoning]   
}}]

{ai_assessment}

Be precise with the credibility scores.

Rules:
- Always include ALL keys shown above, even if empty.
- Populate lists/dicts only with extracted information. If nothing is found, leave them empty.
- Ensure valid JSON (double quotes, no trailing commas).
- Do not add extra keys outside this schema.
- Provide the structured data as plain JSON only, without ```json``` or any code fences.

Format as clear, parseable structured text."""

        try:
            logger.info("Invoking GPT to structure source assessments")

            structured = self.model_orchestrator.invoke_model("gpt", structure_prompt)

            # Parse structured assessments
            assessments = self._parse_structured_assessments(structured)

            # Map to search results
            for assessment in assessments:
                source_num = assessment.get('source_number', 0)
                if 0 < source_num <= len(search_results):
                    result = search_results[source_num - 1]
                    url = result.get('link', '')

                    self.source_scores[url] = {
                        "domain": assessment.get('domain', ''),
                        "credibility_score": float(assessment.get('credibility_score', 0.5)),
                        "reliability": assessment.get('reliability', 'MEDIUM'),
                        "source_type": assessment.get('source_type', 'unknown'),
                        "reasoning": assessment.get('reasoning', ''),
                        "title": result.get('title', ''),
                        "snippet": result.get('snippet', '')
                    }

            logger.info(f"AI assessed {len(self.source_scores)} sources")
        except Exception as e:
            logger.error(f"Error parsing structured source assessments: {e}")
            self.source_scores = {}

    def _parse_structured_assessments(self, structured_text: str) -> List[Dict[str, Any]]:
        """Parse structured assessment text"""
        try:
            assessments = json.loads(structured_text)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON synthesis")

        return assessments

    def _ai_cross_reference_facts(
            self,
            facts: Dict[str, Any],
            search_results: List[Dict[str, Any]]
    ):
        """Use AI to cross-reference facts across sources"""

        facts_summary = self._prepare_facts_for_validation(facts)
        sources_summary = self._prepare_sources_for_ai(search_results)

        cross_ref_prompt = f"""Cross-reference these facts against the available sources:

FACTS TO VALIDATE:
{facts_summary}

AVAILABLE SOURCES:
{sources_summary}

For each fact, determine:
1. Is it supported by sources? (YES/NO/PARTIAL)
2. How many sources support it?
3. Which source numbers support it?
4. Confidence level (HIGH 0.8-1.0 / MEDIUM 0.5-0.79 / LOW 0.0-0.49)
5. Any contradictions or inconsistencies?

Format each validation clearly with the fact, support status, source numbers, and confidence."""

        try:
            logger.info("Invoking GPT for fact cross-referencing")

            validation_result = self.model_orchestrator.invoke_model(
                "gpt",
                cross_ref_prompt,
                "You are a fact verification expert. Cross-reference facts against multiple sources systematically."
            )
            # Parse validation results
            self._parse_fact_validations(validation_result)
        except Exception as e:
            logger.error(f"Error during AI fact cross-referencing: {e}")
            self.validated_facts = []
            self.unverified_facts = []

    def _prepare_facts_for_validation(self, facts: Dict[str, Any]) -> str:
        """Prepare facts for AI validation"""
        summary = ""
        fact_count = 0

        for category, items in facts.items():
            if isinstance(items, dict):
                for key, value in items.items():
                    fact_count += 1
                    summary += f"[Fact {fact_count}] {category}.{key}: {value}\n"
            elif isinstance(items, list):
                for item in items[:10]:
                    fact_count += 1
                    summary += f"[Fact {fact_count}] {category}: {str(item)[:200]}\n"

        return summary[:6000]

    def _parse_fact_validations(self, validation_result: str):
        """Parse AI fact validation results"""

        # Use AI to structure validations
        structure_prompt = f"""Structure these fact validations:

{validation_result}

Return in this format for each fact:
---
Fact: [the fact being validated]
Supported: [YES/NO/PARTIAL]
Source Count: [number]
Source Numbers: [comma-separated]
Confidence: [0.0-1.0]
Notes: [any important notes]
---"""
        try:
            logger.info("Invoking GPT to structure fact validations")
            structured = self.model_orchestrator.invoke_model("gpt", structure_prompt)

            # Parse structured validations
            validations = self._parse_structured_validations(structured)

            # Categorize facts
            for validation in validations:
                confidence = validation.get('confidence', 0.5)

                fact_entry = {
                    "fact": validation.get('fact', ''),
                    "confidence": confidence,
                    "supported": validation.get('supported', 'UNKNOWN'),
                    "source_count": validation.get('source_count', 0),
                    "sources": validation.get('source_numbers', ''),
                    "notes": validation.get('notes', '')
                }

                if confidence >= 0.6:
                    self.validated_facts.append(fact_entry)
                else:
                    self.unverified_facts.append(fact_entry)

            logger.info(f"AI validated {len(self.validated_facts)} facts, {len(self.unverified_facts)} unverified")
        except Exception as e:
            logger.error(f"Error parsing structured fact validations: {e}")
            self.validated_facts = []
            self.unverified_facts = []

    def _parse_structured_validations(self, structured_text: str) -> List[Dict[str, Any]]:
        """Parse structured validation text"""
        validations = []
        current_validation = {}

        lines = structured_text.split('\n')
        for line in lines:
            line = line.strip()

            if line == '---':
                if current_validation and 'fact' in current_validation:
                    validations.append(current_validation)
                current_validation = {}

            elif ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower().replace(' ', '_')
                value = value.strip()

                if key == 'confidence':
                    try:
                        current_validation[key] = float(value)
                    except:
                        current_validation[key] = 0.5
                elif key == 'source_count':
                    try:
                        current_validation[key] = int(value)
                    except:
                        current_validation[key] = 0
                else:
                    current_validation[key] = value

        # Add last validation
        if current_validation and 'fact' in current_validation:
            validations.append(current_validation)

        return validations

    def _ai_validate_consistency(
            self,
            facts: Dict[str, Any]
    ):
        """Use AI to validate internal consistency"""

        facts_summary = self._prepare_facts_for_validation(facts)

        consistency_prompt = f"""Analyze these facts for internal consistency and logical coherence:

{facts_summary}

Identify:
1. Contradictions between facts
2. Timeline inconsistencies
3. Logical impossibilities
4. Missing context that affects interpretation
5. Facts that seem questionable or require verification

For each issue found, explain:
- What is inconsistent
- Why it's concerning
- Severity (HIGH/MEDIUM/LOW)

Be thorough but fair in your assessment."""

        try:
            logger.info("Invoking GPT for internal consistency validation")
            consistency_result = self.model_orchestrator.invoke_model(
                "gpt",
                consistency_prompt,
                "You are a logical consistency expert. Identify contradictions and inconsistencies systematically."
            )

            self.consistency_analysis = consistency_result
        except Exception as e:
            logger.error(f"Error during AI consistency validation: {e}")
            self.consistency_analysis = "Error during consistency analysis."

    def get_validation_report(self) -> Dict[str, Any]:
        """Generate comprehensive AI-based validation report"""

        # Use AI to generate summary
        summary = self._ai_generate_validation_summary()

        # Use AI to generate recommendations
        recommendations = self._ai_generate_validation_recommendations()

        return {
            "summary": {
                "total_sources": len(self.source_scores),
                "high_credibility_sources": len([
                    s for s in self.source_scores.values()
                    if s.get("credibility_score", 0) > 0.8
                ]),
                "validated_facts": len(self.validated_facts),
                "unverified_facts": len(self.unverified_facts),
                "average_confidence": self._calculate_average_confidence()
            },
            "source_scores": self.source_scores,
            "validated_facts": self.validated_facts,
            "unverified_facts": self.unverified_facts,
            "consistency_analysis": getattr(self, 'consistency_analysis', ''),
            "ai_summary": summary,
            "recommendations": recommendations
        }

    def _calculate_average_confidence(self) -> float:
        """Calculate average confidence score"""
        if not self.validated_facts:
            return 0.0

        total = sum(fact.get("confidence", 0) for fact in self.validated_facts)
        return total / len(self.validated_facts)

    def _ai_generate_validation_summary(self) -> str:
        """Use AI to generate validation summary"""

        prompt = f"""Generate a concise validation summary (3-4 sentences):

Total Sources: {len(self.source_scores)}
High Credibility Sources: {len([s for s in self.source_scores.values() if s.get('credibility_score', 0) > 0.8])}
Validated Facts: {len(self.validated_facts)}
Unverified Facts: {len(self.unverified_facts)}
Average Confidence: {self._calculate_average_confidence():.2f}

Write a brief summary of the validation results."""

        try:
            logger.info("Invoking GPT for validation summary")
            return self.model_orchestrator.invoke_model("gpt", prompt)
        except Exception as e:
            logger.error(f"Error generating AI validation summary: {e}")
            return "Error generating summary."

    def _ai_generate_validation_recommendations(self) -> List[str]:
        """Use AI to generate validation recommendations"""

        prompt = f"""Based on this validation profile, generate 3-5 specific recommendations:

Total Sources: {len(self.source_scores)}
High Credibility: {len([s for s in self.source_scores.values() if s.get('credibility_score', 0) > 0.8])}
Validated: {len(self.validated_facts)}
Unverified: {len(self.unverified_facts)}
Average Confidence: {self._calculate_average_confidence():.2f}

Consistency Issues:
{getattr(self, 'consistency_analysis', 'None identified')}

Return as numbered list of actionable recommendations."""

        try:
            logger.info("Invoking GPT for validation recommendations")
            response = self.model_orchestrator.invoke_model("gpt", prompt)
        except Exception as e:
            logger.error(f"Error generating AI validation recommendations: {e}")
            return ["Error generating recommendations."]

        # Parse recommendations
        recommendations = []
        lines = response.split('\n')
        for line in lines:
            if line.strip() and (line[0].isdigit() or line.strip().startswith('-')):
                rec = line.strip().lstrip('0123456789.-) ')
                if rec:
                    recommendations.append(rec)

        return recommendations
