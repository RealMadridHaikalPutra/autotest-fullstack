# Architecture Documentation

## System Overview

AutoTest Backend adalah sistem Python end-to-end untuk automated test scenario generation dan impact analysis menggunakan Vertex AI Gemini. Sistem ini menganalisis BPMN process, Form.io schema, dan event configuration untuk menghasilkan test scenarios yang comprehensive dan impact analysis yang actionable.

## Architecture Principles

### 1. Clean Architecture
- **Separation of Concerns**: Setiap layer memiliki tanggung jawab yang jelas
- **Dependency Rule**: Dependencies hanya mengalir ke dalam (core tidak depend pada external)
- **Testability**: Setiap komponen dapat ditest secara independen

### 2. Modularity
- **Parser Layer**: Fokus pada parsing file input
- **Analyzer Layer**: Fokus pada analysis dan comparison
- **Prompt Layer**: Fokus pada prompt engineering
- **AI Layer**: Fokus pada AI integration
- **Generator Layer**: Fokus pada output generation

### 3. Single Responsibility
Setiap module, class, dan function memiliki satu tanggung jawab:
- BPMN Parser: Parse BPMN XML → BPMN Process object
- Schema Parser: Parse Form.io JSON → Form Schema object
- Diff Analyzer: Compare BPMN → Process Diff object
- Prompt Builder: Build context + prompt → Complete prompt string
- Gemini Client: Send prompt → AI response
- Output Generator: Format response → Output files

## System Layers

```
┌─────────────────────────────────────────────────┐
│            Main Orchestrator (main.py)          │
│  Coordinates all components and workflow        │
└───────────────┬─────────────────────────────────┘
                │
    ┌───────────┴────────────┐
    │                        │
┌───▼────────┐        ┌─────▼──────┐
│  Parsers   │        │ Analyzers  │
├────────────┤        ├────────────┤
│ BPMN       │        │ Diff       │
│ Schema     │        │ Impact     │
│ Event      │        └────────────┘
└────┬───────┘              │
     │                      │
     └──────┬───────────────┘
            │
     ┌──────▼───────┐
     │    Prompt    │
     │   Builder    │
     └──────┬───────┘
            │
     ┌──────▼───────┐
     │  AI Client   │
     │  (Gemini)    │
     └──────┬───────┘
            │
     ┌──────▼───────┐
     │   Output     │
     │  Generator   │
     └──────────────┘
```

## Component Details

### 1. Configuration Layer (`src/config/`)

**Purpose**: Centralized configuration management

**Components**:
- `settings.py`: Environment variables, GCP config, paths

**Responsibilities**:
- Load environment variables from `.env`
- Validate required settings
- Provide global settings object
- Manage output directories

### 2. Parser Layer (`src/parsers/`)

**Purpose**: Parse different input file formats

**Components**:
- `bpmn_parser.py`: Parse BPMN XML
- `schema_parser.py`: Parse Form.io schema JSON
- `event_parser.py`: Parse event configuration JSON

**Key Classes**:
```python
BPMNParser → BPMNProcess (user_tasks, gateways, flows, events)
SchemaParser → FormSchema (fields, buttons, validations)
EventParser → EventConfiguration (onRender, onClick, onSubmit)
```

**Data Flow**:
```
XML/JSON Files → Parser → Structured Objects (dataclasses)
```

### 3. Analyzer Layer (`src/analyzers/`)

**Purpose**: Analyze and compare parsed data

**Components**:
- `bpmn_diff_analyzer.py`: Compare before/after BPMN
- `impact_analyzer.py`: Assess impact of changes

**Key Classes**:
```python
BPMNDiffAnalyzer:
  compare_processes() → ProcessDiff
    - task_changes
    - flow_changes
    - gateway_changes
    - summary

ImpactAnalyzer:
  analyze_impact() → ImpactAssessment
    - impact_areas (test, UI, API, data)
    - risk_level
    - recommendations
    - regression_scope
```

**Analysis Logic**:
1. Diff Analysis:
   - Compare element IDs
   - Detect additions, removals, modifications
   - Track attribute changes
   - Analyze flow rerouting

2. Impact Analysis:
   - Map changes to impact areas
   - Calculate risk levels
   - Generate recommendations
   - Define regression scope

### 4. Prompt Layer (`src/prompt/`)

**Purpose**: Prompt engineering and context building

**Components**:
- `system_prompt.py`: System prompt templates
- `prompt_builder.py`: Context builder and prompt assembler

**Prompt Structure**:
```
┌─────────────────────────────────────┐
│      SYSTEM PROMPT                  │
│  - Output format requirements       │
│  - Test coverage requirements       │
│  - Quality standards                │
└───────────────┬─────────────────────┘
                │
┌───────────────▼─────────────────────┐
│      CONTEXT SECTION                │
│  - BPMN Process Analysis            │
│  - Form Schema Analysis             │
│  - Event Configuration              │
│  - Process Diff (if available)      │
└───────────────┬─────────────────────┘
                │
┌───────────────▼─────────────────────┐
│      USER PROMPT                    │
│  - Specific requirements            │
│  - Focus areas                      │
│  - Special instructions             │
└─────────────────────────────────────┘
```

**Key Design Decisions**:
- **System Prompt**: Internal, controls AI behavior
- **User Prompt**: External, no format restrictions
- **Context**: Structured analysis results, not raw files

### 5. AI Layer (`src/ai/`)

**Purpose**: Integration with Vertex AI Gemini

**Components**:
- `gemini_client.py`: Gemini API client

**Key Features**:
- Retry logic with exponential backoff
- JSON response parsing
- Markdown code block extraction
- Token count estimation
- Error handling

**API Flow**:
```
Prompt → Vertex AI Init → Generate Content → Parse Response → Return JSON
                ↓ (on error)
              Retry (max 3x)
```

**Configuration**:
```python
temperature: 0.3        # Low for consistency
max_output_tokens: 8192 # Large for comprehensive output
top_p: 0.95
top_k: 40
```

### 6. Generator Layer (`src/generators/`)

**Purpose**: Format and save output

**Components**:
- `output_generator.py`: Output formatting and file generation

**Output Formats**:
1. **JSON**: Structured data for programmatic use
2. **Markdown**: Human-readable report

**Output Structure**:
```json
{
  "metadata": {
    "generated_at": "ISO timestamp",
    "generator": "AutoTest Backend",
    "version": "1.0.0",
    "bpmn_before": "path",
    "bpmn_after": "path",
    "has_diff": true/false
  },
  "test_scenarios": [...],
  "impact_analysis": {...},
  "summary": {
    "test_scenarios": {
      "total": N,
      "by_category": {...},
      "by_priority": {...}
    },
    "impact_analysis": {...}
  }
}
```

### 7. Main Orchestrator (`src/main.py`)

**Purpose**: Coordinate entire workflow

**Workflow Steps**:
```
1. Parse BPMN files (before, optionally after)
2. Parse Form.io schema
3. Parse Event configuration
4. Run BPMN diff analysis (if after provided)
5. Build AI prompt with context
6. Generate with Vertex AI Gemini
7. Format and save outputs
```

**Error Handling**:
- Each step wrapped in try-catch
- Detailed logging at each stage
- Graceful degradation
- Clear error messages

## Data Flow

### Complete System Flow

```
Input Files
    │
    ├─→ BPMN XML ──→ BPMNParser ──→ BPMNProcess ──┐
    │                                              │
    ├─→ Schema JSON ──→ SchemaParser ──→ FormSchema ─┤
    │                                              │
    └─→ Event JSON ──→ EventParser ──→ EventConfig ─┤
                                                   │
                        ┌──────────────────────────┘
                        │
                        ├─→ BPMNDiffAnalyzer ──→ ProcessDiff ─┐
                        │                                      │
                        └─→ ImpactAnalyzer ──→ ImpactAssessment
                                                              │
                        ┌─────────────────────────────────────┘
                        │
                        ├─→ PromptBuilder ──→ Complete Prompt
                        │
                        └─→ GeminiClient ──→ AI Response
                                              │
                        ┌─────────────────────┘
                        │
                        ├─→ OutputGenerator ──→ JSON File
                        │
                        └─→ OutputGenerator ──→ Markdown Report
```

## Key Design Patterns

### 1. Dataclass Pattern
Menggunakan Python dataclasses untuk structured data:
```python
@dataclass
class UserTask:
    id: str
    name: str
    element_type: str
    assignee: Optional[str] = None
    # ...
```

**Benefits**:
- Type safety
- Auto-generated `__init__`, `__repr__`
- Easy serialization with `to_dict()`

### 2. Builder Pattern
PromptBuilder menggunakan builder pattern:
```python
builder = PromptBuilder()
builder.set_bpmn_data(bpmn_dict)
builder.set_schema_data(schema_dict)
builder.set_event_data(event_dict)
prompt = builder.build_test_scenario_prompt(user_prompt)
```

### 3. Strategy Pattern
Different prompt strategies untuk different outputs:
- `build_test_scenario_prompt()`
- `build_impact_analysis_prompt()`
- `build_combined_prompt()`

### 4. Factory Pattern
Parsers act as factories untuk create structured objects:
```python
parser = BPMNParser()
process = parser.parse_file(path)  # Creates BPMNProcess
```

## Extensibility Points

### 1. Adding New Parsers
```python
# src/parsers/custom_parser.py
class CustomParser:
    def parse_file(self, file_path: Path) -> CustomData:
        # Implementation
        pass
```

### 2. Adding New Analyzers
```python
# src/analyzers/custom_analyzer.py
class CustomAnalyzer:
    def analyze(self, data) -> Analysis:
        # Implementation
        pass
```

### 3. Custom Output Formats
```python
# src/generators/output_generator.py
def save_xml_format(self, data):
    # Implementation
    pass
```

### 4. Custom AI Models
```python
# src/ai/custom_model_client.py
class CustomModelClient:
    def generate_content(self, prompt):
        # Implementation
        pass
```

## Testing Strategy

### Unit Tests
- Test each parser independently
- Test analyzer logic with mock data
- Test prompt building
- Test output formatting

### Integration Tests
- Test parser → analyzer flow
- Test prompt → AI → output flow
- Test error handling

### End-to-End Tests
- Test complete workflow with example files
- Test different scenarios (before only, before+after)
- Validate output format

## Performance Considerations

### 1. Prompt Optimization
- Context summarization untuk reduce token count
- Only include relevant information
- Limit flow details untuk large processes

### 2. Caching
- Cache parsed results untuk repeated use
- Cache prompts untuk similar requests

### 3. Async Operations
- Parallel parsing untuk multiple files
- Async AI requests untuk batch processing

### 4. Error Recovery
- Retry logic dengan exponential backoff
- Fallback strategies untuk AI failures
- Graceful degradation

## Security Considerations

### 1. Credentials Management
- Environment variables untuk sensitive data
- Never commit `.env` atau credentials
- Service account dengan least privilege

### 2. Input Validation
- Validate file paths
- Sanitize user input
- Check file sizes

### 3. API Security
- HTTPS untuk all API calls
- Token management
- Rate limiting awareness

## Monitoring & Logging

### Logging Levels
- **DEBUG**: Detailed flow, variable values
- **INFO**: Major steps, success messages
- **WARNING**: Recoverable issues
- **ERROR**: Failures, exceptions

### Log Format
```
2026-01-16 10:30:15 - module_name - LEVEL - Message
```

### Key Metrics
- Parsing time
- Analysis time
- AI generation time
- Total execution time
- Success rate

## Future Enhancements

### 1. Web Interface
- Flask/FastAPI backend
- Real-time progress updates
- Visual diff viewer

### 2. Database Integration
- Store analysis history
- Version control untuk test scenarios
- Analytics dashboard

### 3. CI/CD Integration
- GitHub Actions integration
- Automated regression detection
- Pull request analysis

### 4. Advanced AI Features
- Multi-model comparison
- Fine-tuned models
- Custom training data

---

**Document Version**: 1.0.0  
**Last Updated**: January 16, 2026  
**Maintained By**: Senior Python Engineer, AI Engineer, QA Automation Architect
