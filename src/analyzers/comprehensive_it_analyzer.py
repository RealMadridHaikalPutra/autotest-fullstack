"""
Comprehensive IT Impact Analyzer Module
Implements the complete MVP specification for IT Impact Analysis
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

class ComprehensiveITImpactAnalyzer:
    """Comprehensive IT Impact Analyzer following MVP specifications"""
    
    def analyze_comprehensive_it_impact(
        self,
        process_diff: ProcessDiff,
        before_process: Optional[Any] = None,
        after_process: Optional[Any] = None,
        schemas_before: Optional[Dict[str, Any]] = None,
        schemas_after: Optional[Dict[str, Any]] = None,
        events_before: Optional[Dict[str, Any]] = None,
        events_after: Optional[Dict[str, Any]] = None,
        handlers: Optional[Dict[str, str]] = None,
        user_prompt: str = ""
    ) -> ComprehensiveITImpactAssessment:
        """
        Comprehensive IT Impact Analysis following MVP specifications
        
        Analyzes:
        1. Component Impact Mapping (Direct vs Indirect)
        2. Technical Impact Categories (5 categories)
        3. Risk Identification (specific, not abstract)
        4. Mitigation Strategy (every risk must have mitigation)
        5. Verification & Validation (Post-Deploy checklist)
        6. Confidence Level (with reasoning)
        """
        logger.info("Starting comprehensive IT impact analysis")
        
        assessment = ComprehensiveITImpactAssessment()
        
        # 1. Component Impact Mapping
        assessment.component_impacts = self._analyze_component_impacts(
            process_diff, before_process, after_process, schemas_before, 
            schemas_after, events_before, events_after, handlers
        )
        
        # 2. Technical Impact Categories
        assessment.technical_impacts = self._analyze_technical_categories(
            process_diff, schemas_before, schemas_after, events_before, 
            events_after, handlers
        )
        
        # 3. Risk Identification
        assessment.identified_risks = self._identify_technical_risks(
            assessment.component_impacts, assessment.technical_impacts
        )
        
        # 4. Mitigation Strategy (every risk must have mitigation)
        assessment.mitigation_strategies = self._generate_mitigation_strategies(
            assessment.identified_risks
        )
        
        # 5. Verification & Validation (Post-Deploy)
        assessment.post_deploy_checks = self._generate_post_deploy_checks(
            assessment.component_impacts, assessment.technical_impacts, 
            assessment.identified_risks
        )
        
        # 6. Confidence Level
        assessment.confidence_assessment = self._assess_confidence_level(
            before_process, after_process, schemas_before, schemas_after, 
            events_before, events_after, handlers
        )
        
        # Generate summary
        assessment.change_summary = self._generate_comprehensive_summary(
            process_diff, assessment
        )
        
        # Calculate overall risk
        assessment.overall_risk_level = self._calculate_overall_risk(
            assessment.identified_risks, assessment.technical_impacts
        )
        
        # Assess deployment readiness
        assessment.readiness_for_deployment = self._assess_deployment_readiness(
            assessment.identified_risks, assessment.confidence_assessment
        )
        
        logger.info(f"Comprehensive IT analysis complete: Risk={assessment.overall_risk_level}, "
                   f"Components={len(assessment.component_impacts)}, "
                   f"Risks={len(assessment.identified_risks)}, "
                   f"Confidence={assessment.confidence_assessment.level if assessment.confidence_assessment else 'unknown'}"
        )
        
        return assessment
    
    def _analyze_component_impacts(
        self, process_diff, before_process, after_process, schemas_before, 
        schemas_after, events_before, events_after, handlers
    ) -> List[ComponentImpact]:
        """Analyze component impacts with direct vs indirect classification"""
        impacts = []
        
        # Backend Service Impact
        if process_diff.has_changes or schemas_before != schemas_after:
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['BACKEND_SERVICE'],
                component_name="Form Processing Service",
                impact_type="direct" if process_diff.has_changes else "indirect",
                description="Backend service handling form submissions and process execution",
                severity=self._determine_severity_basic(process_diff, schemas_before, schemas_after)
            ))
        
        # Database Schema Impact
        if schemas_before != schemas_after:
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['DATABASE_SCHEMA'],
                component_name="Process Data Schema",
                impact_type="direct",
                description="Database schema changes affecting data structure and validation",
                severity="high" if self._has_breaking_schema_changes(schemas_before, schemas_after) else "medium"
            ))
        
        # Workflow BPMN Impact
        if process_diff.has_changes:
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['WORKFLOW_BPMN'],
                component_name="Process Definition",
                impact_type="direct",
                description="BPMN workflow changes affecting process execution flow",
                severity=self._assess_bpmn_impact_severity(process_diff)
            ))
        
        # API Consumer Impact
        if self._has_api_contract_changes(events_before, events_after, handlers):
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['API_CONSUMER'],
                component_name="External API Integrations",
                impact_type="indirect",
                description="API consumers may be affected by contract changes",
                severity="medium"
            ))
        
        # Background Job Impact
        if handlers and self._has_async_processing_changes(handlers, process_diff):
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['BACKGROUND_JOB'],
                component_name="Async Process Handlers",
                impact_type="indirect",
                description="Background jobs processing related data or events",
                severity="medium"
            ))
        
        # Platform Impact
        if self._has_platform_integration_changes(events_before, events_after, handlers):
            impacts.append(ComponentImpact(
                component_type=COMPONENT_TYPES['PLATFORM'],
                component_name="Integrated Platforms",
                impact_type="indirect",
                description="Platform integrations (Inventree, Big Capital) may be affected",
                severity="low"
            ))
        
        return impacts
        
    def _analyze_technical_categories(
        self, process_diff, schemas_before, schemas_after, 
        events_before, events_after, handlers
    ) -> List[TechnicalImpact]:
        """Analyze technical impacts across 5 mandatory categories"""
        impacts = []
        
        # 1. Application Logic Impact
        if process_diff.has_changes:
            logic_changes = []
            if process_diff.task_changes:
                logic_changes.extend([f"Task change: {tc.task_name}" for tc in process_diff.task_changes if hasattr(tc, 'task_name')])
            if process_diff.gateway_changes:
                logic_changes.extend([f"Gateway change: {gc.gateway_id}" for gc in process_diff.gateway_changes if hasattr(gc, 'gateway_id')])
                
            impacts.append(TechnicalImpact(
                category=TECHNICAL_CATEGORIES['APPLICATION_LOGIC'],
                title="Process Flow Logic Changes",
                description="Changes to business process logic affecting execution flow and decision points",
                severity=self._assess_logic_impact_severity(process_diff),
                affected_areas=["Process execution", "Decision gateways", "Task sequencing"],
                specific_changes=logic_changes
            ))
        
        # 2. Data Impact
        if schemas_before != schemas_after:
            data_changes = self._analyze_schema_differences(schemas_before, schemas_after)
            impacts.append(TechnicalImpact(
                category=TECHNICAL_CATEGORIES['DATA'],
                title="Data Structure and Validation Changes",
                description="Changes to data schema affecting validation, storage, and processing",
                severity="high" if self._has_breaking_schema_changes(schemas_before, schemas_after) else "medium",
                affected_areas=["Data validation", "Storage structure", "Form processing"],
                specific_changes=data_changes
            ))
        
        # 3. Transaction & Consistency Impact
        if self._has_transaction_boundary_changes(process_diff, schemas_before, schemas_after):
            impacts.append(TechnicalImpact(
                category=TECHNICAL_CATEGORIES['TRANSACTION_CONSISTENCY'],
                title="Transaction Boundary and Consistency Changes",
                description="Changes affecting transaction boundaries and data consistency guarantees",
                severity="high",
                affected_areas=["Data consistency", "Transaction rollback", "Atomic operations"],
                specific_changes=["Transaction boundary modifications", "Consistency guarantee changes"]
            ))
        
        # 4. Integration & Contract Impact
        if self._has_integration_changes(events_before, events_after, handlers):
            integration_changes = self._analyze_integration_differences(events_before, events_after, handlers)
            impacts.append(TechnicalImpact(
                category=TECHNICAL_CATEGORIES['INTEGRATION_CONTRACT'],
                title="API and Integration Contract Changes",
                description="Changes to API contracts and external integration points",
                severity="high" if self._has_breaking_contract_changes(events_before, events_after) else "medium",
                affected_areas=["API contracts", "External integrations", "Message formats"],
                specific_changes=integration_changes
            ))
        
        # 5. Performance & Resource Impact
        performance_impact = self._analyze_performance_impact(process_diff, schemas_before, schemas_after, handlers)
        if performance_impact:
            impacts.append(TechnicalImpact(
                category=TECHNICAL_CATEGORIES['PERFORMANCE_RESOURCE'],
                title="Performance and Resource Usage Impact",
                description="Changes affecting system performance, resource usage, and scalability",
                severity=performance_impact['severity'],
                affected_areas=performance_impact['areas'],
                specific_changes=performance_impact['changes']
            ))
        
        return impacts
    
    def _identify_technical_risks(
        self, component_impacts: List[ComponentImpact], 
        technical_impacts: List[TechnicalImpact]
    ) -> List[ITRisk]:
        """Identify specific technical risks (not abstract)"""
        risks = []
        
        # Risk from high-impact components
        high_impact_components = [ci for ci in component_impacts if ci.severity in ['high', 'critical']]
        if high_impact_components:
            risks.append(ITRisk(
                title="Critical Component Modification Risk",
                description="High-severity changes to critical system components may cause instability",
                trigger="Deployment of changes to backend services or database schema",
                technical_impact="System downtime, data corruption, or service unavailability",
                severity="high",
                probability="medium"
            ))
        
        # Risk from data schema changes
        data_impacts = [ti for ti in technical_impacts if ti.category == TECHNICAL_CATEGORIES['DATA'] and ti.severity in ['high', 'critical']]
        if data_impacts:
            risks.append(ITRisk(
                title="Data Schema Compatibility Risk",
                description="Breaking changes to data schema may cause data loss or application errors",
                trigger="Deployment with incompatible schema changes",
                technical_impact="Data validation failures, form submission errors, data corruption",
                severity="critical",
                probability="high"
            ))
        
        # Risk from transaction boundary changes
        transaction_impacts = [ti for ti in technical_impacts if ti.category == TECHNICAL_CATEGORIES['TRANSACTION_CONSISTENCY']]
        if transaction_impacts:
            risks.append(ITRisk(
                title="Data Consistency Violation Risk",
                description="Changes to transaction boundaries may create data inconsistency",
                trigger="Concurrent operations during deployment or process execution",
                technical_impact="Partial data updates, orphaned records, referential integrity violations",
                severity="high",
                probability="medium"
            ))
        
        # Risk from integration changes
        integration_impacts = [ti for ti in technical_impacts if ti.category == TECHNICAL_CATEGORIES['INTEGRATION_CONTRACT']]
        if integration_impacts:
            risks.append(ITRisk(
                title="Integration Contract Breach Risk",
                description="API contract changes may break external system integrations",
                trigger="External systems calling modified API endpoints",
                technical_impact="Integration failures, timeout errors, data sync issues",
                severity="high",
                probability="high"
            ))
        
        return risks
    
    def _generate_mitigation_strategies(
        self, risks: List[ITRisk]
    ) -> List[MitigationStrategy]:
        """Generate mitigation strategy for each risk (mandatory)"""
        strategies = []
        
        for risk in risks:
            if "schema" in risk.title.lower() or "data" in risk.title.lower():
                strategies.append(MitigationStrategy(
                    risk_title=risk.title,
                    strategy_type="data_migration",
                    description=f"Data migration and backup strategy for {risk.title}",
                    implementation_steps=[
                        "Create full database backup before deployment",
                        "Run schema migration scripts in staging environment",
                        "Implement backward-compatible data transformations",
                        "Prepare rollback migration scripts"
                    ],
                    validation_criteria="Migration completes without errors and data integrity verified"
                ))
            
            elif "integration" in risk.title.lower() or "api" in risk.title.lower():
                strategies.append(MitigationStrategy(
                    risk_title=risk.title,
                    strategy_type="pre_deploy_check",
                    description=f"Pre-deployment integration validation for {risk.title}",
                    implementation_steps=[
                        "Run comprehensive integration test suite",
                        "Validate API contract compatibility",
                        "Test with external system stakeholders",
                        "Prepare API versioning fallback"
                    ],
                    validation_criteria="All integration tests pass and external systems confirmed"
                ))
            
            elif "component" in risk.title.lower():
                strategies.append(MitigationStrategy(
                    risk_title=risk.title,
                    strategy_type="rollback_plan",
                    description=f"Rollback plan for {risk.title}",
                    implementation_steps=[
                        "Prepare component rollback procedures",
                        "Create service health check endpoints",
                        "Implement blue-green deployment strategy",
                        "Test rollback procedure in staging"
                    ],
                    validation_criteria="Rollback procedure tested and confirmed functional"
                ))
            
            else:
                # Generic guard clause strategy
                strategies.append(MitigationStrategy(
                    risk_title=risk.title,
                    strategy_type="guard_clause",
                    description=f"Guard clause implementation for {risk.title}",
                    implementation_steps=[
                        "Implement fallback logic for error scenarios",
                        "Add comprehensive error handling",
                        "Create monitoring alerts for failures",
                        "Test error scenarios thoroughly"
                    ],
                    validation_criteria="Guard clauses tested and error handling verified"
                ))
        
        return strategies
    
    def _generate_post_deploy_checks(
        self, component_impacts: List[ComponentImpact],
        technical_impacts: List[TechnicalImpact],
        risks: List[ITRisk]
    ) -> List[PostDeployCheck]:
        """Generate actionable post-deployment checks"""
        checks = []
        
        # Log monitoring check
        checks.append(PostDeployCheck(
            check_type="log_monitoring",
            title="System Error Log Monitoring",
            description="Monitor application logs for errors and exceptions post-deployment",
            action_required="Check application logs for ERROR and FATAL level entries in last 30 minutes",
            success_criteria="No new ERROR/FATAL entries related to deployed changes",
            failure_response="Investigate errors and consider rollback if critical"
        ))
        
        # Database check for data impacts
        if any(ti.category == TECHNICAL_CATEGORIES['DATA'] for ti in technical_impacts):
            checks.append(PostDeployCheck(
                check_type="data_query",
                title="Data Integrity Validation",
                description="Verify data integrity after schema changes",
                action_required="Run data validation queries to check record counts and constraints",
                success_criteria="All data validation queries return expected results",
                failure_response="Execute data recovery procedures and rollback if necessary"
            ))
        
        # API endpoint check for integration impacts
        if any(ti.category == TECHNICAL_CATEGORIES['INTEGRATION_CONTRACT'] for ti in technical_impacts):
            checks.append(PostDeployCheck(
                check_type="endpoint_check",
                title="API Endpoint Availability",
                description="Verify all API endpoints are responding correctly",
                action_required="Test key API endpoints with sample requests",
                success_criteria="All tested endpoints return expected responses within SLA",
                failure_response="Check service status and restart services if needed"
            ))
        
        # Performance monitoring
        if any(ti.category == TECHNICAL_CATEGORIES['PERFORMANCE_RESOURCE'] for ti in technical_impacts):
            checks.append(PostDeployCheck(
                check_type="metric_validation",
                title="Performance Metrics Monitoring",
                description="Monitor system performance metrics after deployment",
                action_required="Check response times, throughput, and resource usage metrics",
                success_criteria="Performance metrics within acceptable ranges compared to baseline",
                failure_response="Investigate performance degradation and scale resources if needed"
            ))
        
        return checks
    
    def _assess_confidence_level(
        self, before_process, after_process, schemas_before, schemas_after,
        events_before, events_after, handlers
    ) -> ConfidenceAssessment:
        """Assess confidence level of analysis"""
        limitations = []
        assumptions = []
        missing_info = []
        
        # Assess data availability
        if not handlers:
            limitations.append("Handler.js files not available for analysis")
            missing_info.append("Backend processing logic details")
        
        if not after_process:
            limitations.append("Only single BPMN version available")
            assumptions.append("No process flow changes occurred")
        
        if not schemas_after:
            limitations.append("Target schema not available")
            missing_info.append("Schema migration requirements")
        
        if not events_before or not events_after:
            limitations.append("Event configuration comparison limited")
            missing_info.append("Complete event flow analysis")
        
        # Determine confidence level
        if len(limitations) == 0:
            level = "high"
            reason = "Complete data set available for comprehensive analysis"
        elif len(limitations) <= 2:
            level = "medium"
            reason = f"Analysis based on available data with {len(limitations)} minor limitations"
        else:
            level = "low"
            reason = f"Limited analysis due to {len(limitations)} significant data gaps"
        
        return ConfidenceAssessment(
            level=level,
            reason=reason,
            limitations=limitations,
            assumptions=assumptions,
            missing_information=missing_info
        )
    
    # Helper methods
    def _determine_severity_basic(self, process_diff, schemas_before, schemas_after) -> str:
        """Basic severity determination"""
        if schemas_before != schemas_after and self._has_breaking_schema_changes(schemas_before, schemas_after):
            return "critical"
        elif schemas_before != schemas_after:
            return "high"
        elif process_diff.has_changes:
            return "medium"
        else:
            return "low"
    
    def _has_breaking_schema_changes(self, schemas_before, schemas_after) -> bool:
        """Check if schema changes are breaking"""
        # Simplified check - in real implementation, would analyze field removals, type changes, etc.
        return schemas_before != schemas_after
    
    def _assess_bpmn_impact_severity(self, process_diff) -> str:
        """Assess BPMN impact severity"""
        if hasattr(process_diff, 'summary') and process_diff.summary.get('total_changes', 0) > 5:
            return "high"
        elif process_diff.has_changes:
            return "medium"
        else:
            return "low"
    
    def _has_api_contract_changes(self, events_before, events_after, handlers) -> bool:
        """Check for API contract changes"""
        return events_before != events_after
    
    def _has_async_processing_changes(self, handlers, process_diff) -> bool:
        """Check for async processing changes"""
        return bool(handlers and process_diff.has_changes)
    
    def _has_platform_integration_changes(self, events_before, events_after, handlers) -> bool:
        """Check for platform integration changes"""
        return bool(handlers and events_before != events_after)
    
    def _assess_logic_impact_severity(self, process_diff) -> str:
        """Assess logic impact severity"""
        return "medium" if process_diff.has_changes else "low"
    
    def _analyze_schema_differences(self, schemas_before, schemas_after) -> List[str]:
        """Analyze schema differences"""
        if schemas_before == schemas_after:
            return []
        return ["Schema structure modified", "Field definitions changed"]
    
    def _has_transaction_boundary_changes(self, process_diff, schemas_before, schemas_after) -> bool:
        """Check for transaction boundary changes"""
        return process_diff.has_changes and schemas_before != schemas_after
    
    def _has_integration_changes(self, events_before, events_after, handlers) -> bool:
        """Check for integration changes"""
        return events_before != events_after or bool(handlers)
    
    def _analyze_integration_differences(self, events_before, events_after, handlers) -> List[str]:
        """Analyze integration differences"""
        changes = []
        if events_before != events_after:
            changes.append("Event configuration modified")
        if handlers:
            changes.append("Handler logic available for analysis")
        return changes
    
    def _has_breaking_contract_changes(self, events_before, events_after) -> bool:
        """Check for breaking contract changes"""
        return events_before != events_after
    
    def _analyze_performance_impact(self, process_diff, schemas_before, schemas_after, handlers) -> Optional[Dict[str, Any]]:
        """Analyze performance impact"""
        if not (process_diff.has_changes or schemas_before != schemas_after):
            return None
            
        return {
            'severity': 'medium',
            'areas': ['Query performance', 'Memory usage', 'Processing time'],
            'changes': ['Schema modifications may affect query performance', 'Process changes may impact execution time']
        }
    
    def _generate_comprehensive_summary(
        self, process_diff: ProcessDiff, 
        assessment: ComprehensiveITImpactAssessment
    ) -> str:
        """Generate comprehensive change summary"""
        components = len(assessment.component_impacts)
        risks = len(assessment.identified_risks)
        technical_areas = len(assessment.technical_impacts)
        
        return (f"Comprehensive IT impact analysis identified {components} component impacts, "
                f"{technical_areas} technical impact areas, and {risks} technical risks requiring mitigation")
    
    def _calculate_overall_risk(
        self, risks: List[ITRisk], technical_impacts: List[TechnicalImpact]
    ) -> str:
        """Calculate overall risk level"""
        if any(r.severity == "critical" for r in risks):
            return "critical"
        elif any(r.severity == "high" for r in risks):
            return "high"
        elif any(ti.severity == "high" for ti in technical_impacts):
            return "medium"
        else:
            return "low"
    
    def _assess_deployment_readiness(
        self, risks: List[ITRisk], confidence: Optional[ConfidenceAssessment]
    ) -> bool:
        """Assess if ready for deployment"""
        critical_risks = any(r.severity == "critical" for r in risks)
        low_confidence = confidence and confidence.level == "low"
        return not (critical_risks or low_confidence)