"""
Main Module - AutoTest Generator Orchestrator
Entry point for the automated test scenario and impact analysis generator
"""
import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any
import argparse

from .config.settings import settings
from .parsers import BPMNParser, SchemaParser, EventParser
from .analyzers import BPMNDiffAnalyzer, ImpactAnalyzer
from .analyzers.comprehensive_it_analyzer import ComprehensiveITImpactAnalyzer
from .prompt import PromptBuilder
from .ai import GeminiClient
from .generators import OutputGenerator

# Configure logging with UTF-8 encoding
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('autotest_generator.log', encoding='utf-8')
    ],
    encoding='utf-8',
    force=True
)
logger = logging.getLogger(__name__)


class AutoTestGenerator:
    """Main orchestrator for test scenario and impact analysis generation"""
    
    def __init__(self):
        """Initialize the generator with all required components"""
        logger.info("Initializing AutoTest Generator")
        
        # Validate settings
        try:
            settings.validate()
            settings.ensure_output_dir()
        except Exception as e:
            logger.error(f"Configuration error: {e}")
            raise
        
        # Initialize components
        self.bpmn_parser = BPMNParser()
        self.schema_parser = SchemaParser()
        self.event_parser = EventParser()
        self.diff_analyzer = BPMNDiffAnalyzer()
        self.impact_analyzer = ImpactAnalyzer()
        self.comprehensive_it_analyzer = ComprehensiveITImpactAnalyzer()
        self.prompt_builder = PromptBuilder()
        self.gemini_client = GeminiClient()
        self.output_generator = OutputGenerator()
        
        logger.info("AutoTest Generator initialized successfully")
    
    def generate(
        self,
        bpmn_before_path: str,
        schema_path: str,
        event_path: str,
        user_prompt: str,
        bpmn_after_path: Optional[str] = None,
        handler_path: Optional[str] = None,
        output_file: Optional[str] = None,
        generate_markdown: bool = True
    ) -> Dict[str, Any]:
        """
        Generate test scenarios and impact analysis
        
        Args:
            bpmn_before_path: Path to BPMN before file
            schema_path: Path to Form.io schema file
            event_path: Path to event configuration file
            user_prompt: User's requirements and instructions
            bpmn_after_path: Optional path to BPMN after file for diff analysis
            handler_path: Optional path to handler.js data JSON file
            output_file: Optional custom output filename
            generate_markdown: Whether to generate markdown report
            
        Returns:
            Dictionary with test_scenarios and impact_analysis
        """
        try:
            # Step 1: Parse BPMN files
            bpmn_before = self.bpmn_parser.parse_file(Path(bpmn_before_path))
            print(f"\n✓ Parsed BPMN: {bpmn_before.name} - {len(bpmn_before.user_tasks)} User Tasks")
            
            bpmn_after = None
            if bpmn_after_path:
                bpmn_after = self.bpmn_parser.parse_file(Path(bpmn_after_path))
                print(f"✓ Parsed BPMN after: {bpmn_after.name}")
            
            # Step 2: Parse Schema (Multi-task support)
            schemas_result = self.schema_parser.parse_file(Path(schema_path))
            if isinstance(schemas_result, dict):
                print(f"✓ Parsed {len(schemas_result)} Schema configurations (Multi-Task Mode)")
                for task_id in schemas_result.keys():
                    print(f"  - Schema for Task: {task_id}")
            else:
                print(f"✓ Parsed Single Schema: {schemas_result.title or 'Untitled'}")
            
            # Step 3: Parse Events (Multi-task support)
            events_result = self.event_parser.parse_file(Path(event_path))
            if isinstance(events_result, dict):
                print(f"✓ Parsed {len(events_result)} Event configurations (Multi-Task Mode)")
                for task_id in events_result.keys():
                    print(f"  - Events for Task: {task_id}")
            else:
                print(f"✓ Parsed Single Event Configuration")
            
            # Step 3.5: Parse Handler.js data (if provided)
            handlers_data = None
            if handler_path:
                try:
                    import json
                    with open(handler_path, 'r', encoding='utf-8') as f:
                        handlers_data = json.load(f)
                    print(f"✓ Loaded {len(handlers_data)} Handler configurations")
                    for handler_id in handlers_data.keys():
                        print(f"  - Handler for: {handler_id}")
                except Exception as e:
                    print(f"⚠ Failed to load handler data: {e}")
            
            # Step 4: Diff Analysis
            process_diff = self.diff_analyzer.compare_processes(bpmn_before, bpmn_after)
            if process_diff.has_changes:
                print(f"✓ Detected {process_diff.summary['total_changes']} changes between BPMN versions")
            else:
                print("✓ No changes detected (single process mode)")
            
            # Step 5: Build Prompts with Multi-Task Data
            print("\n🔄 Building AI prompts with complete context...")
            
            # Convert results to dict format for prompt builder
            schema_data = schemas_result.to_dict() if hasattr(schemas_result, 'to_dict') else (
                {task_id: schema.to_dict() for task_id, schema in schemas_result.items()} 
                if isinstance(schemas_result, dict) else schemas_result
            )
            
            event_data = events_result.to_dict() if hasattr(events_result, 'to_dict') else (
                {task_id: config.to_dict() for task_id, config in events_result.items()}
                if isinstance(events_result, dict) else events_result
            )
            
            self.prompt_builder.set_bpmn_data(bpmn_before.to_dict())
            self.prompt_builder.set_schema_data(schema_data)
            self.prompt_builder.set_event_data(event_data)
            self.prompt_builder.set_diff_data(process_diff.to_dict())
            if handlers_data:
                self.prompt_builder.set_handler_data(handlers_data)
            
            combined_prompt = self.prompt_builder.build_combined_prompt(user_prompt)
            print("✓ AI prompt built successfully")
            
            # Validate prompt length
            if not self.gemini_client.validate_prompt_length(combined_prompt):
                print("⚠ Prompt is very long, generation may take longer")
            
            # Step 6: Generate with AI (CSV Format)
            print("\n🤖 Generating Test Scenarios with Vertex AI Gemini...")
            print("⏳ This may take a few moments...")

            # Generate CSV response directly
            ai_result = self.gemini_client.generate_content(
                prompt=combined_prompt,
                max_retries=3,
                parse_json=False  # We expect CSV text, not JSON
            )

            # Extract CSV content from response
            if 'error' in ai_result:
                logger.error(f"AI generation failed: {ai_result}")
                return ai_result
            
            csv_text = ai_result.get('text', '')
            if not csv_text:
                logger.error("Empty response from AI")
                return {'error': 'Empty AI response'}
            
            # Parse CSV response to test scenarios
            test_scenarios = self.output_generator.parse_csv_response(csv_text)
            
            # Step 6.5: Generate IT Impact Analysis (NEW)
            print("\n🔍 Generating IT Impact Analysis with AI...")
            
            # Build IT-focused prompt
            it_prompt = self.prompt_builder.build_it_impact_analysis_prompt(user_prompt)
            
            # Generate IT impact analysis
            it_result = self.gemini_client.generate_it_impact_analysis(
                prompt=it_prompt,
                max_retries=3
            )
            
            it_impact_analysis = it_result.get('it_impact_analysis', [])
            if isinstance(it_impact_analysis, dict):
                # Convert single impact to list format for consistency
                it_impact_analysis = [it_impact_analysis]
            
            # Create combined impact analysis (traditional + IT-focused)
            impact_analysis = {
                'impacts': [],
                'it_impacts': it_impact_analysis,
                'overall_assessment': {
                    'total_changes': 0,
                    'highest_risk': 'low',
                    'testing_effort': 'minimal',
                    'recommendations': ['Review test scenarios generated from CSV format']
                },
                'it_assessment': it_result.get('overall_it_assessment', {})
            }

            print(f"✅ Generated {len(test_scenarios)} test scenarios")
            print(f"✅ Generated IT impact analysis with {len(it_impact_analysis)} impacts")
            
            # Step 7: Generate Output
            print("\n📄 Generating output files...")
            
            metadata = {
                'bpmn_before': bpmn_before_path,
                'bpmn_after': bpmn_after_path,
                'schema': schema_path,
                'events': event_path,
                'handlers': handler_path,
                'user_prompt': user_prompt,
                'has_diff': process_diff.has_changes,
                'multi_task_mode': isinstance(schemas_result, dict) or isinstance(events_result, dict)
            }
            
            # Save raw CSV and parsed JSON
            csv_path, test_scenarios = self.output_generator.save_csv_scenarios(
                csv_text=csv_text,
                filename=output_file.replace('.json', '') if output_file else None
            )
            print(f"✓ CSV output saved: {csv_path}")
            
            # Also save combined JSON output for compatibility
            json_path = self.output_generator.generate_output(
                test_scenarios=test_scenarios,
                impact_analysis=impact_analysis,
                metadata=metadata,
                output_file=output_file
            )
            print(f"✓ JSON output saved: {json_path}")
            
            # Save Markdown report
            if generate_markdown:
                md_filename = output_file.replace('.json', '.md') if output_file else None
                md_path = self.output_generator.format_markdown_report(
                    test_scenarios=test_scenarios,
                    impact_analysis=impact_analysis,
                    output_file=md_filename
                )
                print(f"✓ Markdown report saved: {md_path}")
            
            print("\n" + "="*50)
            print("✅ Test Scenario Generation Complete!")
            print("="*50)
            
            return {
                'success': True,
                'test_scenarios': test_scenarios,
                'impact_analysis': impact_analysis,
                'output_files': {
                    'json': str(json_path),
                    'markdown': str(md_path) if generate_markdown else None
                },
                'metadata': metadata
            }
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            logger.exception("Full traceback:")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_comprehensive_it_impact(
        self,
        bpmn_before_path: str,
        bpmn_after_path: Optional[str] = None,
        schema_before_path: Optional[str] = None,
        schema_after_path: Optional[str] = None,
        event_before_path: Optional[str] = None,
        event_after_path: Optional[str] = None,
        handler_files: Optional[Dict[str, str]] = None,
        user_prompt: str = ""
    ) -> Dict[str, Any]:
        """
        Generate comprehensive IT impact analysis following MVP specifications
        
        Args:
            bpmn_before_path: Path to BPMN before file
            bpmn_after_path: Optional path to BPMN after file
            schema_before_path: Optional path to schema before file
            schema_after_path: Optional path to schema after file
            event_before_path: Optional path to event before file
            event_after_path: Optional path to event after file
            handler_files: Optional dict mapping task IDs to handler file content
            user_prompt: User's specific requirements
            
        Returns:
            Dictionary with comprehensive IT impact assessment
        """
        try:
            logger.info("Starting comprehensive IT impact analysis")
            
            # Parse BPMN files
            bpmn_before = self.bpmn_parser.parse_file(Path(bpmn_before_path))
            bpmn_after = None
            if bpmn_after_path:
                bpmn_after = self.bpmn_parser.parse_file(Path(bpmn_after_path))
            
            # Parse schema files
            schemas_before = None
            schemas_after = None
            if schema_before_path:
                schemas_before = self.schema_parser.parse_file(Path(schema_before_path))
            if schema_after_path:
                schemas_after = self.schema_parser.parse_file(Path(schema_after_path))
            
            # Parse event files
            events_before = None
            events_after = None
            if event_before_path:
                events_before = self.event_parser.parse_file(Path(event_before_path))
            if event_after_path:
                events_after = self.event_parser.parse_file(Path(event_after_path))
            
            # Generate process diff
            process_diff = self.diff_analyzer.compare_processes(bpmn_before, bpmn_after)
            
            # Set up prompt builder with context data
            self.prompt_builder.set_bpmn_data(bpmn_before.to_dict() if bpmn_before else None)
            if bpmn_after:
                # For comparison analysis, we could merge both BPMN data or handle separately
                pass
            
            if schemas_before:
                schema_data = schemas_before.to_dict() if hasattr(schemas_before, 'to_dict') else (
                    {task_id: schema.to_dict() for task_id, schema in schemas_before.items()} 
                    if isinstance(schemas_before, dict) else schemas_before
                )
                self.prompt_builder.set_schema_data(schema_data)
            
            if events_before:
                event_data = events_before.to_dict() if hasattr(events_before, 'to_dict') else (
                    {task_id: config.to_dict() for task_id, config in events_before.items()}
                    if isinstance(events_before, dict) else events_before
                )
                self.prompt_builder.set_event_data(event_data)
            
            self.prompt_builder.set_diff_data(process_diff.to_dict())
            
            if handler_files:
                self.prompt_builder.set_handler_data(handler_files)
            
            # Build comprehensive IT impact analysis prompt
            comprehensive_prompt = self.prompt_builder.build_comprehensive_it_impact_prompt(user_prompt)
            
            # Generate comprehensive IT impact analysis using AI
            logger.info("Generating comprehensive IT impact analysis with AI...")
            ai_result = self.gemini_client.generate_content(
                prompt=comprehensive_prompt,
                max_retries=3,
                parse_json=True
            )
            
            if 'error' in ai_result:
                logger.error(f"AI generation failed: {ai_result}")
                return {
                    'success': False,
                    'error': f"AI analysis failed: {ai_result.get('error', 'Unknown error')}",
                    'comprehensive_assessment': {}
                }
            
            # Create assessment from AI result
            assessment_data = ai_result if isinstance(ai_result, dict) else {}
            
            # Validate required fields and provide defaults
            assessment = {
                'component_impacts': assessment_data.get('component_impacts', []),
                'technical_impacts': assessment_data.get('technical_impacts', []),
                'identified_risks': assessment_data.get('identified_risks', []),
                'mitigation_strategies': assessment_data.get('mitigation_strategies', []),
                'post_deploy_checks': assessment_data.get('post_deploy_checks', []),
                'confidence_assessment': assessment_data.get('confidence_assessment', {
                    'level': 'medium',
                    'reason': 'Analysis completed with available data',
                    'limitations': [],
                    'assumptions': [],
                    'missing_information': []
                }),
                'change_summary': assessment_data.get('change_summary', 'IT impact analysis completed'),
                'overall_risk_level': assessment_data.get('overall_risk_level', 'medium'),
                'readiness_for_deployment': assessment_data.get('readiness_for_deployment', True)
            }
            
            return {
                'success': True,
                'comprehensive_assessment': assessment,
                'metadata': {
                    'bpmn_before': bpmn_before_path,
                    'bpmn_after': bpmn_after_path,
                    'schema_before': schema_before_path,
                    'schema_after': schema_after_path,
                    'event_before': event_before_path,
                    'event_after': event_after_path,
                    'has_handlers': bool(handler_files),
                    'user_prompt': user_prompt
                }
            }
            
        except Exception as e:
            logger.error(f"Comprehensive IT impact analysis failed: {e}")
            logger.exception("Full traceback:")
            return {
                'success': False,
                'error': str(e),
                'comprehensive_assessment': {}
            }
            
        # (Original generate() error handling remains above; no duplicate except block required here)


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description='Automated Test Scenario & Impact Analysis Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate from before BPMN only
  python -m src.main --bpmn-before examples/bpmn_before.xml \\
                      --schema examples/schema.json \\
                      --event examples/event.json \\
                      --prompt "Generate comprehensive test scenarios"
  
  # Generate with before/after comparison
  python -m src.main --bpmn-before examples/bpmn_before.xml \\
                      --bpmn-after examples/bpmn_after.xml \\
                      --schema examples/schema.json \\
                      --event examples/event.json \\
                      --prompt "Focus on validation testing" \\
                      --output results.json
        """
    )
    
    parser.add_argument(
        '--bpmn-before',
        required=True,
        help='Path to BPMN before XML file'
    )
    parser.add_argument(
        '--bpmn-after',
        help='Path to BPMN after XML file (optional, for diff analysis)'
    )
    parser.add_argument(
        '--schema',
        required=True,
        help='Path to Form.io schema JSON file'
    )
    parser.add_argument(
        '--event',
        required=True,
        help='Path to event configuration JSON file'
    )
    parser.add_argument(
        '--prompt',
        required=True,
        help='User prompt with requirements and instructions'
    )
    parser.add_argument(
        '--output',
        help='Output filename (default: auto-generated with timestamp)'
    )
    parser.add_argument(
        '--no-markdown',
        action='store_true',
        help='Skip markdown report generation'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    # Set log level
    logging.getLogger().setLevel(args.log_level)
    
    # Initialize generator
    generator = AutoTestGenerator()
    
    # Generate
    result = generator.generate(
        bpmn_before_path=args.bpmn_before,
        bpmn_after_path=args.bpmn_after,
        schema_path=args.schema,
        event_path=args.event,
        user_prompt=args.prompt,
        output_file=args.output,
        generate_markdown=not args.no_markdown
    )
    
    # Exit with appropriate code
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
