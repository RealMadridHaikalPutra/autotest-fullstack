"""
Impact Analyzer Module
Analyzes impact of BPMN and schema changes on testing and system
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import logging
from .bpmn_diff_analyzer import ProcessDiff, TaskChange, FlowChange, GatewayChange

logger = logging.getLogger(__name__)


@dataclass
class ImpactArea:
    """Represents an impact area"""
    area: str  # test, api, ui, role, data, integration
    description: str
    severity: str  # low, medium, high, critical
    affected_components: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'area': self.area,
            'description': self.description,
            'severity': self.severity,
            'affected_components': self.affected_components
        }


@dataclass
class ImpactAssessment:
    """Complete impact assessment"""
    change_summary: str
    overall_risk_level: str  # low, medium, high, critical
    impact_areas: List[ImpactArea] = field(default_factory=list)
    test_recommendations: List[str] = field(default_factory=list)
    regression_scope: List[str] = field(default_factory=list)
    migration_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'change_summary': self.change_summary,
            'overall_risk_level': self.overall_risk_level,
            'impact_areas': [ia.to_dict() for ia in self.impact_areas],
            'test_recommendations': self.test_recommendations,
            'regression_scope': self.regression_scope,
            'migration_notes': self.migration_notes
        }


class ImpactAnalyzer:
    """Analyzes impact of process changes"""
    
    def analyze_impact(
        self, 
        process_diff: ProcessDiff,
        schema_changes: Optional[Dict[str, Any]] = None
    ) -> ImpactAssessment:
        """
        Analyze impact of process and schema changes
        
        Args:
            process_diff: Diff from BPMN comparison
            schema_changes: Optional schema changes
            
        Returns:
            ImpactAssessment with detailed analysis
        """
        logger.info("Starting impact analysis")
        
        if not process_diff.has_changes:
            return self._no_changes_assessment()
        
        impact_areas = []
        test_recommendations = []
        regression_scope = []
        migration_notes = []
        
        # Analyze task changes
        task_impact = self._analyze_task_impact(process_diff.task_changes)
        impact_areas.extend(task_impact['areas'])
        test_recommendations.extend(task_impact['recommendations'])
        regression_scope.extend(task_impact['regression'])
        
        # Analyze flow changes
        flow_impact = self._analyze_flow_impact(process_diff.flow_changes)
        impact_areas.extend(flow_impact['areas'])
        test_recommendations.extend(flow_impact['recommendations'])
        regression_scope.extend(flow_impact['regression'])
        
        # Analyze gateway changes
        gateway_impact = self._analyze_gateway_impact(process_diff.gateway_changes)
        impact_areas.extend(gateway_impact['areas'])
        test_recommendations.extend(gateway_impact['recommendations'])
        regression_scope.extend(gateway_impact['regression'])
        
        # Calculate overall risk
        risk_level = self._calculate_risk_level(impact_areas, process_diff)
        
        # Generate change summary
        summary = self._generate_change_summary(process_diff)
        
        # Add migration notes
        migration_notes = self._generate_migration_notes(process_diff)
        
        assessment = ImpactAssessment(
            change_summary=summary,
            overall_risk_level=risk_level,
            impact_areas=impact_areas,
            test_recommendations=list(set(test_recommendations)),  # Remove duplicates
            regression_scope=list(set(regression_scope)),
            migration_notes=migration_notes
        )
        
        logger.info(f"Impact analysis complete: Risk={risk_level}, Areas={len(impact_areas)}")
        
        return assessment
    
    def _no_changes_assessment(self) -> ImpactAssessment:
        """Return assessment for no changes"""
        return ImpactAssessment(
            change_summary="No changes detected in BPMN process",
            overall_risk_level="low",
            test_recommendations=["Baseline testing recommended"],
            regression_scope=["Standard smoke test suite"]
        )
    
    def _analyze_task_impact(self, task_changes: List[TaskChange]) -> Dict[str, List]:
        """Analyze impact of task changes"""
        areas = []
        recommendations = []
        regression = []
        
        for change in task_changes:
            if change.change_type == 'added':
                areas.append(ImpactArea(
                    area='test',
                    description=f"New task '{change.task_name}' requires new test cases",
                    severity='medium',
                    affected_components=[change.task_id]
                ))
                areas.append(ImpactArea(
                    area='ui',
                    description=f"New UI form needed for '{change.task_name}'",
                    severity='medium',
                    affected_components=[change.task_id]
                ))
                recommendations.append(
                    f"Create comprehensive test scenarios for new task: {change.task_name}"
                )
                regression.append(f"Integration test for {change.task_name}")
            
            elif change.change_type == 'removed':
                areas.append(ImpactArea(
                    area='test',
                    description=f"Task '{change.task_name}' removed - existing tests need update",
                    severity='high',
                    affected_components=[change.task_id]
                ))
                areas.append(ImpactArea(
                    area='data',
                    description=f"Data cleanup may be needed for removed task",
                    severity='medium',
                    affected_components=[change.task_id]
                ))
                recommendations.append(
                    f"Remove or update tests for deleted task: {change.task_name}"
                )
                regression.append("Full regression on remaining workflow")
            
            elif change.change_type == 'modified':
                severity = 'high' if len(change.modifications) > 2 else 'medium'
                areas.append(ImpactArea(
                    area='test',
                    description=f"Task '{change.task_name}' modified - test cases need review",
                    severity=severity,
                    affected_components=[change.task_id]
                ))
                
                # Check specific modifications
                for mod in change.modifications:
                    if 'Form key' in mod:
                        areas.append(ImpactArea(
                            area='ui',
                            description=f"Form changed for '{change.task_name}'",
                            severity='high',
                            affected_components=[change.task_id]
                        ))
                    if 'flow' in mod.lower():
                        areas.append(ImpactArea(
                            area='integration',
                            description=f"Flow logic changed for '{change.task_name}'",
                            severity='high',
                            affected_components=[change.task_id]
                        ))
                
                recommendations.append(
                    f"Update test scenarios for modified task: {change.task_name}"
                )
                regression.append(f"Regression test for {change.task_name} and dependencies")
        
        return {
            'areas': areas,
            'recommendations': recommendations,
            'regression': regression
        }
    
    def _analyze_flow_impact(self, flow_changes: List[FlowChange]) -> Dict[str, List]:
        """Analyze impact of flow changes"""
        areas = []
        recommendations = []
        regression = []
        
        for change in flow_changes:
            if change.change_type in ['added', 'removed', 'rerouted']:
                areas.append(ImpactArea(
                    area='test',
                    description=f"Flow {change.change_type}: {change.description}",
                    severity='high',
                    affected_components=[change.flow_id, change.source, change.target]
                ))
                areas.append(ImpactArea(
                    area='integration',
                    description=f"Integration path changed between {change.source} and {change.target}",
                    severity='high',
                    affected_components=[change.source, change.target]
                ))
                
                recommendations.append(
                    f"Test all paths affected by flow change: {change.source} -> {change.target}"
                )
                regression.append("Full workflow integration test")
            
            elif change.change_type == 'modified':
                areas.append(ImpactArea(
                    area='test',
                    description=f"Flow condition modified - conditional testing required",
                    severity='medium',
                    affected_components=[change.flow_id]
                ))
                recommendations.append(
                    f"Test conditional logic for flow: {change.flow_id}"
                )
        
        return {
            'areas': areas,
            'recommendations': recommendations,
            'regression': regression
        }
    
    def _analyze_gateway_impact(self, gateway_changes: List[GatewayChange]) -> Dict[str, List]:
        """Analyze impact of gateway changes"""
        areas = []
        recommendations = []
        regression = []
        
        for change in gateway_changes:
            severity = 'critical' if change.change_type in ['added', 'removed'] else 'high'
            
            areas.append(ImpactArea(
                area='test',
                description=f"Gateway {change.change_type}: {change.gateway_name} ({change.gateway_type})",
                severity=severity,
                affected_components=[change.gateway_id]
            ))
            
            if change.change_type == 'modified':
                areas.append(ImpactArea(
                    area='integration',
                    description=f"Gateway logic modified - all branches need testing",
                    severity='high',
                    affected_components=[change.gateway_id]
                ))
            
            recommendations.append(
                f"Test all branches of {change.gateway_type} gateway: {change.gateway_name}"
            )
            regression.append("Full decision path testing")
        
        return {
            'areas': areas,
            'recommendations': recommendations,
            'regression': regression
        }
    
    def _calculate_risk_level(
        self, 
        impact_areas: List[ImpactArea],
        process_diff: ProcessDiff
    ) -> str:
        """Calculate overall risk level"""
        # Count severity levels
        critical_count = sum(1 for ia in impact_areas if ia.severity == 'critical')
        high_count = sum(1 for ia in impact_areas if ia.severity == 'high')
        
        # Check number of changes
        total_changes = process_diff.summary.get('total_changes', 0)
        
        if critical_count > 0 or (high_count > 3 and total_changes > 5):
            return 'critical'
        elif high_count > 0 or total_changes > 3:
            return 'high'
        elif total_changes > 1:
            return 'medium'
        else:
            return 'low'
    
    def _generate_change_summary(self, process_diff: ProcessDiff) -> str:
        """Generate human-readable change summary"""
        summary_parts = []
        
        s = process_diff.summary
        if s.get('tasks_added', 0) > 0:
            summary_parts.append(f"{s['tasks_added']} task(s) added")
        if s.get('tasks_removed', 0) > 0:
            summary_parts.append(f"{s['tasks_removed']} task(s) removed")
        if s.get('tasks_modified', 0) > 0:
            summary_parts.append(f"{s['tasks_modified']} task(s) modified")
        if s.get('flows_added', 0) + s.get('flows_removed', 0) + s.get('flows_modified', 0) > 0:
            flow_total = s.get('flows_added', 0) + s.get('flows_removed', 0) + s.get('flows_modified', 0)
            summary_parts.append(f"{flow_total} flow(s) changed")
        if s.get('gateways_added', 0) + s.get('gateways_removed', 0) + s.get('gateways_modified', 0) > 0:
            gw_total = s.get('gateways_added', 0) + s.get('gateways_removed', 0) + s.get('gateways_modified', 0)
            summary_parts.append(f"{gw_total} gateway(s) changed")
        
        if not summary_parts:
            return "No significant changes detected"
        
        return "Process changes: " + ", ".join(summary_parts)
    
    def _generate_migration_notes(self, process_diff: ProcessDiff) -> List[str]:
        """Generate migration and deployment notes"""
        notes = []
        
        if process_diff.summary.get('tasks_removed', 0) > 0:
            notes.append("Data migration may be required for removed tasks")
            notes.append("Check for orphaned process instances")
        
        if process_diff.summary.get('flows_modified', 0) > 0:
            notes.append("Process instances in-flight may be affected")
            notes.append("Consider phased rollout or process versioning")
        
        if process_diff.summary.get('gateways_modified', 0) > 0:
            notes.append("Critical: Gateway logic changed - verify all decision paths")
        
        return notes


"""Analyzers package initialization"""
from .bpmn_diff_analyzer import BPMNDiffAnalyzer, ProcessDiff, TaskChange, FlowChange, GatewayChange
from .impact_analyzer import ImpactAnalyzer, ImpactAssessment, ImpactArea

__all__ = [
    'BPMNDiffAnalyzer', 'ProcessDiff', 'TaskChange', 'FlowChange', 'GatewayChange',
    'ImpactAnalyzer', 'ImpactAssessment', 'ImpactArea'
]
