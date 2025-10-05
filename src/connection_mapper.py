"""
AI-powered connection mapping - traces relationships between entities
Uses AI models exclusively to create network graphs of connections
"""
from typing import Dict, List, Any, Set
import logging

logger = logging.getLogger(__name__)


class ConnectionMapper:
    """Maps and analyzes connections using AI models"""

    def __init__(self, model_orchestrator):
        self.model_orchestrator = model_orchestrator
        self.nodes = {}  # entity_id -> entity_data
        self.edges = []  # list of connections
        self.connection_types = {
            "professional": [],
            "financial": [],
            "personal": [],
            "organizational": [],
            "geographical": []
        }

    def map_connections(
            self,
            target_name: str,
            facts: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Map all connections using AI analysis"""

        # Add target as central node
        self._add_node(target_name, "person", facts.get("personal", {}))

        # Prepare facts summary for AI
        facts_summary = self._prepare_facts_for_ai(facts)

        # Use AI to identify and map connections
        connections = self._ai_identify_connections(target_name, facts_summary)

        # Use AI to classify connection types
        classified = self._ai_classify_connections(connections)

        # Build graph from AI analysis
        self._build_graph_from_ai_analysis(target_name, classified)

        # Use AI to analyze connection patterns
        self._ai_analyze_patterns()

        return self.get_connection_map()

    def _prepare_facts_for_ai(self, facts: Dict[str, Any]) -> str:
        """Prepare facts in format suitable for AI analysis"""
        summary = ""

        for category, items in facts.items():
            summary += f"\n{category.upper()}:\n"
            if isinstance(items, dict):
                for key, value in items.items():
                    summary += f"  {key}: {value}\n"
            elif isinstance(items, list):
                for item in items:
                    summary += f"  - {str(item)}\n"

        return summary

    def _ai_identify_connections(self, target_name: str, facts_summary: str) -> str:
        """Use AI to identify all connections and relationships"""

        prompt = f"""Analyze the following information about {target_name} and identify ALL connections to other entities (people, companies, organizations, locations).

{facts_summary}

For each connection found, provide:
1. Entity Name (person, company, or organization)
2. Entity Type (person/organization/company/location)
3. Relationship Type (professional/financial/personal/organizational/geographical)
4. Relationship Description (what connects them)
5. Context (supporting details)
6. Strength of Connection (STRONG/MEDIUM/WEAK)

Be comprehensive. Include:
- Current and past employers/companies
- Business partners and collaborators
- Board memberships
- Investment relationships
- Family members mentioned
- Educational institutions
- Geographic locations
- Professional associations
- Co-founders or colleagues
- Investors or funding sources

Format each connection clearly on separate lines."""

        try:
            logger.info("Invoking Claude to identify connections")
            return self.model_orchestrator.invoke_model(
                "claude",
                prompt,
                "You are a relationship mapping expert. Identify and document all connections between entities."
            )
        except Exception as e:
            logger.error(f"Error in AI connection identification: {e}")
            return ""

    def _ai_classify_connections(self, connections_text: str) -> List[Dict[str, Any]]:
        """Use AI to classify and structure connections"""

        prompt = f"""Structure these identified connections into a clean format:

{connections_text}

For each connection, return in this format:
---
Source: [target person]
Target: [connected entity name]
Target Type: [person/organization/company/location]
Relationship: [specific relationship]
Connection Type: [professional/financial/personal/organizational/geographical]
Strength: [STRONG/MEDIUM/WEAK]
Description: [brief description]
---

Ensure all connections are clearly separated and formatted."""

        try:
            logger.info("Invoking GPT to structure connections")
            structured = self.model_orchestrator.invoke_model(
                "gpt",
                prompt,
                "You are a data structuring expert. Format connection data clearly and consistently."
            )
            # Parse structured connections
            return self._parse_connection_structure(structured)

        except Exception as e:
            logger.error(f"Error in AI connection classification: {e}")

    def _parse_connection_structure(self, structured_text: str) -> List[Dict[str, Any]]:
        """Parse AI-structured connections into list of dicts"""

        connections = []
        current_connection = {}

        lines = structured_text.split('\n')
        for line in lines:
            line = line.strip()

            if line == '---':
                if current_connection and 'target' in current_connection:
                    connections.append(current_connection)
                current_connection = {}

            elif ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower().replace(' ', '_')
                value = value.strip()
                if value:
                    current_connection[key] = value

        # Add last connection
        if current_connection and 'target' in current_connection:
            connections.append(current_connection)

        logger.info(f"Parsed {len(connections)} connections from AI analysis")
        return connections

    def _build_graph_from_ai_analysis(
            self,
            target_name: str,
            connections: List[Dict[str, Any]]
    ):
        """Build graph structure from AI-identified connections"""

        for conn in connections:
            target = conn.get('target', '')
            target_type = conn.get('target_type', 'unknown')
            relationship = conn.get('relationship', 'connected_to')
            conn_type = conn.get('connection_type', 'professional')
            description = conn.get('description', '')
            strength = conn.get('strength', 'MEDIUM')

            if target:
                # Add target node
                self._add_node(target, target_type, {
                    'relationship': relationship,
                    'strength': strength
                })

                # Add edge
                self._add_edge(
                    target_name,
                    target,
                    relationship,
                    conn_type,
                    {
                        'description': description,
                        'strength': strength,
                        'ai_identified': True
                    }
                )

    def _add_node(self, entity_id: str, entity_type: str, metadata: Dict[str, Any]):
        """Add entity node to graph"""
        if entity_id not in self.nodes:
            self.nodes[entity_id] = {
                "id": entity_id,
                "type": entity_type,
                "metadata": metadata,
                "connection_count": 0
            }

    def _add_edge(
            self,
            source: str,
            target: str,
            relationship: str,
            connection_type: str,
            metadata: Dict[str, Any] = None
    ):
        """Add connection edge between entities"""
        edge = {
            "source": source,
            "target": target,
            "relationship": relationship,
            "type": connection_type,
            "metadata": metadata or {}
        }

        self.edges.append(edge)

        # Categorize by type
        if connection_type in self.connection_types:
            self.connection_types[connection_type].append(edge)

        # Update connection counts
        if source in self.nodes:
            self.nodes[source]["connection_count"] += 1
        if target in self.nodes:
            self.nodes[target]["connection_count"] += 1

    def _ai_analyze_patterns(self):
        """Use AI to analyze connection patterns"""

        # Prepare graph data for AI
        graph_summary = self._prepare_graph_for_ai()

        # Use AI to identify patterns
        pattern_prompt = f"""Analyze this network of connections and identify important patterns:

{graph_summary}

Identify:
1. HUB ENTITIES: Entities with many connections (highly connected nodes)
2. KEY INTERMEDIARIES: Entities that connect different groups
3. CLUSTERS: Groups of closely connected entities
4. CENTRAL FIGURES: Most important entities in the network
5. ISOLATED CONNECTIONS: Entities with few or weak connections
6. CONNECTION PATTERNS: Notable patterns in relationships

Provide insights about the network structure and key relationships."""

        try:
            logger.info("Invoking Claude for pattern analysis")
            insights = self.model_orchestrator.invoke_model(
                "claude",
                pattern_prompt,
                "You are a network analysis expert. Identify patterns and key entities in relationship networks."
            )

            # Parse AI insights
            self.network_insights = insights
            self._extract_pattern_data(insights)
        except Exception as e:
            logger.error(f"Error in AI pattern analysis: {e}")

    def _prepare_graph_for_ai(self) -> str:
        """Prepare graph data for AI analysis"""
        summary = f"NETWORK GRAPH:\n"
        summary += f"Total Nodes: {len(self.nodes)}\n"
        summary += f"Total Connections: {len(self.edges)}\n\n"

        summary += "NODES:\n"
        for node_id, node_data in list(self.nodes.items()):
            summary += f"- {node_id} ({node_data['type']}) - {node_data['connection_count']} connections\n"

        summary += "\nCONNECTIONS:\n"
        for edge in self.edges:
            summary += f"- {edge['source']} --[{edge['relationship']}]--> {edge['target']}\n"

        return summary

    def _extract_pattern_data(self, insights: str):
        """Extract pattern data from AI insights"""

        # Use AI to extract structured pattern data
        extraction_prompt = f"""From these network insights, extract specific lists:

{insights}

Return in this format:
HUBS: [comma-separated list of hub entities]
INTERMEDIARIES: [comma-separated list of intermediary entities]
CLUSTERS: [description of each cluster]
CENTRAL_FIGURES: [comma-separated list of central figures]

Be specific and concise."""

        try:
            logger.info("Invoking GPT to extract pattern data")

            structured = self.model_orchestrator.invoke_model("gpt", extraction_prompt)

            # Parse structured output
            self.hubs = []
            self.intermediaries = []
            self.clusters = []

            lines = structured.split('\n')
            for line in lines:
                if line.startswith('HUBS:'):
                    hubs_str = line.replace('HUBS:', '').strip()
                    self.hubs = [h.strip() for h in hubs_str.split(',') if h.strip()]
                elif line.startswith('INTERMEDIARIES:'):
                    inter_str = line.replace('INTERMEDIARIES:', '').strip()
                    self.intermediaries = [i.strip() for i in inter_str.split(',') if i.strip()]
        except Exception as e:
            logger.error(f"Error in extracting pattern data: {e}")

    def get_connection_map(self) -> Dict[str, Any]:
        """Get complete connection map with AI insights"""

        # Use AI to generate connection insights
        insights = self._ai_generate_insights()

        return {
            "nodes": self.nodes,
            "edges": self.edges,
            "connection_types": {
                k: len(v) for k, v in self.connection_types.items()
            },
            "statistics": {
                "total_nodes": len(self.nodes),
                "total_edges": len(self.edges),
                "hubs": self.hubs if hasattr(self, 'hubs') else [],
                "clusters": self.clusters if hasattr(self, 'clusters') else [],
                "intermediaries": self.intermediaries if hasattr(self, 'intermediaries') else []
            },
            "insights": insights,
            "ai_analysis": getattr(self, 'network_insights', '')
        }

    def _ai_generate_insights(self) -> List[str]:
        """Use AI to generate human-readable insights"""

        if not hasattr(self, 'network_insights'):
            return []

        prompt = f"""From this network analysis, generate 5-7 concise, actionable insights:

{self.network_insights}

Total nodes: {len(self.nodes)}
Total connections: {len(self.edges)}

Format as bullet points, each insight should be specific and meaningful."""

        try:
            logger.info("Invoking GPT to generate insights")

            response = self.model_orchestrator.invoke_model("gpt", prompt)

            # Parse insights
            insights = []
            lines = response.split('\n')
            for line in lines:
                if line.strip() and (line.strip().startswith('-') or line.strip().startswith('•') or line[0].isdigit()):
                    insight = line.strip().lstrip('-•0123456789. ')
                    if insight:
                        insights.append(insight)

            return insights
        except Exception as e:
            logger.error(f"Error in generating insights: {e}")
            return []
