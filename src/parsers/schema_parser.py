"""
Schema Parser Module
Parses Form.io schema JSON and extracts field information
"""
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import json
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ValidationRule:
    """Represents a validation rule for a field"""
    type: str  # required, pattern, minLength, maxLength, min, max, custom
    value: Any = None
    message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.type,
            'value': self.value,
            'message': self.message
        }


@dataclass
class FieldComponent:
    """Represents a Form.io field component"""
    key: str
    label: str
    type: str  # textfield, number, select, radio, checkbox, button, etc.
    input: bool = True
    default_value: Any = None
    placeholder: Optional[str] = None
    description: Optional[str] = None
    required: bool = False
    disabled: bool = False
    hidden: bool = False
    validations: List[ValidationRule] = field(default_factory=list)
    conditional: Optional[Dict[str, Any]] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'key': self.key,
            'label': self.label,
            'type': self.type,
            'input': self.input,
            'default_value': self.default_value,
            'placeholder': self.placeholder,
            'description': self.description,
            'required': self.required,
            'disabled': self.disabled,
            'hidden': self.hidden,
            'validations': [v.to_dict() for v in self.validations],
            'conditional': self.conditional,
            'properties': self.properties
        }


@dataclass
class ButtonComponent:
    """Represents a button in Form.io schema"""
    key: str
    label: str
    action: str  # submit, event, reset, custom
    theme: Optional[str] = None
    disabled: bool = False
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'key': self.key,
            'label': self.label,
            'action': self.action,
            'theme': self.theme,
            'disabled': self.disabled,
            'properties': self.properties
        }


@dataclass
class FormSchema:
    """Represents a complete Form.io schema"""
    display: str  # form, wizard, pdf
    title: Optional[str] = None
    name: Optional[str] = None
    task_id: Optional[str] = None  # Associated BPMN task ID
    fields: List[FieldComponent] = field(default_factory=list)
    buttons: List[ButtonComponent] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'display': self.display,
            'title': self.title,
            'name': self.name,
            'task_id': self.task_id,
            'fields': [f.to_dict() for f in self.fields],
            'buttons': [b.to_dict() for b in self.buttons],
            'metadata': self.metadata
        }
    
    def get_required_fields(self) -> List[FieldComponent]:
        """Get all required fields"""
        return [f for f in self.fields if f.required]
    
    def get_fields_with_validation(self) -> List[FieldComponent]:
        """Get fields that have validation rules"""
        return [f for f in self.fields if f.validations]
    
    def get_conditional_fields(self) -> List[FieldComponent]:
        """Get fields with conditional logic"""
        return [f for f in self.fields if f.conditional]


class SchemaParser:
    """Parser for Form.io schema JSON files"""
    
    def __init__(self):
        self.schema_data: Optional[Dict] = None
    
    def parse_file(self, file_path: Path) -> Union[FormSchema, Dict[str, FormSchema]]:
        """
        Parse Form.io schema JSON file
        
        Args:
            file_path: Path to schema JSON file
            
        Returns:
            FormSchema object or Dict of FormSchema objects
        """
        logger.info(f"Parsing schema file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.schema_data = json.load(f)
            
            # Check for single schema vs multi-task schema
            is_single_schema = 'components' in self.schema_data or 'display' in self.schema_data
            
            if is_single_schema:
                logger.info("Detected single form schema")
                return self._parse_single_schema(self.schema_data)
            else:
                logger.info("Detected multi-task form schemas")
                schemas = {}
                for task_id, task_data in self.schema_data.items():
                    if isinstance(task_data, dict) and ('components' in task_data or 'display' in task_data):
                        schemas[task_id] = self._parse_single_schema(task_data, task_id)
                
                logger.info(f"Parsed form schemas for {len(schemas)} tasks")
                return schemas
            
        except Exception as e:
            logger.error(f"Error parsing schema file: {e}")
            raise

    def _parse_single_schema(self, data: Dict, task_id_override: Optional[str] = None) -> FormSchema:
        """Helper to parse a single schema object"""
        # Extract basic info
        display = data.get('display', 'form')
        title = data.get('title')
        name = data.get('name')
        task_id = task_id_override or data.get('taskId')
        
        # Parse components
        components = data.get('components', [])
        fields, buttons = self._parse_components(components)
        
        # Extract metadata
        metadata = {
            'version': data.get('version'),
            'path': data.get('path'),
            'tags': data.get('tags', []),
            'properties': data.get('properties', {})
        }
        
        schema = FormSchema(
            display=display,
            title=title,
            name=name,
            task_id=task_id,
            fields=fields,
            buttons=buttons,
            metadata=metadata
        )
        
        logger.info(
            f"Parsed schema '{title or task_id or 'Untitled'}': {len(fields)} fields, {len(buttons)} buttons"
        )
        
        return schema
    
    def _parse_components(self, components: List[Dict]) -> tuple[List[FieldComponent], List[ButtonComponent]]:
        """Parse components recursively"""
        fields = []
        buttons = []
        
        for comp in components:
            comp_type = comp.get('type', '')
            
            # Handle button components
            if comp_type == 'button':
                button = self._parse_button(comp)
                buttons.append(button)
            # Handle container components (panels, columns, etc.)
            elif comp_type in ['panel', 'columns', 'fieldset', 'well', 'container']:
                # Recursively parse nested components
                nested_comps = comp.get('components', [])
                if comp_type == 'columns':
                    # Columns have components inside columns array
                    for col in comp.get('columns', []):
                        nested_comps.extend(col.get('components', []))
                
                nested_fields, nested_buttons = self._parse_components(nested_comps)
                fields.extend(nested_fields)
                buttons.extend(nested_buttons)
            # Handle input fields
            elif comp.get('input', True):
                field = self._parse_field(comp)
                fields.append(field)
        
        return fields, buttons
    
    def _parse_field(self, comp: Dict) -> FieldComponent:
        """Parse a single field component"""
        key = comp.get('key', '')
        label = comp.get('label', key)
        comp_type = comp.get('type', 'textfield')
        
        # Extract validation rules
        validations = self._extract_validations(comp)
        
        # Extract conditional logic
        conditional = comp.get('conditional')
        
        # Extract other properties
        properties = {
            'multiple': comp.get('multiple', False),
            'protected': comp.get('protected', False),
            'persistent': comp.get('persistent', True),
            'tableView': comp.get('tableView', True),
            'data': comp.get('data', {}),
            'validate': comp.get('validate', {}),
            'errorLabel': comp.get('errorLabel'),
            'tooltip': comp.get('tooltip')
        }
        
        # Handle select/radio options
        if comp_type in ['select', 'radio', 'selectboxes']:
            properties['values'] = comp.get('values', [])
            properties['data'] = comp.get('data', {})
        
        field = FieldComponent(
            key=key,
            label=label,
            type=comp_type,
            input=comp.get('input', True),
            default_value=comp.get('defaultValue'),
            placeholder=comp.get('placeholder'),
            description=comp.get('description'),
            required=comp.get('validate', {}).get('required', False),
            disabled=comp.get('disabled', False),
            hidden=comp.get('hidden', False),
            validations=validations,
            conditional=conditional,
            properties=properties
        )
        
        return field
    
    def _extract_validations(self, comp: Dict) -> List[ValidationRule]:
        """Extract validation rules from component"""
        validations = []
        validate_section = comp.get('validate', {})
        
        # Required validation
        if validate_section.get('required'):
            validations.append(ValidationRule(
                type='required',
                value=True,
                message=validate_section.get('customMessage')
            ))
        
        # Pattern validation
        if validate_section.get('pattern'):
            validations.append(ValidationRule(
                type='pattern',
                value=validate_section.get('pattern'),
                message=validate_section.get('patternMessage')
            ))
        
        # Min/Max length
        if validate_section.get('minLength'):
            validations.append(ValidationRule(
                type='minLength',
                value=validate_section.get('minLength')
            ))
        
        if validate_section.get('maxLength'):
            validations.append(ValidationRule(
                type='maxLength',
                value=validate_section.get('maxLength')
            ))
        
        # Min/Max value (for numbers)
        if validate_section.get('min') is not None:
            validations.append(ValidationRule(
                type='min',
                value=validate_section.get('min')
            ))
        
        if validate_section.get('max') is not None:
            validations.append(ValidationRule(
                type='max',
                value=validate_section.get('max')
            ))
        
        # Custom validation
        if validate_section.get('custom'):
            validations.append(ValidationRule(
                type='custom',
                value=validate_section.get('custom'),
                message=validate_section.get('customMessage')
            ))
        
        return validations
    
    def _parse_button(self, comp: Dict) -> ButtonComponent:
        """Parse a button component"""
        key = comp.get('key', '')
        label = comp.get('label', 'Submit')
        action = comp.get('action', 'submit')
        
        properties = {
            'size': comp.get('size'),
            'block': comp.get('block', False),
            'leftIcon': comp.get('leftIcon'),
            'rightIcon': comp.get('rightIcon'),
            'showValidations': comp.get('showValidations', False),
            'event': comp.get('event')
        }
        
        button = ButtonComponent(
            key=key,
            label=label,
            action=action,
            theme=comp.get('theme', 'primary'),
            disabled=comp.get('disabled', False),
            properties=properties
        )
        
        return button
