"""
BPMN Parser Module
Parses BPMN XML files and extracts process elements
"""
from typing import Dict, List, Optional, Any
from pathlib import Path
from lxml import etree
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class BPMNElement:
    """Base class for BPMN elements"""
    id: str
    name: str
    element_type: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'type': self.element_type
        }


@dataclass
class UserTask(BPMNElement):
    """Represents a BPMN User Task"""
    assignee: Optional[str] = None
    form_key: Optional[str] = None
    documentation: Optional[str] = None
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            'assignee': self.assignee,
            'form_key': self.form_key,
            'documentation': self.documentation,
            'incoming_flows': self.incoming_flows,
            'outgoing_flows': self.outgoing_flows
        })
        return data


@dataclass
class ServiceTask(BPMNElement):
    """Represents a BPMN Service Task"""
    handler_class: Optional[str] = None
    delegate_expression: Optional[str] = None
    implementation: Optional[str] = None
    input_parameters: Dict[str, str] = field(default_factory=dict)
    output_parameters: Dict[str, str] = field(default_factory=dict)
    camunda_variables: List[Dict[str, Any]] = field(default_factory=list)
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            'handler_class': self.handler_class,
            'delegate_expression': self.delegate_expression,
            'implementation': self.implementation,
            'input_parameters': self.input_parameters,
            'output_parameters': self.output_parameters,
            'camunda_variables': self.camunda_variables,
            'incoming_flows': self.incoming_flows,
            'outgoing_flows': self.outgoing_flows
        })
        return data


@dataclass
class Gateway(BPMNElement):
    """Represents a BPMN Gateway"""
    gateway_type: str  # exclusive, parallel, inclusive
    default_flow: Optional[str] = None
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            'gateway_type': self.gateway_type,
            'default_flow': self.default_flow,
            'incoming_flows': self.incoming_flows,
            'outgoing_flows': self.outgoing_flows
        })
        return data


@dataclass
class SequenceFlow(BPMNElement):
    """Represents a BPMN Sequence Flow"""
    source_ref: str
    target_ref: str
    condition: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            'source_ref': self.source_ref,
            'target_ref': self.target_ref,
            'condition': self.condition
        })
        return data


@dataclass
class Event(BPMNElement):
    """Represents a BPMN Event"""
    event_type: str  # start, end, intermediate
    event_definition: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            'event_type': self.event_type,
            'event_definition': self.event_definition
        })
        return data


@dataclass
class BPMNProcess:
    """Represents a complete BPMN Process"""
    id: str
    name: str
    user_tasks: List[UserTask] = field(default_factory=list)
    service_tasks: List[ServiceTask] = field(default_factory=list)
    gateways: List[Gateway] = field(default_factory=list)
    sequence_flows: List[SequenceFlow] = field(default_factory=list)
    events: List[Event] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'user_tasks': [task.to_dict() for task in self.user_tasks],
            'service_tasks': [task.to_dict() for task in self.service_tasks],
            'gateways': [gw.to_dict() for gw in self.gateways],
            'sequence_flows': [flow.to_dict() for flow in self.sequence_flows],
            'events': [event.to_dict() for event in self.events]
        }


class BPMNParser:
    """Parser for BPMN XML files"""
    
    # BPMN 2.0 namespace
    BPMN_NS = {'bpmn': 'http://www.omg.org/spec/BPMN/20100524/MODEL'}
    CAMUNDA_NS = {'camunda': 'http://camunda.org/schema/1.0/bpmn'}
    
    def __init__(self):
        self.tree: Optional[etree._ElementTree] = None
        self.root: Optional[etree._Element] = None
    
    def parse_file(self, file_path: Path) -> BPMNProcess:
        """
        Parse BPMN XML file and extract process information
        
        Args:
            file_path: Path to BPMN XML file
            
        Returns:
            BPMNProcess object with all elements
        """
        logger.info(f"Parsing BPMN file: {file_path}")
        
        try:
            self.tree = etree.parse(str(file_path))
            self.root = self.tree.getroot()
            
            # Find process element
            process_elem = self.root.find('.//bpmn:process', self.BPMN_NS)
            if process_elem is None:
                raise ValueError("No process element found in BPMN file")
            
            process_id = process_elem.get('id', 'unknown')
            process_name = process_elem.get('name', 'Unnamed Process')
            
            logger.info(f"Found process: {process_name} (ID: {process_id})")
            
            # Parse all elements
            bpmn_process = BPMNProcess(
                id=process_id,
                name=process_name,
                user_tasks=self._parse_user_tasks(process_elem),
                service_tasks=self._parse_service_tasks(process_elem),
                gateways=self._parse_gateways(process_elem),
                sequence_flows=self._parse_sequence_flows(process_elem),
                events=self._parse_events(process_elem)
            )
            
            logger.info(
                f"Parsed {len(bpmn_process.user_tasks)} user tasks, "
                f"{len(bpmn_process.gateways)} gateways, "
                f"{len(bpmn_process.sequence_flows)} flows"
            )
            
            return bpmn_process
            
        except Exception as e:
            logger.error(f"Error parsing BPMN file: {e}")
            raise
    
    def _parse_user_tasks(self, process_elem: etree._Element) -> List[UserTask]:
        """Parse all user tasks from process"""
        tasks = []
        
        for task_elem in process_elem.findall('.//bpmn:userTask', self.BPMN_NS):
            task_id = task_elem.get('id', '')
            task_name = task_elem.get('name', 'Unnamed Task')
            
            # Extract additional attributes
            assignee = task_elem.get('assignee')
            form_key = task_elem.get('formKey')
            
            # Extract documentation
            doc_elem = task_elem.find('bpmn:documentation', self.BPMN_NS)
            documentation = doc_elem.text if doc_elem is not None else None
            
            # Extract incoming/outgoing flows
            incoming = [inc.get('sourceRef', '') 
                       for inc in task_elem.findall('bpmn:incoming', self.BPMN_NS)]
            outgoing = [out.get('targetRef', '') 
                       for out in task_elem.findall('bpmn:outgoing', self.BPMN_NS)]
            
            task = UserTask(
                id=task_id,
                name=task_name,
                element_type='userTask',
                assignee=assignee,
                form_key=form_key,
                documentation=documentation,
                incoming_flows=incoming,
                outgoing_flows=outgoing
            )
            tasks.append(task)
        
        return tasks
    
    def _parse_service_tasks(self, process_elem: etree._Element) -> List[ServiceTask]:
        """Parse all service tasks from process with Camunda extensions"""
        tasks = []
        
        # Merge both namespaces for finding Camunda attributes
        ns = {**self.BPMN_NS, **self.CAMUNDA_NS}
        
        for task_elem in process_elem.findall('.//bpmn:serviceTask', self.BPMN_NS):
            task_id = task_elem.get('id', '')
            task_name = task_elem.get('name', 'Unnamed Service Task')
            
            # Extract Camunda handler attributes
            handler_class = task_elem.get('{http://camunda.org/schema/1.0/bpmn}class')
            delegate_expression = task_elem.get('{http://camunda.org/schema/1.0/bpmn}delegateExpression')
            implementation = task_elem.get('{http://camunda.org/schema/1.0/bpmn}type')
            
            # Extract input/output parameters from extensionElements
            input_params = {}
            output_params = {}
            camunda_vars = []
            
            ext_elems = task_elem.find('bpmn:extensionElements', self.BPMN_NS)
            if ext_elems is not None:
                # Find inputOutput element
                input_output = ext_elems.find('camunda:inputOutput', ns)
                if input_output is not None:
                    # Parse input parameters
                    for input_param in input_output.findall('camunda:inputParameter', ns):
                        param_name = input_param.get('name', '')
                        param_value = input_param.text or input_param.get('value', '')
                        if param_name:
                            input_params[param_name] = param_value
                            camunda_vars.append({
                                'name': param_name,
                                'type': 'input',
                                'value': param_value,
                                'scope': 'task_local'
                            })
                    
                    # Parse output parameters
                    for output_param in input_output.findall('camunda:outputParameter', ns):
                        param_name = output_param.get('name', '')
                        param_value = output_param.text or output_param.get('value', '')
                        if param_name:
                            output_params[param_name] = param_value
                            camunda_vars.append({
                                'name': param_name,
                                'type': 'output',
                                'value': param_value,
                                'scope': 'process_instance'
                            })
            
            # Extract incoming/outgoing flows
            incoming = [inc.text for inc in task_elem.findall('bpmn:incoming', self.BPMN_NS) if inc.text]
            outgoing = [out.text for out in task_elem.findall('bpmn:outgoing', self.BPMN_NS) if out.text]
            
            task = ServiceTask(
                id=task_id,
                name=task_name,
                element_type='serviceTask',
                handler_class=handler_class,
                delegate_expression=delegate_expression,
                implementation=implementation,
                input_parameters=input_params,
                output_parameters=output_params,
                camunda_variables=camunda_vars,
                incoming_flows=incoming,
                outgoing_flows=outgoing
            )
            tasks.append(task)
        
        return tasks
    
    def _parse_gateways(self, process_elem: etree._Element) -> List[Gateway]:
        """Parse all gateways from process"""
        gateways = []
        
        # Parse exclusive gateways
        for gw_elem in process_elem.findall('.//bpmn:exclusiveGateway', self.BPMN_NS):
            gateway = self._create_gateway(gw_elem, 'exclusive')
            gateways.append(gateway)
        
        # Parse parallel gateways
        for gw_elem in process_elem.findall('.//bpmn:parallelGateway', self.BPMN_NS):
            gateway = self._create_gateway(gw_elem, 'parallel')
            gateways.append(gateway)
        
        # Parse inclusive gateways
        for gw_elem in process_elem.findall('.//bpmn:inclusiveGateway', self.BPMN_NS):
            gateway = self._create_gateway(gw_elem, 'inclusive')
            gateways.append(gateway)
        
        return gateways
    
    def _create_gateway(self, gw_elem: etree._Element, gw_type: str) -> Gateway:
        """Create Gateway object from XML element"""
        gw_id = gw_elem.get('id', '')
        gw_name = gw_elem.get('name', f'Unnamed {gw_type.capitalize()} Gateway')
        default_flow = gw_elem.get('default')
        
        # Extract incoming/outgoing flows
        incoming = [inc.text for inc in gw_elem.findall('bpmn:incoming', self.BPMN_NS) if inc.text]
        outgoing = [out.text for out in gw_elem.findall('bpmn:outgoing', self.BPMN_NS) if out.text]
        
        return Gateway(
            id=gw_id,
            name=gw_name,
            element_type='gateway',
            gateway_type=gw_type,
            default_flow=default_flow,
            incoming_flows=incoming,
            outgoing_flows=outgoing
        )
    
    def _parse_sequence_flows(self, process_elem: etree._Element) -> List[SequenceFlow]:
        """Parse all sequence flows from process"""
        flows = []
        
        for flow_elem in process_elem.findall('.//bpmn:sequenceFlow', self.BPMN_NS):
            flow_id = flow_elem.get('id', '')
            flow_name = flow_elem.get('name', '')
            source_ref = flow_elem.get('sourceRef', '')
            target_ref = flow_elem.get('targetRef', '')
            
            # Extract condition if exists
            condition_elem = flow_elem.find('bpmn:conditionExpression', self.BPMN_NS)
            condition = condition_elem.text if condition_elem is not None else None
            
            flow = SequenceFlow(
                id=flow_id,
                name=flow_name,
                element_type='sequenceFlow',
                source_ref=source_ref,
                target_ref=target_ref,
                condition=condition
            )
            flows.append(flow)
        
        return flows
    
    def _parse_events(self, process_elem: etree._Element) -> List[Event]:
        """Parse all events from process"""
        events = []
        
        # Start events
        for event_elem in process_elem.findall('.//bpmn:startEvent', self.BPMN_NS):
            event = Event(
                id=event_elem.get('id', ''),
                name=event_elem.get('name', 'Start Event'),
                element_type='event',
                event_type='start'
            )
            events.append(event)
        
        # End events
        for event_elem in process_elem.findall('.//bpmn:endEvent', self.BPMN_NS):
            event = Event(
                id=event_elem.get('id', ''),
                name=event_elem.get('name', 'End Event'),
                element_type='event',
                event_type='end'
            )
            events.append(event)
        
        # Intermediate events
        for event_elem in process_elem.findall('.//bpmn:intermediateThrowEvent', self.BPMN_NS):
            event = Event(
                id=event_elem.get('id', ''),
                name=event_elem.get('name', 'Intermediate Event'),
                element_type='event',
                event_type='intermediate'
            )
            events.append(event)
        
        return events
