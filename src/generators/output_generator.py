"""  
Output Generator Module
Formats and saves generated test scenarios and impact analysis
"""
from typing import Dict, List, Any, Optional
from pathlib import Path
import json
import csv
import io
import re
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OutputGenerator:
    """Generates and formats output files"""
    
    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize output generator
        
        Args:
            output_dir: Directory for output files (default: from settings)
        """
        from ..config.settings import settings
        self.output_dir = output_dir or settings.OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True, parents=True)
        logger.info(f"Output directory: {self.output_dir}")
    
    def parse_csv_response(self, csv_text: str) -> List[Dict[str, Any]]:
        """
        Parse CSV text response from AI into list of dictionaries
        
        Args:
            csv_text: CSV formatted text from AI
            
        Returns:
            List of test scenario dictionaries
        """
        test_scenarios = []
        
        try:
            # Clean up the CSV text - remove any non-CSV content
            lines = csv_text.strip().split('\n')
            
            # Find CSV content (starts with header containing "No." and "Proc Def Key")
            csv_start = -1
            for i, line in enumerate(lines):
                if 'No.' in line and 'Proc Def Key' in line:
                    csv_start = i
                    break
            
            if csv_start == -1:
                logger.error("No CSV header found in response")
                return []
            
            # Extract CSV lines
            csv_lines = lines[csv_start:]
            csv_content = '\n'.join(csv_lines)
            
            # Parse CSV
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            for row_num, row in enumerate(csv_reader, start=1):
                try:
                    # Convert CSV row to test scenario format matching the new columns
                    scenario = {
                        'no': row.get('No.', str(row_num)),
                        'proc_def_key': row.get('Proc Def Key', ''),
                        'activity': row.get('Activity', ''),
                        'objective_skenario': row.get('Objective Skenario', ''),
                        'test_script': row.get('Test Script', ''),
                        'test_data': row.get('Test Data', ''),
                        'type_case': row.get('TYPE CASE', ''),
                        'expected_result_bpmn': row.get('Expected Result (BPMN)', ''),
                        'expected_result_data': row.get('Expected Result (Data)', ''),
                        'actual_result_bpmn': row.get('Actual Result (BPMN)', ''),
                        'actual_result_data': row.get('Actual Result (Data)', ''),
                        'success_failed': row.get('Success / Failed', ''),
                        'notes': row.get('Notes', ''),
                        'evidence': row.get('Evidence', ''),
                        'tester_it': row.get('Tester IT', ''),
                        'testing_date': row.get('Testing Date', ''),
                        'tester_user_uat': row.get('Tester User (UAT)', ''),
                        'actual_result_bpmn_uat': row.get('Actual Result (BPMN)', ''),  # Duplicate column
                        'actual_result_data_uat': row.get('Actual Result (Data)', ''),  # Duplicate column
                        'evidence_uat': row.get('Evidence UAT', ''),
                        'test_script_by': row.get('TEST SCRIPT (BY)', ''),
                        
                        # Legacy fields for compatibility
                        'test_id': f"TC{row_num:03d}",
                        'title': row.get('Objective Skenario', f'Test Case {row_num}'),
                        'test_objective': row.get('Objective Skenario', ''),
                        'category': self._map_type_case_to_category(row.get('TYPE CASE', '')),
                        'priority': 'medium',
                        'scenario_type': row.get('TYPE CASE', ''),
                        'test_steps': self._parse_test_steps(row.get('Test Script', '')),
                        'preconditions': []
                    }
                    
                    test_scenarios.append(scenario)
                    
                except Exception as e:
                    logger.warning(f"Error parsing CSV row {row_num}: {e}")
                    continue
            
            logger.info(f"Successfully parsed {len(test_scenarios)} test scenarios from CSV")
            
        except Exception as e:
            logger.error(f"Error parsing CSV response: {e}")
            
        return test_scenarios
    
    def _map_type_case_to_category(self, type_case: str) -> str:
        """Map TYPE CASE to category for UI compatibility"""
        type_case_lower = type_case.lower()
        if 'positive' in type_case_lower:
            return 'Business_Logic'
        elif 'negative' in type_case_lower:
            return 'Error_Handling'
        elif 'boundary' in type_case_lower or 'edge' in type_case_lower:
            return 'Input_Validation'
        else:
            return 'Business_Logic'
    
    def _parse_test_steps(self, steps_text: str) -> List[Dict[str, Any]]:
        """
        Parse test steps text into structured format
        
        Args:
            steps_text: Text containing numbered test steps
            
        Returns:
            List of step dictionaries
        """
        if not steps_text or steps_text.strip() == '':
            return []
        
        steps = []
        
        # Split by numbered steps (1. 2. 3. etc.)
        step_pattern = r'(\d+\.\s*)(.+?)(?=\d+\.\s*|$)'
        matches = re.findall(step_pattern, steps_text, re.DOTALL)
        
        for i, (step_num, step_content) in enumerate(matches, 1):
            step = {
                'step_number': i,
                'action': step_content.strip(),
                'expected_result': ''
            }
            steps.append(step)
        
        # If no numbered pattern found, treat as single step
        if not steps and steps_text.strip():
            steps = [{
                'step_number': 1,
                'action': steps_text.strip(),
                'expected_result': ''
            }]
        
        return steps
    
    def save_csv_scenarios(
        self,
        csv_text: str,
        filename: Optional[str] = None
    ) -> tuple[Path, List[Dict[str, Any]]]:
        """
        Parse CSV response and save both CSV and JSON formats
        
        Args:
            csv_text: CSV formatted response from AI
            filename: Optional custom filename base
            
        Returns:
            Tuple of (CSV file path, parsed test scenarios)
        """
        logger.info("Saving CSV test scenarios")
        
        # Parse CSV to get structured data
        test_scenarios = self.parse_csv_response(csv_text)
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"test_scenarios_{timestamp}"
        
        # Save raw CSV
        csv_path = self.output_dir / f"{filename}.csv"
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            f.write(csv_text)
        
        # Also save as JSON for compatibility
        json_path = self.output_dir / f"{filename}.json"
        output_data = {
            'metadata': self._build_metadata(),
            'test_scenarios': test_scenarios,
            'summary': {
                'total_scenarios': len(test_scenarios),
                'by_category': self._count_by_category(test_scenarios),
                'by_priority': self._count_by_priority(test_scenarios)
            }
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"CSV saved to: {csv_path}")
        logger.info(f"JSON saved to: {json_path}")
        
        return csv_path, test_scenarios
    
    def generate_output(
        self,
        test_scenarios: List[Dict[str, Any]],
        impact_analysis: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
        output_file: Optional[str] = None
    ) -> Path:
        """
        Generate complete output with test scenarios and impact analysis
        
        Args:
            test_scenarios: List of test scenario dictionaries
            impact_analysis: Impact analysis dictionary
            metadata: Optional metadata to include
            output_file: Optional custom output filename
            
        Returns:
            Path to generated output file
        """
        logger.info("Generating output file")
        
        # Prepare output structure
        output_data = {
            'metadata': self._build_metadata(metadata),
            'test_scenarios': test_scenarios,
            'impact_analysis': impact_analysis,
            'summary': self._build_summary(test_scenarios, impact_analysis)
        }
        
        # Determine output filename
        if not output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"test_analysis_{timestamp}.json"
        
        output_path = self.output_dir / output_file
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Output saved to: {output_path}")
        
        return output_path
    
    def save_test_scenarios(
        self,
        test_scenarios: List[Dict[str, Any]],
        filename: Optional[str] = None
    ) -> Path:
        """
        Save only test scenarios
        
        Args:
            test_scenarios: List of test scenarios
            filename: Optional custom filename
            
        Returns:
            Path to saved file
        """
        logger.info("Saving test scenarios")
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"test_scenarios_{timestamp}.json"
        
        output_path = self.output_dir / filename
        
        output_data = {
            'metadata': self._build_metadata(),
            'test_scenarios': test_scenarios,
            'summary': {
                'total_scenarios': len(test_scenarios),
                'by_category': self._count_by_category(test_scenarios),
                'by_priority': self._count_by_priority(test_scenarios)
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Test scenarios saved to: {output_path}")
        
        return output_path
    
    def save_impact_analysis(
        self,
        impact_analysis: Dict[str, Any],
        filename: Optional[str] = None
    ) -> Path:
        """
        Save only impact analysis
        
        Args:
            impact_analysis: Impact analysis dictionary
            filename: Optional custom filename
            
        Returns:
            Path to saved file
        """
        logger.info("Saving impact analysis")
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"impact_analysis_{timestamp}.json"
        
        output_path = self.output_dir / filename
        
        output_data = {
            'metadata': self._build_metadata(),
            'impact_analysis': impact_analysis
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Impact analysis saved to: {output_path}")
        
        return output_path
    
    def _build_metadata(self, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build metadata section"""
        default_metadata = {
            'generated_at': datetime.now().isoformat(),
            'generator': 'AutoTest Backend',
            'version': '1.0.0'
        }
        
        if metadata:
            default_metadata.update(metadata)
        
        return default_metadata
    
    def _build_summary(
        self,
        test_scenarios: List[Dict[str, Any]],
        impact_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Build summary section"""
        summary = {
            'test_scenarios': {
                'total': len(test_scenarios),
                'by_category': self._count_by_category(test_scenarios),
                'by_priority': self._count_by_priority(test_scenarios)
            },
            'impact_analysis': {}
        }
        
        # Extract impact summary if available
        if 'overall_assessment' in impact_analysis:
            summary['impact_analysis'] = impact_analysis['overall_assessment']
        elif 'impacts' in impact_analysis:
            summary['impact_analysis'] = {
                'total_impacts': len(impact_analysis['impacts']),
                'areas_affected': list(set(
                    area 
                    for impact in impact_analysis['impacts'] 
                    for area in impact.get('impact_areas', [])
                ))
            }
        
        return summary
    
    def _count_by_category(self, test_scenarios: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count test scenarios by category"""
        categories = {}
        for scenario in test_scenarios:
            # Use 'category' from CSV parsing, fallback to old format
            category = scenario.get('category') or scenario.get('Scenario_Category', 'unknown')
            categories[category] = categories.get(category, 0) + 1
        return categories
    
    def _count_by_priority(self, test_scenarios: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count test scenarios by priority"""
        priorities = {}
        for scenario in test_scenarios:
            # Use 'priority' from CSV parsing, fallback to old format
            priority = scenario.get('priority') or scenario.get('Priority', 'unknown')
            priorities[priority] = priorities.get(priority, 0) + 1
        return priorities
    
    def format_markdown_report(
        self,
        test_scenarios: List[Dict[str, Any]],
        impact_analysis: Dict[str, Any],
        output_file: Optional[str] = None
    ) -> Path:
        """
        Generate human-readable markdown report
        
        Args:
            test_scenarios: Test scenarios
            impact_analysis: Impact analysis
            output_file: Optional custom filename
            
        Returns:
            Path to markdown report
        """
        logger.info("Generating markdown report")
        
        if not output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"test_report_{timestamp}.md"
        
        output_path = self.output_dir / output_file
        
        # Build markdown content
        md_lines = []
        md_lines.append("# Test Scenario & Impact Analysis Report\n")
        md_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        md_lines.append("---\n")
        
        # Test Scenarios Section
        md_lines.append("## Test Scenarios\n")
        md_lines.append(f"**Total Scenarios:** {len(test_scenarios)}\n")
        
        # Group by category
        categories = {}
        for scenario in test_scenarios:
            cat = scenario.get('category', 'unknown')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(scenario)
        
        for category, scenarios in categories.items():
            md_lines.append(f"\n### {category.replace('_', ' ').title()} ({len(scenarios)})\n")
            
            for scenario in scenarios:
                md_lines.append(f"\n#### {scenario.get('test_id', 'TC???')}: {scenario.get('title', 'Untitled')}\n")
                md_lines.append(f"**Priority:** {scenario.get('priority', 'N/A')}\n")
                
                # Preconditions
                if scenario.get('preconditions'):
                    md_lines.append("\n**Preconditions:**\n")
                    for precond in scenario['preconditions']:
                        md_lines.append(f"- {precond}\n")
                
                # Steps
                if scenario.get('steps'):
                    md_lines.append("\n**Test Steps:**\n")
                    for step in scenario['steps']:
                        md_lines.append(f"{step.get('step_number', '?')}. {step.get('action', 'N/A')}\n")
                        md_lines.append(f"   - **Expected:** {step.get('expected_result', 'N/A')}\n")
                
                md_lines.append("\n")
        
        # Impact Analysis Section
        md_lines.append("\n---\n")
        md_lines.append("## Impact Analysis\n")
        
        if 'impacts' in impact_analysis:
            md_lines.append(f"\n**Total Impacts:** {len(impact_analysis['impacts'])}\n")
            
            for impact in impact_analysis['impacts']:
                md_lines.append(f"\n### {impact.get('change_id', 'CHG???')}: {impact.get('change_type', 'Unknown')}\n")
                md_lines.append(f"**Risk Level:** {impact.get('risk_level', 'N/A')}\n")
                md_lines.append(f"**Affected Element:** {impact.get('affected_element', 'N/A')}\n")
                md_lines.append(f"\n{impact.get('description', 'No description')}\n")
                
                if impact.get('recommendations'):
                    md_lines.append("\n**Recommendations:**\n")
                    for rec in impact['recommendations']:
                        md_lines.append(f"- {rec}\n")
        
        if 'overall_assessment' in impact_analysis:
            md_lines.append("\n### Overall Assessment\n")
            assessment = impact_analysis['overall_assessment']
            for key, value in assessment.items():
                md_lines.append(f"- **{key.replace('_', ' ').title()}:** {value}\n")
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.writelines(md_lines)
        
        logger.info(f"Markdown report saved to: {output_path}")
        
        return output_path
