"""
Intelligent search strategy with consecutive search progression
Builds upon previous findings to uncover deeper information
Uses SerperDev API for web search with AI-powered query generation
"""
from typing import List, Dict, Any, Set
import requests
from bs4 import BeautifulSoup
from src.config import Config
import logging
import time
import json

logger = logging.getLogger(__name__)

class SearchStrategy:
    """Manages intelligent, progressive search strategies with AI-powered query generation"""
    
    def __init__(self, model_orchestrator=None):
        self.search_history: List[Dict[str, Any]] = []
        self.discovered_entities: Set[str] = set()
        self.search_depth = 0
        self.max_depth = Config.MAX_SEARCH_ITERATIONS
        self.serper_api_key = Config.SERPER_API_KEY
        self.model_orchestrator = model_orchestrator
    
    def generate_initial_queries(self, target_name: str) -> List[str]:
        """Generate initial broad search queries"""
        queries = [
            f'"{target_name}"',
            f'{target_name} biography',
            f'{target_name} professional history',
            f'{target_name} linkedin profile',
            f'{target_name} company affiliation',
            f'{target_name} news articles',
            f'{target_name} wikipedia'
        ]
        return queries
    
    def generate_deep_queries(
        self,
        target_name: str,
        discovered_info: Dict[str, Any]
    ) -> List[str]:
        """Generate deeper queries using AI based on discovered information"""
        
        if not self.model_orchestrator:
            # Fallback to rule-based if no AI available
            return self._generate_deep_queries_fallback(target_name, discovered_info)
        
        try:
            # Prepare discovered information summary for AI
            info_summary = self._prepare_discovered_info(discovered_info)
            
            # Use AI to generate intelligent, context-aware queries
            ai_queries = self._ai_generate_deep_queries(target_name, info_summary)
            
            # Parse and validate AI-generated queries
            queries = self._parse_ai_queries(ai_queries)
            
            logger.info(f"AI generated {len(queries)} deep search queries")
            return queries
            
        except Exception as e:
            logger.error(f"AI query generation failed, using fallback: {e}")
            return self._generate_deep_queries_fallback(target_name, discovered_info)
    
    def _prepare_discovered_info(self, discovered_info: Dict[str, Any]) -> str:
        """Prepare discovered information for AI processing"""
        summary = f"DISCOVERED INFORMATION:\n\n"
        
        for category, items in discovered_info.items():
            if not items:
                continue
            
            summary += f"{category.upper()}:\n"
            if isinstance(items, dict):
                for key, value in items.items():
                    summary += f"  - {key}: {value}\n"
            elif isinstance(items, list):
                for item in items:
                    summary += f"  - {str(item)}\n"
            summary += "\n"
        
        return summary
    
    def _ai_generate_deep_queries(self, target_name: str, info_summary: str) -> str:
        """Use AI to generate intelligent deep search queries"""
        
        prompt = f"""Based on the discovered information about {target_name}, generate strategic search queries to uncover deeper insights.

{info_summary}

Generate 15-20 highly specific, strategic search queries that will:

1. INVESTIGATE CONNECTIONS:
   - Explore relationships with discovered companies, people, organizations
   - Search for partnerships, collaborations, investments
   - Investigate board memberships and advisory roles

2. UNCOVER RISKS:
   - Search for legal issues (lawsuits, investigations, charges)
   - Look for controversies, scandals, ethical concerns
   - Find regulatory actions, SEC filings, compliance issues
   - Investigate fraud, bankruptcy, or financial misconduct

3. FINANCIAL DEEP DIVE:
   - Search for financial disclosures, ownership stakes
   - Investigate investments, funding rounds, valuations
   - Look for compensation, stock options, financial troubles

4. VERIFY AND CROSS-REFERENCE:
   - Search for primary sources (government records, court documents)
   - Look for contradicting information
   - Find academic or professional credentials
   - Verify timeline consistency

5. DISCOVER HIDDEN INFORMATION:
   - Search for archived content, old news articles
   - Look for lesser-known associations or ventures
   - Investigate family connections, personal history
   - Find speaking engagements, publications, patents

IMPORTANT:
- Make queries specific and targeted (not generic)
- Use discovered names, companies, and terms
- Include variations and related searches
- Focus on uncovering NEW information not already found
- Prioritize high-value, investigative queries

Return ONLY the search queries as List, e.g., ["query1", "query2",..] without numbering or explanations.
Each query should be a valid search string."""

        try:
            response = self.model_orchestrator.invoke_model(
                "gpt",
                prompt,
                "You are an expert investigative researcher. Generate targeted search queries that will uncover deep, hidden, and relevant information."
            )
            return response
        except Exception as e:
            logger.error(f"Claude query generation failed: {e}")
            raise
    
    def _parse_ai_queries(self, ai_response: str) -> List[str]:
        """Parse AI-generated queries and validate them"""
        try:
            queries = json.loads(ai_response)
            return queries
        except json.JSONDecodeError:
            logger.error("Invalid JSON synthesis")
            queries = []

            lines = ai_response.split('\n')
            for line in lines:
                line = line.strip()

                # Skip empty lines, explanations, or numbered markers
                if not line or line.startswith('#') or line.startswith('//'):
                    continue

                # Remove numbering (1., 2., etc.)
                if line[0].isdigit() and '.' in line[:5]:
                    parts = line.split('.', 1)
                    if len(parts) > 1:
                        line = parts[1].strip()

                # Remove leading dashes or bullets
                line = line.lstrip('- •*').strip()

                # Remove quotes if present
                line = line.strip('"\'')

                # Validate query (should be reasonable length and have some content)
                if 5 <= len(line) <= 200 and ' ' in line:
                    queries.append(line)

            # Ensure we have at least some queries
            if len(queries) < 5:
                logger.warning(f"AI generated only {len(queries)} queries, might need to use fallback")

            return queries
    
    def _generate_deep_queries_fallback(
        self,
        target_name: str,
        discovered_info: Dict[str, Any]
    ) -> List[str]:
        """Fallback rule-based query generation if AI fails"""
        queries = []
        
        # Company-based queries
        if "companies" in discovered_info and discovered_info["companies"]:
            for company in discovered_info["companies"][:3]:
                queries.extend([
                    f'{target_name} {company}',
                    f'{target_name} {company} role',
                    f'{company} executives {target_name}'
                ])
        
        # Location-based queries
        if "locations" in discovered_info and discovered_info["locations"]:
            for location in discovered_info["locations"][:2]:
                queries.append(f'{target_name} {location}')
        
        # Association-based queries
        if "associates" in discovered_info and discovered_info["associates"]:
            for associate in discovered_info["associates"][:3]:
                queries.append(f'{target_name} {associate}')
        
        # Risk-based queries
        queries.extend([
            f'{target_name} lawsuit',
            f'{target_name} investigation',
            f'{target_name} scandal',
            f'{target_name} controversy',
            f'{target_name} fraud',
            f'{target_name} regulatory action'
        ])
        
        # Financial queries
        queries.extend([
            f'{target_name} financial disclosure',
            f'{target_name} ownership stake',
            f'{target_name} investments',
            f'{target_name} SEC filings'
        ])
        
        return queries
    
    def search_with_serper(self, query: str) -> List[Dict[str, Any]]:
        """Execute search using SerperDev API"""
        try:
            url = "https://google.serper.dev/search"
            
            payload = json.dumps({
                "q": query,
                "num": Config.MAX_RESULTS_PER_SEARCH
            })
            
            headers = {
                'X-API-KEY': self.serper_api_key,
                'Content-Type': 'application/json'
            }
            
            response = requests.request("POST", url, headers=headers, data=payload, timeout=Config.SEARCH_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract organic results
            organic_results = data.get("organic", [])
            
            # Format results to match expected structure
            formatted_results = []
            for result in organic_results:
                formatted_results.append({
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "snippet": result.get("snippet", ""),
                    "position": result.get("position", 0)
                })
            
            # Log search
            self.search_history.append({
                "query": query,
                "timestamp": time.time(),
                "results_count": len(formatted_results)
            })
            
            logger.info(f"SerperDev search for '{query}': {len(formatted_results)} results")
            
            return formatted_results
        
        except requests.exceptions.Timeout:
            logger.error(f"SerperDev search timeout for '{query}'")
            return []
        except requests.exceptions.RequestException as e:
            logger.error(f"SerperDev search failed for '{query}': {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in SerperDev search for '{query}': {e}")
            return []
    
    def get_search_summary(self) -> Dict[str, Any]:
        """Get summary of search operations"""
        return {
            "total_searches": len(self.search_history),
            "search_depth": self.search_depth,
            "unique_entities": len(self.discovered_entities),
            "queries_executed": [s["query"] for s in self.search_history]
        }
