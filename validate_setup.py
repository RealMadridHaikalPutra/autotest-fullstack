"""
Validation and Testing Helper
Run this to validate your setup before running the main generator
"""
import sys
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def validate_environment():
    """Validate environment setup"""
    logger.info("=" * 60)
    logger.info("Environment Validation")
    logger.info("=" * 60)
    
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 9):
        issues.append("Python 3.9+ required")
    else:
        logger.info(f"✓ Python version: {sys.version.split()[0]}")
    
    # Check .env file
    env_file = Path(".env")
    if not env_file.exists():
        issues.append(".env file not found. Copy from .env.example")
    else:
        logger.info("✓ .env file exists")
    
    # Check GOOGLE_APPLICATION_CREDENTIALS
    gac = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not gac:
        issues.append("GOOGLE_APPLICATION_CREDENTIALS not set")
    elif not Path(gac).exists():
        issues.append(f"Service account key not found: {gac}")
    else:
        logger.info("✓ Google Cloud credentials configured")
    
    # Check required packages
    try:
        import google.cloud.aiplatform
        logger.info("✓ google-cloud-aiplatform installed")
    except ImportError:
        issues.append("google-cloud-aiplatform not installed")
    
    try:
        import lxml
        logger.info("✓ lxml installed")
    except ImportError:
        issues.append("lxml not installed")
    
    try:
        import pydantic
        logger.info("✓ pydantic installed")
    except ImportError:
        issues.append("pydantic not installed")
    
    try:
        import dotenv
        logger.info("✓ python-dotenv installed")
    except ImportError:
        issues.append("python-dotenv not installed")
    
    # Check example files
    example_dir = Path("examples")
    required_examples = ["bpmn_before.xml", "schema.json", "event.json"]
    
    for example_file in required_examples:
        file_path = example_dir / example_file
        if file_path.exists():
            logger.info(f"✓ Example file exists: {example_file}")
        else:
            issues.append(f"Example file missing: {example_file}")
    
    # Check output directory
    output_dir = Path("output")
    if not output_dir.exists():
        output_dir.mkdir(exist_ok=True)
        logger.info("✓ Created output directory")
    else:
        logger.info("✓ Output directory exists")
    
    # Summary
    logger.info("=" * 60)
    if issues:
        logger.error(f"❌ Found {len(issues)} issue(s):")
        for issue in issues:
            logger.error(f"  - {issue}")
        return False
    else:
        logger.info("✅ All checks passed!")
        return True


def test_parsers():
    """Test parser functionality"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("Parser Tests")
    logger.info("=" * 60)
    
    try:
        from src.parsers import BPMNParser, SchemaParser, EventParser
        
        # Test BPMN Parser
        logger.info("Testing BPMN Parser...")
        bpmn_parser = BPMNParser()
        bpmn_process = bpmn_parser.parse_file(Path("examples/bpmn_before.xml"))
        logger.info(f"✓ Parsed BPMN: {bpmn_process.name}")
        logger.info(f"  - User Tasks: {len(bpmn_process.user_tasks)}")
        logger.info(f"  - Gateways: {len(bpmn_process.gateways)}")
        logger.info(f"  - Flows: {len(bpmn_process.sequence_flows)}")
        
        # Test Schema Parser
        logger.info("Testing Schema Parser...")
        schema_parser = SchemaParser()
        schema = schema_parser.parse_file(Path("examples/schema.json"))
        logger.info(f"✓ Parsed Schema: {schema.title}")
        logger.info(f"  - Fields: {len(schema.fields)}")
        logger.info(f"  - Buttons: {len(schema.buttons)}")
        
        # Test Event Parser
        logger.info("Testing Event Parser...")
        event_parser = EventParser()
        events = event_parser.parse_file(Path("examples/event.json"))
        logger.info(f"✓ Parsed Events for task: {events.task_id}")
        logger.info(f"  - onRender: {len(events.on_render_events)}")
        logger.info(f"  - onClick: {len(events.on_click_events)}")
        logger.info(f"  - onSubmit: {len(events.on_submit_events)}")
        
        logger.info("=" * 60)
        logger.info("✅ Parser tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Parser test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_analyzers():
    """Test analyzer functionality"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("Analyzer Tests")
    logger.info("=" * 60)
    
    try:
        from src.parsers import BPMNParser
        from src.analyzers import BPMNDiffAnalyzer, ImpactAnalyzer
        
        # Parse before and after
        logger.info("Testing BPMN Diff Analyzer...")
        bpmn_parser = BPMNParser()
        before = bpmn_parser.parse_file(Path("examples/bpmn_before.xml"))
        after = bpmn_parser.parse_file(Path("examples/bpmn_after.xml"))
        
        # Test diff
        diff_analyzer = BPMNDiffAnalyzer()
        diff = diff_analyzer.compare_processes(before, after)
        
        logger.info(f"✓ Diff Analysis Complete")
        logger.info(f"  - Has Changes: {diff.has_changes}")
        logger.info(f"  - Total Changes: {diff.summary.get('total_changes', 0)}")
        logger.info(f"  - Tasks Added: {diff.summary.get('tasks_added', 0)}")
        logger.info(f"  - Tasks Modified: {diff.summary.get('tasks_modified', 0)}")
        
        # Test impact analyzer
        logger.info("Testing Impact Analyzer...")
        impact_analyzer = ImpactAnalyzer()
        impact = impact_analyzer.analyze_impact(diff)
        
        logger.info(f"✓ Impact Analysis Complete")
        logger.info(f"  - Risk Level: {impact.overall_risk_level}")
        logger.info(f"  - Impact Areas: {len(impact.impact_areas)}")
        logger.info(f"  - Recommendations: {len(impact.test_recommendations)}")
        
        logger.info("=" * 60)
        logger.info("✅ Analyzer tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Analyzer test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prompt_builder():
    """Test prompt builder"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("Prompt Builder Tests")
    logger.info("=" * 60)
    
    try:
        from src.parsers import BPMNParser, SchemaParser, EventParser
        from src.analyzers import BPMNDiffAnalyzer
        from src.prompt import PromptBuilder
        
        # Parse all inputs
        logger.info("Parsing inputs...")
        bpmn_parser = BPMNParser()
        schema_parser = SchemaParser()
        event_parser = EventParser()
        
        before = bpmn_parser.parse_file(Path("examples/bpmn_before.xml"))
        schema = schema_parser.parse_file(Path("examples/schema.json"))
        events = event_parser.parse_file(Path("examples/event.json"))
        
        diff_analyzer = BPMNDiffAnalyzer()
        diff = diff_analyzer.compare_processes(before, None)
        
        # Build prompt
        logger.info("Building prompt...")
        builder = PromptBuilder()
        builder.set_bpmn_data(before.to_dict())
        builder.set_schema_data(schema.to_dict())
        builder.set_event_data(events.to_dict())
        builder.set_diff_data(diff.to_dict())
        
        prompt = builder.build_test_scenario_prompt("Test prompt")
        
        logger.info(f"✓ Prompt built successfully")
        logger.info(f"  - Length: {len(prompt)} characters")
        logger.info(f"  - Estimated tokens: {len(prompt) // 4}")
        
        # Get context summary
        summary = builder.get_context_summary()
        logger.info(f"✓ Context summary:")
        for key, value in summary.items():
            logger.info(f"  - {key}: {value}")
        
        logger.info("=" * 60)
        logger.info("✅ Prompt builder tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Prompt builder test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_config():
    """Test configuration"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("Configuration Tests")
    logger.info("=" * 60)
    
    try:
        from src.config import settings
        
        logger.info(f"GCP Project ID: {settings.GCP_PROJECT_ID}")
        logger.info(f"GCP Location: {settings.GCP_LOCATION}")
        logger.info(f"Gemini Model: {settings.GEMINI_MODEL}")
        logger.info(f"Output Format: {settings.OUTPUT_FORMAT}")
        logger.info(f"Log Level: {settings.LOG_LEVEL}")
        logger.info(f"Base Dir: {settings.BASE_DIR}")
        logger.info(f"Output Dir: {settings.OUTPUT_DIR}")
        
        # Validate
        settings.validate()
        logger.info("✓ Configuration validated")
        
        # Ensure output dir
        settings.ensure_output_dir()
        logger.info("✓ Output directory ensured")
        
        logger.info("=" * 60)
        logger.info("✅ Configuration tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Configuration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all validation tests"""
    logger.info("")
    logger.info("╔══════════════════════════════════════════════════════════╗")
    logger.info("║       AutoTest Backend - Setup Validation              ║")
    logger.info("╚══════════════════════════════════════════════════════════╝")
    logger.info("")
    
    all_passed = True
    
    # Environment validation
    if not validate_environment():
        all_passed = False
        logger.error("")
        logger.error("Please fix environment issues before proceeding.")
        logger.error("See QUICKSTART.md for setup instructions.")
        return False
    
    # Configuration test
    if not test_config():
        all_passed = False
    
    # Parser tests
    if not test_parsers():
        all_passed = False
    
    # Analyzer tests
    if not test_analyzers():
        all_passed = False
    
    # Prompt builder test
    if not test_prompt_builder():
        all_passed = False
    
    # Final summary
    logger.info("")
    logger.info("=" * 60)
    if all_passed:
        logger.info("✅ ALL TESTS PASSED!")
        logger.info("")
        logger.info("Your setup is ready to use.")
        logger.info("Run: python -m src.main --help")
        logger.info("Or:  python run_example.ps1")
    else:
        logger.error("❌ SOME TESTS FAILED")
        logger.error("")
        logger.error("Please fix the issues above.")
    logger.info("=" * 60)
    logger.info("")
    
    return all_passed


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
