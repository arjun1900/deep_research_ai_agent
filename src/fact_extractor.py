"""
AI-powered fact extraction from search results and web content
Uses AI models exclusively for comprehensive fact identification
"""
from typing import Dict, List, Any
import logging
import json

logger = logging.getLogger(__name__)


class FactExtractor:
    """Extracts and structures facts using AI models"""

    def __init__(self, model_orchestrator):
        self.model_orchestrator = model_orchestrator
        self.extracted_facts = {
            "personal": {},
            "professional": [],
            "financial": [],
            "associations": [],
            "timeline": [],
            "education": [],
            "awards": [],
            "publications": [],
            "social_media": []
        }

    def extract_from_search_results(
            self,
            results: List[Dict[str, Any]],
            target_name: str
    ) -> Dict[str, Any]:
        """Extract facts from search results using AI"""

        # Combine all snippets and titles
        combined_text = ""
        for idx, result in enumerate(results):
            snippet = result.get("snippet", "")
            title = result.get("title", "")
            url = result.get("link", "")

            combined_text += f"\n[Source {idx + 1}] {title}\n{snippet}\nURL: {url}\n"

        if not combined_text.strip():
            return self.extracted_facts

        # Use AI to extract facts
        extraction_prompt = f"""You are an expert fact extraction system. Extract ALL relevant facts about {target_name} from the provided search results.

Search Results:
{combined_text}

Extract facts in the following categories and return as structured data:

1. PERSONAL INFORMATION:
   - Age, birthdate, birthplace
   - Nationality, citizenship
   - Family information (spouse, children, parents, siblings)
   - Current residence
   - Physical characteristics (if mentioned)

2. EDUCATION:
   - Schools, universities attended
   - Degrees obtained
   - Years of attendance
   - Academic achievements

3. PROFESSIONAL HISTORY:
   - Current position(s) and company/organization
   - Previous positions with dates
   - Companies founded or co-founded
   - Board memberships
   - Professional affiliations

4. FINANCIAL INFORMATION:
   - Net worth estimates
   - Company valuations
   - Investment activities
   - Stock ownership
   - Compensation details
   - Fundraising activities

5. ASSOCIATIONS & CONNECTIONS:
   - Business partners
   - Professional relationships
   - Mentors or mentees
   - Collaborative projects
   - Industry connections

6. TIMELINE EVENTS:
   - Key dates and events in chronological order
   - Career milestones
   - Major announcements
   - Significant achievements

7. AWARDS & RECOGNITION:
   - Awards received
   - Honors and titles
   - Rankings and lists
   - Industry recognition

8. PUBLICATIONS & MEDIA:
   - Books written/co-authored
   - Articles or papers
   - Patents
   - Media appearances

9. SOCIAL MEDIA & ONLINE PRESENCE:
   - Platform handles
   - Follower counts
   - Notable posts or statements

For each fact, include:
- The actual information
- Which source number(s) support it
- Confidence level (HIGH/MEDIUM/LOW) based on source credibility

Return in a clear, structured format with categories clearly labeled."""

        try:

            ai_response = self.model_orchestrator.invoke_model(
                "gpt",
                extraction_prompt,
                """You are a precise fact extraction system. Extract structured information from the provided text.
            Return facts in a clear, organized format with categories."""
            )

            # Parse AI response and structure it
            parsed_facts = self._parse_ai_extraction(ai_response)

        except Exception as e:
            logger.error(f"Error during AI extraction: {e}")
            parsed_facts = {
                "personal": {},
                "professional": [],
                "financial": [],
                "associations": [],
                "timeline": [],
                "education": [],
                "awards": [],
                "publications": [],
                "social_media": []
            }
        self._merge_facts(parsed_facts)

        logger.info(f"AI-extracted facts: {self.get_fact_summary()}")

        return self.extracted_facts

    def _parse_ai_extraction(
            self,
            ai_response: str
    ) -> Dict[str, Any]:
        """Parse AI extraction response into structured format"""

        structuring_prompt = f"""Convert this extracted information into a strict JSON dictionary with the following schema:
{{
    "personal": {{}},
    "professional": [],
    "financial": [],
    "associations": [],
    "timeline": [],
    "education": [],
    "awards": [],
    "publications": [],
    "social_media": []
}}

Return a structured dictionary with these keys in the schema provided above. Each key should map to:
- personal: dict with keys like age, birthdate, nationality, family
- education: list of dicts with school, degree, year
- professional: list of dicts with position, company, dates, description
- financial: list of dicts with type, amount, details
- associations: list of dicts with name, relationship, context
- timeline: list of dicts with year, event, description
- awards: list of strings
- publications: list of strings
- social_media: list of dicts with platform, handle

Rules:
- Always include ALL keys shown above, even if empty.
- Populate lists/dicts only with extracted information. If nothing is found, leave them empty.
- Ensure valid JSON (double quotes, no trailing commas).
- Do not add extra keys outside this schema.
- Provide the structured data as plain JSON only, without ```json``` or any code fences.

Extracted Information:
{ai_response}

Format as clear, parseable structured text."""

        structured_response = self.model_orchestrator.invoke_model(
            "gpt",
            structuring_prompt,
            "You are a data structuring expert. Convert unstructured extracted facts into clean structured format."
        )

        try:
            facts = json.loads(structured_response)
        except Exception as e:
            # fallback in case AI response isn't valid JSON
            logger.info(f"Error in parsing AI response, returning empty structure: {e}")
            facts = {
                "personal": {},
                "professional": [],
                "financial": [],
                "associations": [],
                "timeline": [],
                "education": [],
                "awards": [],
                "publications": [],
                "social_media": []
            }

        return facts

    def _merge_facts(self, new_facts: Dict[str, Any]):
        """Merge new extracted facts into self.extracted_facts"""
        for key, value in new_facts.items():
            if isinstance(value, dict):
                self.extracted_facts[key].update(value)
            elif isinstance(value, list):
                self.extracted_facts[key].extend(value)

    def get_fact_summary(self) -> Dict[str, int]:
        """Get summary of extracted facts"""
        return {
            "personal_facts": len(self.extracted_facts["personal"]),
            "professional_items": len(self.extracted_facts["professional"]),
            "financial_items": len(self.extracted_facts["financial"]),
            "associations": len(self.extracted_facts["associations"]),
            "timeline_events": len(self.extracted_facts["timeline"])
        }

    def get_all_facts(self) -> Dict[str, Any]:
        """Return all extracted facts"""
        return self.extracted_facts
