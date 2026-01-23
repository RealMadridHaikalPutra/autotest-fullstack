"""
Prompt Builder Module
Constructs complete prompts for AI by combining system prompts with context
"""
from typing import Dict, Optional, Any
import logging
from .system_prompt import (
    TEST_SCENARIO_SYSTEM_PROMPT,
    IMPACT_ANALYSIS_SYSTEM_PROMPT,
    IT_IMPACT_ANALYSIS_SYSTEM_PROMPT,
    CONTEXT_PROMPT_TEMPLATE,
    build_bpmn_context,
    build_schema_context,
    build_event_context,
    build_diff_context,
    build_handler_context
)

logger = logging.getLogger(__name__)


class PromptBuilder:
    """Builds comprehensive prompts for AI generation"""
    
    def __init__(self):
        self.bpmn_data: Optional[Dict] = None
        self.schema_data: Optional[Dict] = None
        self.event_data: Optional[Dict] = None
        self.diff_data: Optional[Dict] = None
        self.handler_data: Optional[Dict] = None
    
    def set_bpmn_data(self, bpmn_dict: Dict) -> None:
        """Set BPMN process data"""
        self.bpmn_data = bpmn_dict
        logger.debug("BPMN data set for prompt building")
    
    def set_schema_data(self, schema_dict: Dict) -> None:
        """Set form schema data"""
        self.schema_data = schema_dict
        logger.debug("Schema data set for prompt building")
    
    def set_event_data(self, event_dict: Dict) -> None:
        """Set event configuration data"""
        self.event_data = event_dict
        logger.debug("Event data set for prompt building")
    
    def set_diff_data(self, diff_dict: Dict) -> None:
        """Set BPMN diff data"""
        self.diff_data = diff_dict
        logger.debug("Diff data set for prompt building")
    
    def set_handler_data(self, handler_dict: Dict) -> None:
        """Set handler.js data"""
        self.handler_data = handler_dict
        logger.debug("Handler data set for prompt building")
    
    def build_test_scenario_prompt(self, user_prompt: str) -> str:
        """
        Build complete prompt for test scenario generation
        
        Args:
            user_prompt: User's specific requirements/instructions
            
        Returns:
            Complete prompt combining system prompt + context + user prompt
        """
        logger.info("Building test scenario generation prompt")
        
        # Build context sections
        bpmn_context = build_bpmn_context(self.bpmn_data) if self.bpmn_data else "No BPMN data provided"
        schema_context = build_schema_context(self.schema_data) if self.schema_data else "No schema data provided"
        event_context = build_event_context(self.event_data) if self.event_data else "No event data provided"
        diff_context = build_diff_context(self.diff_data) if self.diff_data else "No diff analysis available"
        handler_context = build_handler_context(self.handler_data) if self.handler_data else "No handler data provided"
        
        # Build context prompt with handler context
        context_prompt = f"""{CONTEXT_PROMPT_TEMPLATE.format(
            bpmn_context=bpmn_context,
            schema_context=schema_context,
            event_context=event_context,
            diff_context=diff_context,
            user_prompt=user_prompt
        )}

=== HANDLER.JS IMPLEMENTATION ===
{handler_context}
"""
        
        # Combine system prompt + context
        full_prompt = f"{TEST_SCENARIO_SYSTEM_PROMPT}\n\n{context_prompt}"
        
        logger.debug(f"Test scenario prompt length: {len(full_prompt)} characters")
        
        return full_prompt
    
    def build_impact_analysis_prompt(self, user_prompt: str = "") -> str:
        """
        Build complete prompt for impact analysis generation
        
        Args:
            user_prompt: Optional user instructions for impact analysis focus
            
        Returns:
            Complete prompt for impact analysis
        """
        logger.info("Building impact analysis generation prompt")
        
        # Build context sections
        bpmn_context = build_bpmn_context(self.bpmn_data) if self.bpmn_data else "No BPMN data provided"
        schema_context = build_schema_context(self.schema_data) if self.schema_data else "No schema data provided"
        event_context = build_event_context(self.event_data) if self.event_data else "No event data provided"
        diff_context = build_diff_context(self.diff_data) if self.diff_data else "No diff analysis available"
        handler_context = build_handler_context(self.handler_data) if self.handler_data else "No handler data provided"
        
        # Default user prompt if not provided
        if not user_prompt:
            user_prompt = "Analyze the impact of all detected changes on testing, systems, and operations. Provide specific recommendations for each impacted area."
        
        # Build context prompt with handler context
        context_prompt = f"""{CONTEXT_PROMPT_TEMPLATE.format(
            bpmn_context=bpmn_context,
            schema_context=schema_context,
            event_context=event_context,
            diff_context=diff_context,
            user_prompt=user_prompt
        )}

=== HANDLER.JS IMPLEMENTATION ===
{handler_context}
"""
        
        # Combine system prompt + context
        full_prompt = f"{IMPACT_ANALYSIS_SYSTEM_PROMPT}\n\n{context_prompt}"
        
        logger.debug(f"Impact analysis prompt length: {len(full_prompt)} characters")
        
        return full_prompt
    
    def build_it_impact_analysis_prompt(self, user_prompt: str = "") -> str:
        """
        Build complete prompt for IT-focused impact analysis generation
        
        Args:
            user_prompt: Optional user instructions for IT impact analysis focus
            
        Returns:
            Complete prompt for IT impact analysis
        """
        logger.info("Building IT impact analysis generation prompt")
        
        # Build context sections
        bpmn_context = build_bpmn_context(self.bpmn_data) if self.bpmn_data else "No BPMN data provided"
        schema_context = build_schema_context(self.schema_data) if self.schema_data else "No schema data provided"
        event_context = build_event_context(self.event_data) if self.event_data else "No event data provided"
        diff_context = build_diff_context(self.diff_data) if self.diff_data else "No diff analysis available"
        handler_context = build_handler_context(self.handler_data) if self.handler_data else "No handler data provided"
        
        # Default user prompt if not provided
        if not user_prompt:
            user_prompt = "Analyze IT impact focusing on integration points, cross-process dependencies, API changes, data migration needs, and system infrastructure requirements."
        
        # Build context prompt with handler context
        context_prompt = f"""{CONTEXT_PROMPT_TEMPLATE.format(
            bpmn_context=bpmn_context,
            schema_context=schema_context,
            event_context=event_context,
            diff_context=diff_context,
            user_prompt=user_prompt
        )}

=== HANDLER.JS IMPLEMENTATION ===
{handler_context}
"""
        
        # Combine system prompt + context
        full_prompt = f"{IT_IMPACT_ANALYSIS_SYSTEM_PROMPT}\n\n{context_prompt}"
        
        logger.debug(f"IT impact analysis prompt length: {len(full_prompt)} characters")
        
        return full_prompt

    def build_combined_prompt(self, user_prompt: str) -> str:
        """
        Build a combined prompt for generating both test scenarios and impact analysis
        
        Args:
            user_prompt: User's requirements
            
        Returns:
            Combined prompt for both outputs
        """
        logger.info("Building combined prompt for test scenarios + impact analysis")
        
        # Build context sections
        bpmn_context = build_bpmn_context(self.bpmn_data) if self.bpmn_data else "No BPMN data provided"
        schema_context = build_schema_context(self.schema_data) if self.schema_data else "No schema data provided"
        event_context = build_event_context(self.event_data) if self.event_data else "No event data provided"
        diff_context = build_diff_context(self.diff_data) if self.diff_data else "No diff analysis available"
        handler_context = build_handler_context(self.handler_data) if self.handler_data else "No handler data provided"
        
        # Use the TEST_SCENARIO_SYSTEM_PROMPT for CSV output
        combined_system_prompt = TEST_SCENARIO_SYSTEM_PROMPT
        
        # Build context
        context_prompt = f"""{CONTEXT_PROMPT_TEMPLATE.format(
            bpmn_context=bpmn_context,
            schema_context=schema_context,
            event_context=event_context,
            handler_context=handler_context,
            diff_context=diff_context,
            user_prompt=user_prompt
        )}

=== HANDLER.JS IMPLEMENTATION ===
{handler_context}
"""
        
        full_prompt = f"{combined_system_prompt}\n\n{context_prompt}"
        
        logger.debug(f"Combined prompt length: {len(full_prompt)} characters")
        
        return full_prompt
    
    def build_comprehensive_it_impact_prompt(self, user_prompt: str = "") -> str:
        """
        Build complete prompt for comprehensive IT impact analysis
        
        Args:
            user_prompt: User's specific requirements/instructions
            
        Returns:
            Complete prompt for comprehensive IT impact analysis
        """
        logger.info("Building comprehensive IT impact analysis prompt")
        
        # Import the comprehensive IT analysis system prompt
        from .it_impact_system_prompt import IT_IMPACT_ANALYSIS_SYSTEM_PROMPT
        
        # Build context sections
        bpmn_context = build_bpmn_context(self.bpmn_data) if self.bpmn_data else "No BPMN data provided"
        schema_context = build_schema_context(self.schema_data) if self.schema_data else "No schema data provided"
        event_context = build_event_context(self.event_data) if self.event_data else "No event data provided"
        diff_context = build_diff_context(self.diff_data) if self.diff_data else "No diff analysis available"
        handler_context = build_handler_context(self.handler_data) if self.handler_data else "No handler data provided"
        
        # Build comprehensive context for IT analysis
        it_context_prompt = f"""
=== TECHNICAL ANALYSIS CONTEXT ===

{bpmn_context}

{schema_context}

{event_context}

{diff_context}

=== HANDLER.JS IMPLEMENTATION ===
{handler_context}

=== USER REQUIREMENTS ===
{user_prompt}

=== ANALYSIS REQUEST ===
Please perform comprehensive IT impact analysis following ALL 6 mandatory categories:
1. Component Impact Mapping (Direct vs Indirect impacts)
2. Technical Impact Categories (All 5 subcategories) 
3. Risk Identification (Specific technical risks with triggers)
4. Mitigation Strategy (Every risk must have mitigation)
5. Verification & Validation (Actionable post-deploy checks)
6. Confidence Level (With specific reasoning)

Focus on TECHNICAL IMPACT ANALYSIS, not test scenarios.
Output must be valid JSON matching ComprehensiveITImpactAssessment schema exactly.
"""
        
        # Combine system prompt + context
        full_prompt = f"{IT_IMPACT_ANALYSIS_SYSTEM_PROMPT}\n\n{it_context_prompt}"
        
        logger.debug(f"Comprehensive IT impact analysis prompt length: {len(full_prompt)} characters")
        
        return full_prompt
    
    def get_context_summary(self) -> Dict[str, Any]:
        """Get summary of available context data"""
        summary = {
            'has_bpmn': self.bpmn_data is not None,
            'has_schema': self.schema_data is not None,
            'has_events': self.event_data is not None,
            'has_diff': self.diff_data is not None
        }
        
        if self.bpmn_data:
            summary['bpmn_tasks'] = len(self.bpmn_data.get('user_tasks', []))
            summary['bpmn_gateways'] = len(self.bpmn_data.get('gateways', []))
        
        if self.schema_data:
            summary['schema_fields'] = len(self.schema_data.get('fields', []))
        
        if self.event_data:
            summary['total_events'] = (
                len(self.event_data.get('on_render_events', [])) +
                len(self.event_data.get('on_click_events', [])) +
                len(self.event_data.get('on_submit_events', []))
            )
        
        if self.diff_data:
            summary['has_changes'] = self.diff_data.get('has_changes', False)
            summary['total_changes'] = self.diff_data.get('summary', {}).get('total_changes', 0)
        
        return summary
