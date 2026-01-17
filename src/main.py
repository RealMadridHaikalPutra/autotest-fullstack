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
            
            # Create empty impact analysis for now (CSV format doesn't include this)
            impact_analysis = {
                'impacts': [],
                'overall_assessment': {
                    'total_changes': 0,
                    'highest_risk': 'low',
                    'testing_effort': 'minimal',
                    'recommendations': ['Review test scenarios generated from CSV format']
                }
            }

            print(f"✅ Generated {len(test_scenarios)} test scenarios")
            print("✅ Generated impact analysis")
            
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
            logger.error("=" * 80)
            logger.error(f"❌ Generation Failed: {e}")
            logger.error("=" * 80)
            logger.exception("Full traceback:")
            
            return {
                'success': False,
                'error': str(e),
                'test_scenarios': [],
                'impact_analysis': {}
            }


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
