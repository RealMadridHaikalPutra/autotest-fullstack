"""
Event Parser Module
Parses event.json configuration and analyzes event behavior
"""
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import json
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class OnRenderEvent:
    """Represents an onRender event"""
    target_field: str  # Field key yang diisi
    source_type: str  # data, api, storage, calculation
    source_key: Optional[str] = None  # Key dari data source
    source_value: Any = None  # Static value jika ada
    condition: Optional[str] = None  # Kondisi eksekusi
    transformation: Optional[str] = None  # Transformasi data
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'target_field': self.target_field,
            'source_type': self.source_type,
            'source_key': self.source_key,
            'source_value': self.source_value,
            'condition': self.condition,
            'transformation': self.transformation,
            'description': self.description
        }


@dataclass
class OnClickEvent:
    """Represents an onClick event"""
    trigger_element: str  # Button atau element key
    action_type: str  # navigate, setState, validate, custom
    target: Optional[str] = None  # Target task, state, atau element
    parameters: Dict[str, Any] = field(default_factory=dict)
    condition: Optional[str] = None
    state_changes: List[Dict[str, Any]] = field(default_factory=list)
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'trigger_element': self.trigger_element,
            'action_type': self.action_type,
            'target': self.target,
            'parameters': self.parameters,
            'condition': self.condition,
            'state_changes': self.state_changes,
            'description': self.description
        }


@dataclass
class OnSubmitEvent:
    """Represents an onSubmit event"""
    form_key: str  # Form atau task identifier
    endpoint: str  # API endpoint URL
    method: str  # HTTP method (POST, PUT, etc.)
    payload_mapping: Dict[str, str] = field(default_factory=dict)  # Field -> API field mapping
    headers: Dict[str, str] = field(default_factory=dict)
    success_action: Optional[str] = None  # Action setelah sukses
    error_action: Optional[str] = None  # Action jika error
    validation_rules: List[str] = field(default_factory=list)
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'form_key': self.form_key,
            'endpoint': self.endpoint,
            'method': self.method,
            'payload_mapping': self.payload_mapping,
            'headers': self.headers,
            'success_action': self.success_action,
            'error_action': self.error_action,
            'validation_rules': self.validation_rules,
            'description': self.description
        }


@dataclass
class EventConfiguration:
    """Represents complete event configuration"""
    task_id: Optional[str] = None
    on_render_events: List[OnRenderEvent] = field(default_factory=list)
    on_click_events: List[OnClickEvent] = field(default_factory=list)
    on_submit_events: List[OnSubmitEvent] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'task_id': self.task_id,
            'on_render_events': [e.to_dict() for e in self.on_render_events],
            'on_click_events': [e.to_dict() for e in self.on_click_events],
            'on_submit_events': [e.to_dict() for e in self.on_submit_events],
            'metadata': self.metadata
        }
    
    def get_affected_fields(self) -> List[str]:
        """Get all fields affected by events"""
        fields = set()
        
        # From onRender
        for event in self.on_render_events:
            fields.add(event.target_field)
        
        # From onClick state changes
        for event in self.on_click_events:
            for change in event.state_changes:
                if 'field' in change:
                    fields.add(change['field'])
        
        # From onSubmit payload
        for event in self.on_submit_events:
            fields.update(event.payload_mapping.keys())
        
        return list(fields)


class EventParser:
    """Parser for event configuration JSON files"""
    
    def __init__(self):
        self.event_data: Optional[Dict] = None
    
    def parse_file(self, file_path: Path) -> Union[EventConfiguration, Dict[str, EventConfiguration]]:
        """
        Parse event configuration JSON file
        
        Args:
            file_path: Path to event JSON file
            
        Returns:
            EventConfiguration object or Dict of EventConfiguration objects
        """
        logger.info(f"Parsing event file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.event_data = json.load(f)
            
            # Check if it's a single config (legacy/simple) or multi-task config
            is_single_config = any(key in self.event_data for key in ['onRender', 'onClick', 'onSubmit'])
            
            if is_single_config:
                logger.info("Detected single event configuration")
                return self._parse_single_config(self.event_data)
            else:
                logger.info("Detected multi-task event configuration")
                configs = {}
                for task_id, task_data in self.event_data.items():
                    if isinstance(task_data, dict):
                        # Verify if it looks like an event config
                        if any(k in task_data for k in ['onRender', 'onClick', 'onSubmit']):
                            configs[task_id] = self._parse_single_config(task_data, task_id)
                
                logger.info(f"Parsed event configurations for {len(configs)} tasks")
                return configs
            
        except Exception as e:
            logger.error(f"Error parsing event file: {e}")
            raise

    def _parse_single_config(self, data: Dict, task_id_override: Optional[str] = None) -> EventConfiguration:
        """Helper to parse a single event configuration object"""
        task_id = task_id_override or data.get('taskId')
        
        # Parse each event category
        on_render = self._parse_on_render_events(
            data.get('onRender', [])
        )
        on_click = self._parse_on_click_events(
            data.get('onClick', [])
        )
        on_submit = self._parse_on_submit_events(
            data.get('onSubmit', [])
        )
        
        # Extract metadata
        metadata = {
            'version': data.get('version'),
            'author': data.get('author'),
            'last_modified': data.get('lastModified'),
            'description': data.get('description')
        }
        
        config = EventConfiguration(
            task_id=task_id,
            on_render_events=on_render,
            on_click_events=on_click,
            on_submit_events=on_submit,
            metadata=metadata
        )
        
        logger.info(
            f"Parsed events for task '{task_id or 'default'}': {len(on_render)} onRender, "
            f"{len(on_click)} onClick, {len(on_submit)} onSubmit"
        )
        
        return config
    
    def _parse_on_render_events(self, events: List[Dict]) -> List[OnRenderEvent]:
        """Parse onRender events"""
        parsed_events = []
        
        # Handle empty array or non-list input
        if not events or not isinstance(events, list):
            logger.info(f"onRender events is empty or not a list: {type(events)}")
            return parsed_events
        
        for event in events:
            # Skip if event is not a dict (e.g., string or empty)
            if not isinstance(event, dict):
                logger.warning(f"Skipping non-dict onRender event: {event}")
                continue
                
            on_render = OnRenderEvent(
                target_field=event.get('targetField', ''),
                source_type=event.get('sourceType', 'data'),
                source_key=event.get('sourceKey'),
                source_value=event.get('sourceValue'),
                condition=event.get('condition'),
                transformation=event.get('transformation'),
                description=event.get('description')
            )
            parsed_events.append(on_render)
        
        return parsed_events
    
    def _parse_on_click_events(self, events: List[Dict]) -> List[OnClickEvent]:
        """Parse onClick events"""
        parsed_events = []
        
        for event in events:
            # Skip if event is not a dict (e.g., string)
            if not isinstance(event, dict):
                logger.warning(f"Skipping non-dict onClick event: {event}")
                continue
                
            on_click = OnClickEvent(
                trigger_element=event.get('triggerElement', ''),
                action_type=event.get('actionType', 'custom'),
                target=event.get('target'),
                parameters=event.get('parameters', {}),
                condition=event.get('condition'),
                state_changes=event.get('stateChanges', []),
                description=event.get('description')
            )
            parsed_events.append(on_click)
        
        return parsed_events
    
    def _parse_on_submit_events(self, events: List[Dict]) -> List[OnSubmitEvent]:
        """Parse onSubmit events"""
        parsed_events = []
        
        for event in events:
            # Skip if event is not a dict (e.g., string)
            if not isinstance(event, dict):
                logger.warning(f"Skipping non-dict onSubmit event: {event}")
                continue
                
            on_submit = OnSubmitEvent(
                form_key=event.get('formKey', ''),
                endpoint=event.get('endpoint', ''),
                method=event.get('method', 'POST'),
                payload_mapping=event.get('payloadMapping', {}),
                headers=event.get('headers', {}),
                success_action=event.get('successAction'),
                error_action=event.get('errorAction'),
                validation_rules=event.get('validationRules', []),
                description=event.get('description')
            )
            parsed_events.append(on_submit)
        
        return parsed_events
    
    def analyze_field_interactions(self, config: EventConfiguration) -> Dict[str, Any]:
        """
        Analyze how fields interact through events
        
        Returns:
            Analysis of field dependencies and interactions
        """
        analysis = {
            'pre_populated_fields': [],
            'dynamic_fields': [],
            'api_dependent_fields': [],
            'conditional_fields': [],
            'button_interactions': []
        }
        
        # Analyze onRender
        for event in config.on_render_events:
            field_info = {
                'field': event.target_field,
                'source': event.source_type,
                'has_condition': event.condition is not None
            }
            
            if event.source_type == 'api':
                analysis['api_dependent_fields'].append(field_info)
            else:
                analysis['pre_populated_fields'].append(field_info)
            
            if event.condition:
                analysis['conditional_fields'].append(field_info)
        
        # Analyze onClick
        for event in config.on_click_events:
            interaction = {
                'button': event.trigger_element,
                'action': event.action_type,
                'affects_fields': [sc.get('field') for sc in event.state_changes if 'field' in sc],
                'has_condition': event.condition is not None
            }
            analysis['button_interactions'].append(interaction)
        
        # Analyze onSubmit
        for event in config.on_submit_events:
            for field_key in event.payload_mapping.keys():
                if field_key not in [f['field'] for f in analysis['api_dependent_fields']]:
                    analysis['api_dependent_fields'].append({
                        'field': field_key,
                        'source': 'submit',
                        'endpoint': event.endpoint
                    })
        
        return analysis
