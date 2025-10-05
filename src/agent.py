"""
Deep Research AI Agent - Main orchestration using LangGraph
Coordinates all components for comprehensive entity investigation
"""
from typing import List, Dict, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator
import logging
from datetime import datetime

from src.models import MultiModelOrchestrator
from src.search_strategy import SearchStrategy
from src.fact_extractor import FactExtractor
from src.risk_analyzer import RiskAnalyzer
from src.connection_mapper import ConnectionMapper
from src.source_validator import SourceValidator
from src.config import Config

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State definition for agent workflow"""
    target_name: str
    search_results: Annotated[list, operator.add]
    extracted_facts: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    connection_map: Dict[str, Any]
    validation_report: Dict[str, Any]
    iteration_count: int
    should_continue: bool
    final_report: Dict[str, Any]


class DeepResearchAgent:
    """Main agent class orchestrating the research process"""

    def __init__(self):
        """Initialize agent components"""
        logger.info("Initializing Deep Research Agent...")

        # Validate configuration
        if not Config.validate():
            raise ValueError("Missing required API keys in configuration")

        # Initialize components
        self.model_orchestrator = MultiModelOrchestrator()
        self.search_strategy = SearchStrategy(self.model_orchestrator)
        self.fact_extractor = FactExtractor(self.model_orchestrator)
        self.risk_analyzer = RiskAnalyzer(self.model_orchestrator)
        self.connection_mapper = ConnectionMapper(self.model_orchestrator)
        self.source_validator = SourceValidator(self.model_orchestrator)

        # Build workflow graph
        self.workflow = self._build_workflow()

        logger.info("Agent initialized successfully")

    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow"""

        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("initial_search", self._initial_search_node)
        workflow.add_node("extract_facts", self._extract_facts_node)
        workflow.add_node("deep_search", self._deep_search_node)
        workflow.add_node("analyze_risks", self._analyze_risks_node)
        workflow.add_node("map_connections", self._map_connections_node)
        workflow.add_node("validate_sources", self._validate_sources_node)
        workflow.add_node("generate_report", self._generate_report_node)

        # Define edges
        workflow.set_entry_point("initial_search")
        workflow.add_edge("initial_search", "extract_facts")
        workflow.add_edge("extract_facts", "deep_search")
        workflow.add_edge("deep_search", "analyze_risks")
        workflow.add_edge("analyze_risks", "map_connections")
        workflow.add_edge("map_connections", "validate_sources")
        workflow.add_edge("validate_sources", "generate_report")
        workflow.add_edge("generate_report", END)

        return workflow.compile()

    def _initial_search_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Execute initial broad search"""
        logger.info(f"Starting initial search for: {state['target_name']}")

        # Generate and execute initial queries
        queries = self.search_strategy.generate_initial_queries(state['target_name'])
        results = []

        for query in queries:
            search_results = self.search_strategy.search_with_serper(query)
            results.extend(search_results)

        logger.info(f"Initial search found {len(results)} results")

        return {
            "search_results": results,
            "iteration_count": 1
        }

    def _extract_facts_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Extract facts from search results"""
        logger.info("Extracting facts from search results...")

        # Extract facts using AI
        facts = self.fact_extractor.extract_from_search_results(
            state['search_results'],
            state['target_name']
        )

        logger.info(f"Extracted facts: {self.fact_extractor.get_fact_summary()}")

        return {"extracted_facts": facts}

    def _deep_search_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Execute deep search based on discovered facts"""
        logger.info("Executing deep search based on discovered information...")

        # Generate deep queries based on extracted facts
        deep_queries = self.search_strategy.generate_deep_queries(
            state['target_name'],
            state['extracted_facts']
        )

        # Execute deep searches
        deep_results = []
        for query in deep_queries:
            results = self.search_strategy.search_with_serper(query)
            deep_results.extend(results)

        logger.info(f"Deep search found {len(deep_results)} additional results")

        return {
            "search_results": deep_results,
            "iteration_count": state.get('iteration_count', 1) + 1
        }

    def _analyze_risks_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Analyze risks and red flags"""
        logger.info("Analyzing risks and red flags...")

        risk_assessment = self.risk_analyzer.analyze_risks(
            state['extracted_facts'],
            state['search_results']
        )

        logger.info(f"Risk Level: {risk_assessment['overall_risk_level']}")
        logger.info(f"Red Flags: {len(risk_assessment['red_flags'])}")

        return {"risk_assessment": risk_assessment}

    def _map_connections_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Map entity connections"""
        logger.info("Mapping connections and relationships...")

        connection_map = self.connection_mapper.map_connections(
            state['target_name'],
            state['extracted_facts']
        )

        logger.info(f"Mapped {connection_map['statistics']['total_nodes']} entities")
        logger.info(f"Identified {connection_map['statistics']['total_edges']} connections")

        return {"connection_map": connection_map}

    def _validate_sources_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Validate sources and assign confidence scores"""
        logger.info("Validating sources and scoring confidence...")

        validation_report = self.source_validator.validate_and_score(
            state['extracted_facts'],
            state['search_results']
        )

        logger.info(f"Validated {validation_report['summary']['validated_facts']} facts")
        logger.info(f"Average confidence: {validation_report['summary']['average_confidence']:.2f}")

        return {"validation_report": validation_report}

    def _generate_report_node(self, state: AgentState) -> Dict[str, Any]:
        """Node: Generate final comprehensive report"""
        logger.info("Generating final report...")

        # Compile all information
        final_report = {
            "metadata": {
                "target_name": state['target_name'],
                "generated_at": datetime.now().isoformat(),
                "total_sources": len(state['search_results']),
                "search_iterations": state.get('iteration_count', 0)
            },
            "executive_summary": self._generate_executive_summary(state),
            "facts": state['extracted_facts'],
            "risk_assessment": state['risk_assessment'],
            "connections": state['connection_map'],
            "validation": state['validation_report'],
            "search_summary": self.search_strategy.get_search_summary(),
            "recommendations": self._generate_recommendations(state)
        }

        logger.info("Report generation complete")

        return {"final_report": final_report}

    def _generate_executive_summary(self, state: AgentState) -> str:
        """Generate executive summary using AI"""

        summary_prompt = f"""Generate a concise executive summary for this investigation of {state['target_name']}.
        
        Key Facts: {len(state['extracted_facts'].get('professional', []))} professional items, 
        {len(state['extracted_facts'].get('associations', []))} associations
        
        Risk Level: {state['risk_assessment']['overall_risk_level']}
        Red Flags: {len(state['risk_assessment']['red_flags'])}
        
        Connections: {state['connection_map']['statistics']['total_nodes']} entities mapped
        
        Average Confidence: {state['validation_report']['summary']['average_confidence']:.2f}
        
        Provide a 3-4 sentence executive summary highlighting the most important findings."""

        return self.model_orchestrator.invoke_model("gemini", summary_prompt)

    def _generate_recommendations(self, state: AgentState) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        # Risk-based recommendations
        recommendations.extend(state['risk_assessment'].get('recommendations', []))

        # Validation-based recommendations
        recommendations.extend(state['validation_report'].get('recommendations', []))

        # Connection-based insights
        if state['connection_map']['statistics'].get('hubs'):
            recommendations.append(
                "Investigate highly connected entities for additional context"
            )

        return list(set(recommendations))  # Remove duplicates

    def investigate(self, target_name: str) -> Dict[str, Any]:
        """Execute full investigation on target"""
        logger.info(f"Starting investigation of: {target_name}")
        start_time = datetime.now()

        # Initialize state
        initial_state = {
            "target_name": target_name,
            "search_results": [],
            "extracted_facts": {},
            "risk_assessment": {},
            "connection_map": {},
            "validation_report": {},
            "iteration_count": 0,
            "should_continue": True,
            "final_report": {}
        }

        # Execute workflow
        final_state = self.workflow.invoke(initial_state)

        logger.info("Investigation complete")
        logger.info(f"Total Investigation Time: {datetime.now() - start_time}")
        final_state['final_report'].update({"total_investigation_time": str(datetime.now() - start_time)})

        return final_state['final_report']
