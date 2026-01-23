"""
Impact Analyzer Module
Analyzes impact of BPMN and schema changes on testing and system
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import logging
from .bpmn_diff_analyzer import ProcessDiff, TaskChange, FlowChange, GatewayChange
from ..parsers.bpmn_parser import BPMNProcess

logger = logging.getLogger(__name__)


# Component Types for Impact Mapping
COMPONENT_TYPES = {
    'BACKEND_SERVICE': 'Backend Service',
    'DATABASE_SCHEMA': 'Database / Schema', 
    'WORKFLOW_BPMN': 'Workflow / BPMN',
    'API_CONSUMER': 'API Consumer',
    'BACKGROUND_JOB': 'Background Job / Cron / Worker',
    'PLATFORM': 'Platform (Inventree, Big Capital)'
}

# Technical Impact Categories
TECHNICAL_CATEGORIES = {
    'APPLICATION_LOGIC': 'Application Logic Impact',
    'DATA': 'Data Impact',
    'TRANSACTION_CONSISTENCY': 'Transaction & Consistency Impact',
    'INTEGRATION_CONTRACT': 'Integration & Contract Impact',
    'PERFORMANCE_RESOURCE': 'Performance & Resource Impact'
}

@dataclass
class ComponentImpact:
    """Represents component impact mapping"""
    component_type: str  # From COMPONENT_TYPES
    component_name: str
    impact_type: str  # 'direct' or 'indirect'
    description: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'component_type': self.component_type,
            'component_name': self.component_name,
            'impact_type': self.impact_type,
            'description': self.description,
            'severity': self.severity
        }

@dataclass
class TechnicalImpact:
    """Represents technical impact analysis"""
    category: str  # From TECHNICAL_CATEGORIES
    title: str
    description: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    affected_areas: List[str] = field(default_factory=list)
    specific_changes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'severity': self.severity,
            'affected_areas': self.affected_areas,
            'specific_changes': self.specific_changes
        }

@dataclass
class ITRisk:
    """Represents identified technical risk"""
    title: str
    description: str  # Detailed risk description
    trigger: str  # What triggers this risk
    technical_impact: str  # Technical impact description
    severity: str  # 'low', 'medium', 'high', 'critical'
    probability: str  # 'low', 'medium', 'high'
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'description': self.description,
            'trigger': self.trigger,
            'technical_impact': self.technical_impact,
            'severity': self.severity,
            'probability': self.probability
        }

@dataclass
class MitigationStrategy:
    """Represents mitigation strategy for a risk"""
    risk_title: str  # Links to ITRisk.title
    strategy_type: str  # 'data_migration', 'pre_deploy_check', 'rollback_plan', 'guard_clause'
    description: str
    implementation_steps: List[str] = field(default_factory=list)
    validation_criteria: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'risk_title': self.risk_title,
            'strategy_type': self.strategy_type,
            'description': self.description,
            'implementation_steps': self.implementation_steps,
            'validation_criteria': self.validation_criteria
        }

@dataclass
class PostDeployCheck:
    """Represents post-deployment verification item"""
    check_type: str  # 'log_monitoring', 'metric_validation', 'data_query', 'endpoint_check'
    title: str
    description: str
    action_required: str  # Actionable step
    success_criteria: str
    failure_response: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'check_type': self.check_type,
            'title': self.title,
            'description': self.description,
            'action_required': self.action_required,
            'success_criteria': self.success_criteria,
            'failure_response': self.failure_response
        }

@dataclass
class ConfidenceAssessment:
    """Represents confidence level of the analysis"""
    level: str  # 'low', 'medium', 'high'
    reason: str  # Explanation for confidence level
    limitations: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    missing_information: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'level': self.level,
            'reason': self.reason,
            'limitations': self.limitations,
            'assumptions': self.assumptions,
            'missing_information': self.missing_information
        }

@dataclass
class ComprehensiveITImpactAssessment:
    """Complete IT Impact Assessment following MVP specifications"""
    # 1. Component Impact Mapping
    component_impacts: List[ComponentImpact] = field(default_factory=list)
    
    # 2. Technical Impact Categories
    technical_impacts: List[TechnicalImpact] = field(default_factory=list)
    
    # 3. Risk Identification
    identified_risks: List[ITRisk] = field(default_factory=list)
    
    # 4. Mitigation Strategy
    mitigation_strategies: List[MitigationStrategy] = field(default_factory=list)
    
    # 5. Verification & Validation (Post-Deploy)
    post_deploy_checks: List[PostDeployCheck] = field(default_factory=list)
    
    # 6. Confidence Level
    confidence_assessment: Optional[ConfidenceAssessment] = None
    
    # Summary fields
    change_summary: str = ""
    overall_risk_level: str = "medium"  # 'low', 'medium', 'high', 'critical'
    readiness_for_deployment: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'component_impacts': [ci.to_dict() for ci in self.component_impacts],
            'technical_impacts': [ti.to_dict() for ti in self.technical_impacts],
            'identified_risks': [risk.to_dict() for risk in self.identified_risks],
            'mitigation_strategies': [ms.to_dict() for ms in self.mitigation_strategies],
            'post_deploy_checks': [pdc.to_dict() for pdc in self.post_deploy_checks],
            'confidence_assessment': self.confidence_assessment.to_dict() if self.confidence_assessment else None,
            'change_summary': self.change_summary,
            'overall_risk_level': self.overall_risk_level,
            'readiness_for_deployment': self.readiness_for_deployment
        }


@dataclass
class ImpactArea:
    """Represents a specific area of impact used in legacy and IT-focused analysis"""
    area: str  # e.g. 'test', 'ui', 'integration', 'data', 'system', 'api'
    description: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    affected_components: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'area': self.area,
            'description': self.description,
            'severity': self.severity,
            'affected_components': self.affected_components,
        }

# Keep legacy ImpactAssessment for backward compatibility
@dataclass
class ImpactAssessment:
    """Legacy impact assessment - kept for backward compatibility"""
    change_summary: str
    overall_risk_level: str
    impact_areas: List[Dict[str, Any]] = field(default_factory=list)
    test_recommendations: List[str] = field(default_factory=list)
    regression_scope: List[str] = field(default_factory=list)
    migration_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'change_summary': self.change_summary,
            'overall_risk_level': self.overall_risk_level,
            'impact_areas': self.impact_areas,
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
    
    def analyze_it_impact(
        self,
        process_diff: ProcessDiff,
        before_process: Optional[Any] = None,
        after_process: Optional[Any] = None,
        schemas_before: Optional[Dict[str, Any]] = None,
        schemas_after: Optional[Dict[str, Any]] = None,
        events_before: Optional[Dict[str, Any]] = None,
        events_after: Optional[Dict[str, Any]] = None,
        handlers: Optional[Dict[str, str]] = None
    ) -> ImpactAssessment:
        """
        IT-focused impact analysis using AI:
        - Considers BPMN diff (tasks/flows/gateways)
        - Compares schema (fields/required) before vs after
        - Scans event configs for message/signal/API calls
        - Scans handler.js contents for references to other processes/APIs
        Returns ImpactAssessment with only IT-related areas (integration, api, data, system).
        """
        logger.info("Starting IT-focused impact analysis")

        impact_areas: List[ImpactArea] = []
        recommendations: List[str] = []
        regression: List[str] = []
        migration_notes: List[str] = []

        # Quick exit if nothing to compare
        if not process_diff.has_changes and not any([schemas_before, schemas_after, events_before, events_after, handlers]):
            return self._no_changes_assessment()

        # 1) Task / Flow / Gateway impacts -> integration/system/data
        for change in process_diff.task_changes:
            if change.change_type == 'added':
                impact_areas.append(ImpactArea(
                    area='integration',
                    description=f"New task '{change.task_name}' may require new APIs/integration",
                    severity='medium',
                    affected_components=[change.task_id]
                ))
                recommendations.append(f"Add integration tests and update API contracts for {change.task_name}")
                regression.append(f"Integration test for {change.task_name}")

            elif change.change_type == 'removed':
                impact_areas.append(ImpactArea(
                    area='data',
                    description=f"Removed task '{change.task_name}' may need data migration/cleanup",
                    severity='high',
                    affected_components=[change.task_id]
                ))
                migration_notes.append(f"Review persistent data and process instances for removed task {change.task_id}")
                recommendations.append(f"Verify data retention/cleanup for {change.task_name}")
                regression.append("Full workflow regression")

            elif change.change_type == 'modified':
                sev = 'high' if len(change.modifications) > 2 else 'medium'
                # Flag integration-affecting modifications
                it_flagged = False
                for mod in change.modifications:
                    m = mod.lower()
                    if any(k in m for k in ['handler', 'delegate', 'service', 'input', 'output', 'camunda', 'api', 'flow']):
                        impact_areas.append(ImpactArea(
                            area='integration',
                            description=f"Integration-affecting modification: {mod}",
                            severity='high',
                            affected_components=[change.task_id]
                        ))
                        recommendations.append(f"Review integration points for {change.task_name}: {mod}")
                        regression.append(f"Integration/regression for {change.task_name}")
                        it_flagged = True
                    elif any(k in m for k in ['form key', 'form_key', 'ui', 'button']):
                        impact_areas.append(ImpactArea(
                            area='api',
                            description=f"UI-related change may require API/schema update: {mod}",
                            severity=sev,
                            affected_components=[change.task_id]
                        ))
                        recommendations.append(f"Verify API/schema compatibility for {change.task_name}")
                        it_flagged = True
                if not it_flagged:
                    impact_areas.append(ImpactArea(
                        area='system',
                        description=f"Task '{change.task_name}' modified (review system impacts): {', '.join(change.modifications)}",
                        severity=sev,
                        affected_components=[change.task_id]
                    ))
                    recommendations.append(f"Review system/infrastructure for {change.task_name}")

        for change in process_diff.flow_changes:
            sev = 'high' if change.change_type in ['added', 'removed', 'rerouted'] else 'medium'
            impact_areas.append(ImpactArea(
                area='integration',
                description=f"Flow {change.change_type}: {change.description}",
                severity=sev,
                affected_components=[change.flow_id, change.source, change.target]
            ))
            recommendations.append(f"Test integration paths for flow {change.flow_id}")
            regression.append("Full workflow integration test")

        for change in process_diff.gateway_changes:
            sev = 'critical' if change.change_type in ['added', 'removed'] else 'high'
            impact_areas.append(ImpactArea(
                area='integration',
                description=f"Gateway {change.change_type}: {change.gateway_name} ({change.gateway_type})",
                severity=sev,
                affected_components=[change.gateway_id]
            ))
            recommendations.append(f"Verify decision path integration for gateway {change.gateway_name}")
            regression.append("Decision path integration tests")

        # 2) Schema comparison -> API / data impacts
        self._compare_schemas_for_it_impact(schemas_before, schemas_after, impact_areas, recommendations, migration_notes)

        # 3) Event comparison -> integration triggers, external endpoints  
        self._scan_events_for_it_impact(events_before, events_after, impact_areas, recommendations, regression)

        # 4) Handlers scan -> look for cross-process signals or external service calls
        self._scan_handlers_for_it_impact(handlers, impact_areas, recommendations, regression)

        # 5) Inspect BPMN events for signal/message (cross-process)
        self._scan_bpmn_events_for_it_impact(before_process, after_process, impact_areas, recommendations, regression, migration_notes)

        # Finalize assessment: compute risk from IT-only areas
        risk_level = self._calculate_risk_level(impact_areas, process_diff)
        summary = self._generate_change_summary(process_diff)

        assessment = ImpactAssessment(
            change_summary=summary,
            overall_risk_level=risk_level,
            impact_areas=impact_areas,
            test_recommendations=list(dict.fromkeys(recommendations)),
            regression_scope=list(dict.fromkeys(regression)),
            migration_notes=migration_notes
        )
        logger.info(f"IT-focused impact analysis complete: Risk={risk_level}, IT areas={len(impact_areas)}")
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

    def analyze_it_impact(
        self,
        process_diff: ProcessDiff,
        before_process: Optional[BPMNProcess] = None,
        after_process: Optional[BPMNProcess] = None,
        schemas_before: Optional[Dict[str, Any]] = None,
        schemas_after: Optional[Dict[str, Any]] = None,
        events_before: Optional[Dict[str, Any]] = None,
        events_after: Optional[Dict[str, Any]] = None,
        handlers: Optional[Dict[str, str]] = None
    ) -> ImpactAssessment:
        """
        IT-focused impact analysis:
        - Considers BPMN diff (tasks/flows/gateways)
        - Compares schema (fields/required) before vs after
        - Scans event configs for message/signal/API calls
        - Scans handler.js contents for references to other processes/APIs
        Returns ImpactAssessment with only IT-related areas (integration, api, data, system).
        """
        logger.info("Starting IT-focused impact analysis")

        impact_areas: List[ImpactArea] = []
        recommendations: List[str] = []
        regression: List[str] = []
        migration_notes: List[str] = []

        # Quick exit
        if not process_diff.has_changes and not any([schemas_before, schemas_after, events_before, events_after, handlers]):
            return self._no_changes_assessment()

        # Task-level analysis
        for change in process_diff.task_changes:
            if change.change_type == 'added':
                impact_areas.append(ImpactArea(
                    area='integration',
                    description=f"New task '{change.task_name}' may require new APIs/integration",
                    severity='medium',
                    affected_components=[change.task_id]
                ))
                recommendations.append(f"Add integration tests and update API contracts for {change.task_name}")
                regression.append(f"Integration test for {change.task_name}")

            elif change.change_type == 'removed':
                impact_areas.append(ImpactArea(
                    area='data',
                    description=f"Removed task '{change.task_name}' may need data migration/cleanup",
                    severity='high',
                    affected_components=[change.task_id]
                ))
                migration_notes.append(f"Review persistent data and process instances for removed task {change.task_id}")
                recommendations.append(f"Verify data retention/cleanup for {change.task_name}")
                regression.append("Full workflow regression")

            elif change.change_type == 'modified':
                sev = 'high' if len(change.modifications) > 2 else 'medium'
                it_flagged = False
                for mod in change.modifications:
                    m = mod.lower()
                    if any(k in m for k in ['handler', 'delegate', 'service', 'input', 'output', 'camunda', 'api', 'flow']):
                        impact_areas.append(ImpactArea(
                            area='integration',
                            description=f"Integration-affecting modification: {mod}",
                            severity='high',
                            affected_components=[change.task_id]
                        ))
                        recommendations.append(f"Review integration points for {change.task_name}: {mod}")
                        regression.append(f"Integration/regression for {change.task_name}")
                        it_flagged = True
                    else:
                        impact_areas.append(ImpactArea(
                            area='system',
                            description=f"Task modified (review system impacts): {mod}",
                            severity=sev,
                            affected_components=[change.task_id]
                        ))
                        recommendations.append(f"Review system/infrastructure for {change.task_name}: {mod}")

        # Flow-level impacts
        for change in process_diff.flow_changes:
            sev = 'high' if change.change_type in ['added', 'removed', 'rerouted'] else 'medium'
            impact_areas.append(ImpactArea(
                area='integration',
                description=f"Flow {change.change_type}: {change.description}",
                severity=sev,
                affected_components=[change.flow_id, change.source, change.target]
            ))
            recommendations.append(f"Test integration paths for flow {change.flow_id}")
            regression.append("Full workflow integration test")

        # Gateway-level impacts
        for change in process_diff.gateway_changes:
            sev = 'critical' if change.change_type in ['added', 'removed'] else 'high'
            impact_areas.append(ImpactArea(
                area='integration',
                description=f"Gateway {change.change_type}: {change.gateway_name} ({change.gateway_type})",
                severity=sev,
                affected_components=[change.gateway_id]
            ))
            recommendations.append(f"Verify decision path integration for gateway {change.gateway_name}")
            regression.append("Decision path integration tests")

        # Schema comparison helper
        def _compare_schemas(sb, sa):
            if not sb or not sa:
                return
            def to_field_map(s):
                fields = {}
                if isinstance(s, dict):
                    for k, v in s.items():
                        try:
                            comps = v.fields if hasattr(v, 'fields') else v.get('fields', [])
                        except Exception:
                            comps = []
                        fields[k] = {f.key for f in comps}
                else:
                    try:
                        comps = s.fields if hasattr(s, 'fields') else s.get('fields', [])
                    except Exception:
                        comps = []
                    fields['single'] = {f.key for f in comps}
                return fields

            before_map = to_field_map(sb)
            after_map = to_field_map(sa)
            for task_id in set(before_map.keys()) | set(after_map.keys()):
                b_fields = before_map.get(task_id, set())
                a_fields = after_map.get(task_id, set())
                added = a_fields - b_fields
                removed = b_fields - a_fields
                if added:
                    impact_areas.append(ImpactArea(
                        area='api',
                        description=f"Schema fields added for '{task_id}': {sorted(list(added))}",
                        severity='medium',
                        affected_components=[task_id]
                    ))
                    recommendations.append(f"Verify API contracts and DB mappings for added fields in {task_id}")
                if removed:
                    impact_areas.append(ImpactArea(
                        area='data',
                        description=f"Schema fields removed for '{task_id}': {sorted(list(removed))}",
                        severity='high',
                        affected_components=[task_id]
                    ))
                    migration_notes.append(f"Plan data migration for removed fields in {task_id}")
                    recommendations.append(f"Check backward compatibility for {task_id}")

        _compare_schemas(schemas_before, schemas_after)

        # Event scan helper
        def _scan_events(ev_map_before, ev_map_after):
            def inspect_event_obj(ev):
                issues = []
                if not ev:
                    return issues
                try:
                    on_sub = ev.on_submit_events if hasattr(ev, 'on_submit_events') else ev.get('on_submit_events', ev.get('onSubmit', []))
                    for s in on_sub or []:
                        endpoint = getattr(s, 'endpoint', None) if hasattr(s, 'endpoint') else s.get('endpoint')
                        if endpoint:
                            issues.append(('api', endpoint))
                    on_r = ev.on_render_events if hasattr(ev, 'on_render_events') else ev.get('on_render_events', ev.get('onRender', []))
                    for r in on_r or []:
                        src = getattr(r, 'source_type', None) if hasattr(r, 'source_type') else r.get('sourceType')
                        if src and src.lower() == 'api':
                            key = getattr(r, 'source_key', None) if hasattr(r, 'source_key') else r.get('sourceKey')
                            issues.append(('api', key or 'unknown'))
                except Exception:
                    pass
                return issues

            keys = set((ev_map_before or {}).keys()) | set((ev_map_after or {}).keys())
            for k in keys:
                evb = (ev_map_before or {}).get(k)
                eva = (ev_map_after or {}).get(k)
                for ev_obj in (evb, eva):
                    for typ, detail in inspect_event_obj(ev_obj):
                        impact_areas.append(ImpactArea(
                            area='api',
                            description=f"Event config for '{k}' interacts with API/endpoint: {detail}",
                            severity='high',
                            affected_components=[k]
                        ))
                        recommendations.append(f"Verify event-driven API interactions for {k}: {detail}")
                        regression.append("Integration tests for event-driven flows")

        _scan_events(events_before, events_after)

        # Handlers scan
        if handlers:
            for h_id, content in handlers.items():
                text = (content or '').lower()
                if any(tok in text for tok in ['signal(', 'signal ', 'send(', 'message ', 'emit(', 'publish(', 'post(', 'axios.', 'fetch(', 'http://', 'https://']):
                    impact_areas.append(ImpactArea(
                        area='integration',
                        description=f"Handler '{h_id}' contains calls/signals that may trigger other processes or external services",
                        severity='high',
                        affected_components=[h_id]
                    ))
                    recommendations.append(f"Review handler '{h_id}' for side-effects and external calls")
                    regression.append("Integration tests covering handler side-effects")

                proc_refs = set()
                for line in text.splitlines():
                    if '.' in line and 'function' not in line:
                        tokens = [t.strip(' ;(),') for t in line.split() if '.' in t]
                        for t in tokens:
                            if len(t) < 80 and any(ch.isalpha() for ch in t):
                                proc_refs.add(t)
                if proc_refs:
                    impact_areas.append(ImpactArea(
                        area='integration',
                        description=f"Handler '{h_id}' references possible external process keys: {sorted(list(proc_refs))}",
                        severity='medium',
                        affected_components=[h_id]
                    ))
                    recommendations.append(f"Confirm referenced processes/services in handler '{h_id}'")

        # Inspect BPMN events for signals/messages
        for proc in (before_process, after_process):
            if not proc:
                continue
            for ev in getattr(proc, 'events', []) or []:
                ev_def = getattr(ev, 'event_definition', '') or ''
                if ev_def and ('signal' in ev_def.lower() or 'message' in ev_def.lower()):
                    impact_areas.append(ImpactArea(
                        area='integration',
                        description=f"BPMN event '{ev.id}' ('{ev.name}') may trigger other processes via {ev_def}",
                        severity='high',
                        affected_components=[ev.id]
                    ))
                    recommendations.append("Verify recipients and side-effects of signal/message events")
                    regression.append("Integration tests covering sender & receiver processes")
                    migration_notes.append("Confirm versioning and in-flight instance handling for event-driven changes")

        risk_level = self._calculate_risk_level(impact_areas, process_diff)
        summary = self._generate_change_summary(process_diff)

        assessment = ImpactAssessment(
            change_summary=summary,
            overall_risk_level=risk_level,
            impact_areas=impact_areas,
            test_recommendations=list(dict.fromkeys(recommendations)),
            regression_scope=list(dict.fromkeys(regression)),
            migration_notes=migration_notes
        )
        logger.info(f"IT-focused impact analysis complete: Risk={risk_level}, IT areas={len(impact_areas)}")
        return assessment

    def _compare_schemas_for_it_impact(self, schemas_before, schemas_after, impact_areas, recommendations, migration_notes):
        """Compare schemas and add IT-related impacts"""
        if not schemas_before or not schemas_after:
            return
        
        def to_field_map(s):
            fields = {}
            if isinstance(s, dict):
                # multi-task mapping: {task_id: FormSchema}
                for k, v in s.items():
                    try:
                        comps = v.fields if hasattr(v, 'fields') else v.get('fields', [])
                    except Exception:
                        comps = []
                    fields[k] = {f.key if hasattr(f, 'key') else f.get('key', '') for f in comps}
            else:
                try:
                    comps = s.fields if hasattr(s, 'fields') else s.get('fields', [])
                except Exception:
                    comps = []
                fields['single'] = {f.key if hasattr(f, 'key') else f.get('key', '') for f in comps}
            return fields

        before_map = to_field_map(schemas_before)
        after_map = to_field_map(schemas_after)
        for task_id in set(before_map.keys()) | set(after_map.keys()):
            b_fields = before_map.get(task_id, set())
            a_fields = after_map.get(task_id, set())
            added = a_fields - b_fields
            removed = b_fields - a_fields
            if added:
                impact_areas.append(ImpactArea(
                    area='api',
                    description=f"Schema fields added for '{task_id}': {sorted(list(added))}",
                    severity='medium',
                    affected_components=[task_id]
                ))
                recommendations.append(f"Verify API contracts and DB mappings for added fields in {task_id}")
            if removed:
                impact_areas.append(ImpactArea(
                    area='data',
                    description=f"Schema fields removed for '{task_id}': {sorted(list(removed))}",
                    severity='high',
                    affected_components=[task_id]
                ))
                migration_notes.append(f"Plan data migration for removed fields in {task_id}")
                recommendations.append(f"Check backward compatibility for {task_id}")

    def _scan_events_for_it_impact(self, events_before, events_after, impact_areas, recommendations, regression):
        """Scan events for API endpoints and integration points"""
        def inspect_event_obj(ev):
            issues = []
            if not ev:
                return issues
            try:
                on_sub = ev.on_submit_events if hasattr(ev, 'on_submit_events') else ev.get('on_submit_events', ev.get('onSubmit', []))
                for s in on_sub or []:
                    endpoint = getattr(s, 'endpoint', None) if hasattr(s, 'endpoint') else s.get('endpoint')
                    if endpoint:
                        issues.append(('api', endpoint))
                on_r = ev.on_render_events if hasattr(ev, 'on_render_events') else ev.get('on_render_events', ev.get('onRender', []))
                for r in on_r or []:
                    src = getattr(r, 'source_type', None) if hasattr(r, 'source_type') else r.get('sourceType')
                    if src and src.lower() == 'api':
                        key = getattr(r, 'source_key', None) if hasattr(r, 'source_key') else r.get('sourceKey')
                        issues.append(('api', key or 'unknown'))
            except Exception:
                pass
            return issues

        keys = set((events_before or {}).keys()) | set((events_after or {}).keys())
        for k in keys:
            evb = (events_before or {}).get(k)
            eva = (events_after or {}).get(k)
            for ev_obj in (evb, eva):
                for typ, detail in inspect_event_obj(ev_obj):
                    impact_areas.append(ImpactArea(
                        area='api',
                        description=f"Event config for '{k}' interacts with API/endpoint: {detail}",
                        severity='high',
                        affected_components=[k]
                    ))
                    recommendations.append(f"Verify event-driven API interactions for {k}: {detail}")
                    regression.append("Integration tests for event-driven flows")

    def _scan_handlers_for_it_impact(self, handlers, impact_areas, recommendations, regression):
        """Scan handler.js content for cross-process calls and external services"""
        if not handlers:
            return
            
        for h_id, content in handlers.items():
            text = (content or '').lower()
            # heuristics: look for 'signal', 'message', 'emit', 'publish', 'axios', 'fetch', 'http'
            if any(tok in text for tok in ['signal(', 'signal ', 'send(', 'message ', 'emit(', 'publish(', 'post(', 'axios.', 'fetch(', 'http://', 'https://']):
                impact_areas.append(ImpactArea(
                    area='integration',
                    description=f"Handler '{h_id}' contains calls/signals that may trigger other processes or external services",
                    severity='high',
                    affected_components=[h_id]
                ))
                recommendations.append(f"Review handler '{h_id}' for side-effects and external calls")
                regression.append("Integration tests covering handler side-effects")

            # detect mentions of other process keys (simple dot-notation heuristic)
            proc_refs = set()
            for line in text.splitlines():
                if '.' in line and 'function' not in line:
                    tokens = [t.strip(' ;(),') for t in line.split() if '.' in t]
                    for t in tokens:
                        if len(t) < 80 and any(ch.isalpha() for ch in t):
                            proc_refs.add(t)
            if proc_refs:
                impact_areas.append(ImpactArea(
                    area='integration',
                    description=f"Handler '{h_id}' references possible external process keys: {sorted(list(proc_refs))}",
                    severity='medium',
                    affected_components=[h_id]
                ))
                recommendations.append(f"Confirm referenced processes/services in handler '{h_id}'")

    def _scan_bpmn_events_for_it_impact(self, before_process, after_process, impact_areas, recommendations, regression, migration_notes):
        """Scan BPMN events for signals/messages that can trigger other processes"""
        for proc in (before_process, after_process):
            if not proc:
                continue
            for ev in getattr(proc, 'events', []) or []:
                ev_def = getattr(ev, 'event_definition', '') or ''
                if ev_def and ('signal' in ev_def.lower() or 'message' in ev_def.lower()):
                    impact_areas.append(ImpactArea(
                        area='integration',
                        description=f"BPMN event '{ev.id}' ('{ev.name}') may trigger other processes via {ev_def}",
                        severity='high',
                        affected_components=[ev.id]
                    ))
                    recommendations.append("Verify recipients and side effects of signal/message events")
                    regression.append("Integration tests covering sender & receiver processes")
                    migration_notes.append("Confirm versioning and in-flight instance handling for event-driven changes")



