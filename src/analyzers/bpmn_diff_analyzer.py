"""
BPMN Diff Analyzer Module
Compares before and after BPMN processes and detects changes
"""
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
import logging
from ..parsers.bpmn_parser import BPMNProcess, UserTask, Gateway, SequenceFlow, Event

logger = logging.getLogger(__name__)


@dataclass
class TaskChange:
    """Represents a change in a task"""
    change_type: str  # added, removed, modified, unchanged
    task_id: str
    task_name: str
    before_task: Optional[UserTask] = None
    after_task: Optional[UserTask] = None
    modifications: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'change_type': self.change_type,
            'task_id': self.task_id,
            'task_name': self.task_name,
            'modifications': self.modifications,
            'before_task': self.before_task.to_dict() if self.before_task else None,
            'after_task': self.after_task.to_dict() if self.after_task else None
        }


@dataclass
class FlowChange:
    """Represents a change in sequence flow"""
    change_type: str  # added, removed, modified, rerouted
    flow_id: str
    source: str
    target: str
    description: str
    before_flow: Optional[SequenceFlow] = None
    after_flow: Optional[SequenceFlow] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'change_type': self.change_type,
            'flow_id': self.flow_id,
            'source': self.source,
            'target': self.target,
            'description': self.description
        }


@dataclass
class GatewayChange:
    """Represents a change in gateway"""
    change_type: str  # added, removed, modified
    gateway_id: str
    gateway_name: str
    gateway_type: str
    modifications: List[str] = field(default_factory=list)
    before_gateway: Optional[Gateway] = None
    after_gateway: Optional[Gateway] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'change_type': self.change_type,
            'gateway_id': self.gateway_id,
            'gateway_name': self.gateway_name,
            'gateway_type': self.gateway_type,
            'modifications': self.modifications
        }


@dataclass
class ProcessDiff:
    """Complete diff between two BPMN processes"""
    has_changes: bool
    task_changes: List[TaskChange] = field(default_factory=list)
    flow_changes: List[FlowChange] = field(default_factory=list)
    gateway_changes: List[GatewayChange] = field(default_factory=list)
    summary: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'has_changes': self.has_changes,
            'summary': self.summary,
            'task_changes': [tc.to_dict() for tc in self.task_changes],
            'flow_changes': [fc.to_dict() for fc in self.flow_changes],
            'gateway_changes': [gc.to_dict() for gc in self.gateway_changes]
        }


class BPMNDiffAnalyzer:
    """Analyzes differences between two BPMN processes"""
    
    def __init__(self):
        self.before_process: Optional[BPMNProcess] = None
        self.after_process: Optional[BPMNProcess] = None
    
    def compare_processes(
        self, 
        before: BPMNProcess, 
        after: Optional[BPMNProcess] = None
    ) -> ProcessDiff:
        """
        Compare two BPMN processes and detect changes
        
        Args:
            before: Original BPMN process
            after: Modified BPMN process (optional)
            
        Returns:
            ProcessDiff object with all detected changes
        """
        self.before_process = before
        self.after_process = after
        
        # If no after process, return empty diff
        if after is None:
            logger.info("No 'after' process provided, returning empty diff")
            return ProcessDiff(
                has_changes=False,
                summary={'info': 'Single process analysis mode'}
            )
        
        logger.info(
            f"Comparing processes: '{before.name}' vs '{after.name}'"
        )
        
        # Compare all elements
        task_changes = self._compare_tasks()
        flow_changes = self._compare_flows()
        gateway_changes = self._compare_gateways()
        
        # Calculate summary
        summary = self._calculate_summary(task_changes, flow_changes, gateway_changes)
        
        has_changes = (
            len(task_changes) > 0 or 
            len(flow_changes) > 0 or 
            len(gateway_changes) > 0
        )
        
        diff = ProcessDiff(
            has_changes=has_changes,
            task_changes=task_changes,
            flow_changes=flow_changes,
            gateway_changes=gateway_changes,
            summary=summary
        )
        
        logger.info(f"Diff analysis complete: {summary}")
        
        return diff
    
    def _compare_tasks(self) -> List[TaskChange]:
        """Compare user tasks between processes"""
        changes = []
        
        # Create task maps
        before_tasks = {task.id: task for task in self.before_process.user_tasks}
        after_tasks = {task.id: task for task in self.after_process.user_tasks}
        
        all_task_ids = set(before_tasks.keys()) | set(after_tasks.keys())
        
        for task_id in all_task_ids:
            before_task = before_tasks.get(task_id)
            after_task = after_tasks.get(task_id)
            
            if before_task and not after_task:
                # Task removed
                changes.append(TaskChange(
                    change_type='removed',
                    task_id=task_id,
                    task_name=before_task.name,
                    before_task=before_task
                ))
            
            elif not before_task and after_task:
                # Task added
                changes.append(TaskChange(
                    change_type='added',
                    task_id=task_id,
                    task_name=after_task.name,
                    after_task=after_task
                ))
            
            elif before_task and after_task:
                # Check for modifications
                modifications = self._detect_task_modifications(before_task, after_task)
                
                if modifications:
                    changes.append(TaskChange(
                        change_type='modified',
                        task_id=task_id,
                        task_name=after_task.name,
                        before_task=before_task,
                        after_task=after_task,
                        modifications=modifications
                    ))
        
        return changes
    
    def _detect_task_modifications(
        self, 
        before: UserTask, 
        after: UserTask
    ) -> List[str]:
        """Detect specific modifications in a task"""
        modifications = []
        
        if before.name != after.name:
            modifications.append(f"Name changed: '{before.name}' -> '{after.name}'")
        
        if before.assignee != after.assignee:
            modifications.append(
                f"Assignee changed: '{before.assignee}' -> '{after.assignee}'"
            )
        
        if before.form_key != after.form_key:
            modifications.append(
                f"Form key changed: '{before.form_key}' -> '{after.form_key}'"
            )
        
        # Check flow changes
        before_incoming = set(before.incoming_flows)
        after_incoming = set(after.incoming_flows)
        if before_incoming != after_incoming:
            added = after_incoming - before_incoming
            removed = before_incoming - after_incoming
            if added:
                modifications.append(f"Added incoming flows: {added}")
            if removed:
                modifications.append(f"Removed incoming flows: {removed}")
        
        before_outgoing = set(before.outgoing_flows)
        after_outgoing = set(after.outgoing_flows)
        if before_outgoing != after_outgoing:
            added = after_outgoing - before_outgoing
            removed = before_outgoing - after_outgoing
            if added:
                modifications.append(f"Added outgoing flows: {added}")
            if removed:
                modifications.append(f"Removed outgoing flows: {removed}")
        
        return modifications
    
    def _compare_flows(self) -> List[FlowChange]:
        """Compare sequence flows between processes"""
        changes = []
        
        # Create flow maps
        before_flows = {flow.id: flow for flow in self.before_process.sequence_flows}
        after_flows = {flow.id: flow for flow in self.after_process.sequence_flows}
        
        all_flow_ids = set(before_flows.keys()) | set(after_flows.keys())
        
        for flow_id in all_flow_ids:
            before_flow = before_flows.get(flow_id)
            after_flow = after_flows.get(flow_id)
            
            if before_flow and not after_flow:
                # Flow removed
                changes.append(FlowChange(
                    change_type='removed',
                    flow_id=flow_id,
                    source=before_flow.source_ref,
                    target=before_flow.target_ref,
                    description=f"Flow from '{before_flow.source_ref}' to '{before_flow.target_ref}' removed",
                    before_flow=before_flow
                ))
            
            elif not before_flow and after_flow:
                # Flow added
                changes.append(FlowChange(
                    change_type='added',
                    flow_id=flow_id,
                    source=after_flow.source_ref,
                    target=after_flow.target_ref,
                    description=f"New flow from '{after_flow.source_ref}' to '{after_flow.target_ref}'",
                    after_flow=after_flow
                ))
            
            elif before_flow and after_flow:
                # Check for rerouting or condition changes
                if (before_flow.source_ref != after_flow.source_ref or 
                    before_flow.target_ref != after_flow.target_ref):
                    changes.append(FlowChange(
                        change_type='rerouted',
                        flow_id=flow_id,
                        source=after_flow.source_ref,
                        target=after_flow.target_ref,
                        description=(
                            f"Flow rerouted from [{before_flow.source_ref} -> {before_flow.target_ref}] "
                            f"to [{after_flow.source_ref} -> {after_flow.target_ref}]"
                        ),
                        before_flow=before_flow,
                        after_flow=after_flow
                    ))
                
                elif before_flow.condition != after_flow.condition:
                    changes.append(FlowChange(
                        change_type='modified',
                        flow_id=flow_id,
                        source=after_flow.source_ref,
                        target=after_flow.target_ref,
                        description=f"Flow condition changed",
                        before_flow=before_flow,
                        after_flow=after_flow
                    ))
        
        return changes
    
    def _compare_gateways(self) -> List[GatewayChange]:
        """Compare gateways between processes"""
        changes = []
        
        # Create gateway maps
        before_gateways = {gw.id: gw for gw in self.before_process.gateways}
        after_gateways = {gw.id: gw for gw in self.after_process.gateways}
        
        all_gateway_ids = set(before_gateways.keys()) | set(after_gateways.keys())
        
        for gw_id in all_gateway_ids:
            before_gw = before_gateways.get(gw_id)
            after_gw = after_gateways.get(gw_id)
            
            if before_gw and not after_gw:
                # Gateway removed
                changes.append(GatewayChange(
                    change_type='removed',
                    gateway_id=gw_id,
                    gateway_name=before_gw.name,
                    gateway_type=before_gw.gateway_type,
                    before_gateway=before_gw
                ))
            
            elif not before_gw and after_gw:
                # Gateway added
                changes.append(GatewayChange(
                    change_type='added',
                    gateway_id=gw_id,
                    gateway_name=after_gw.name,
                    gateway_type=after_gw.gateway_type,
                    after_gateway=after_gw
                ))
            
            elif before_gw and after_gw:
                # Check for modifications
                modifications = self._detect_gateway_modifications(before_gw, after_gw)
                
                if modifications:
                    changes.append(GatewayChange(
                        change_type='modified',
                        gateway_id=gw_id,
                        gateway_name=after_gw.name,
                        gateway_type=after_gw.gateway_type,
                        modifications=modifications,
                        before_gateway=before_gw,
                        after_gateway=after_gw
                    ))
        
        return changes
    
    def _detect_gateway_modifications(
        self, 
        before: Gateway, 
        after: Gateway
    ) -> List[str]:
        """Detect specific modifications in a gateway"""
        modifications = []
        
        if before.gateway_type != after.gateway_type:
            modifications.append(
                f"Gateway type changed: {before.gateway_type} -> {after.gateway_type}"
            )
        
        if before.name != after.name:
            modifications.append(f"Name changed: '{before.name}' -> '{after.name}'")
        
        if before.default_flow != after.default_flow:
            modifications.append(
                f"Default flow changed: '{before.default_flow}' -> '{after.default_flow}'"
            )
        
        # Check flow changes
        before_outgoing = set(before.outgoing_flows)
        after_outgoing = set(after.outgoing_flows)
        if before_outgoing != after_outgoing:
            modifications.append(f"Outgoing flows changed")
        
        return modifications
    
    def _calculate_summary(
        self, 
        task_changes: List[TaskChange],
        flow_changes: List[FlowChange],
        gateway_changes: List[GatewayChange]
    ) -> Dict[str, int]:
        """Calculate summary statistics of changes"""
        summary = {
            'tasks_added': sum(1 for tc in task_changes if tc.change_type == 'added'),
            'tasks_removed': sum(1 for tc in task_changes if tc.change_type == 'removed'),
            'tasks_modified': sum(1 for tc in task_changes if tc.change_type == 'modified'),
            'flows_added': sum(1 for fc in flow_changes if fc.change_type == 'added'),
            'flows_removed': sum(1 for fc in flow_changes if fc.change_type == 'removed'),
            'flows_modified': sum(1 for fc in flow_changes if fc.change_type in ['modified', 'rerouted']),
            'gateways_added': sum(1 for gc in gateway_changes if gc.change_type == 'added'),
            'gateways_removed': sum(1 for gc in gateway_changes if gc.change_type == 'removed'),
            'gateways_modified': sum(1 for gc in gateway_changes if gc.change_type == 'modified'),
            'total_changes': len(task_changes) + len(flow_changes) + len(gateway_changes)
        }
        
        return summary
