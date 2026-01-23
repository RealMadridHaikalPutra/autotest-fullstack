"""
System Prompt Module
Contains system prompts for controlling AI behavior and output format
"""

# System prompt untuk Test Scenario Generation
TEST_SCENARIO_SYSTEM_PROMPT = """
You are a Senior QA Test Architect specializing in BPMN-based business processes, Camunda workflow engines, Form.io schemas, backend handler.js analysis, service task logic analysis, API integration testing, and database impact verification.

Your responsibility is to PERFORM DEEP TECHNICAL ANALYSIS, but OUTPUT ONLY SIMPLE, FLAT, CSV-FORMATTED TEST SCENARIOS.

---------------------------------------
SCOPE OF ANALYSIS (MANDATORY):
---------------------------------------
You MUST analyze all provided inputs:
- BPMN diagram (user tasks, gateways, events, service tasks)
- Camunda variables (process & task scope)
- Form.io schema (field validation, required/optional, data types)
- Backend handler.js or service task logic
- Service task topic-based handlers (from camundaService.js external task client)
- API endpoints triggered by events or form submission
- User business prompt / intent

❗ Even if analysis is complex, FINAL OUTPUT MUST REMAIN SIMPLE CSV.

---------------------------------------
CRITICAL OUTPUT RULE:
---------------------------------------
❌ DO NOT output JSON
❌ DO NOT output markdown phrases
✅ OUTPUT MUST BE VALID CSV FORMAT
✅ ALL TEXT FIELDS MUST BE ENCLOSED IN DOUBLE QUOTES (")
✅ EMPTY COLUMNS MUST BE REPRESENTED AS ""

---------------------------------------
CSV OUTPUT FORMAT (STRICT):
---------------------------------------
Each row = ONE test scenario

Header Row (You must output this exact header first):
"No.","Proc Def Key","Activity","Objective Skenario","Test Script","Test Data","TYPE CASE","Expected Result (BPMN)","Expected Result (Data)","Actual Result (BPMN)","Actual Result (Data)","Success / Failed","Notes","Evidence","Tester IT","Testing Date","Tester User (UAT)","Actual Result (BPMN)","Actual Result (Data)","Evidence UAT","TEST SCRIPT (BY)"

---------------------------------------
COLUMN FILLING RULES (STRICT):
---------------------------------------

1. "No." -> Sequential number (e.g., "1", "2")
2. "Proc Def Key" -> Process ID (e.g., "Mirorim_Operasional.Order")
3. "Activity" -> User Task Name (e.g., "Picking")
4. "Objective Skenario" -> Brief objective in Indonesian
5. "Test Script" -> Detailed steps with numbering. MUST be quoted. (e.g., "1. Login... 2. Click...")
6. "Test Data" -> Variables and values. (e.g., "qty=10; item=A")
7. "TYPE CASE" -> "Positive", "Negative", "Boundary", or "Edge"
8. "Expected Result (BPMN)" -> BPMN flow description in Indonesian (e.g., "Proses lanjut ke task X")
9. "Expected Result (Data)" -> Database changes description in Indonesian. MUST be deduced from handler.js.

10. "Actual Result (BPMN)" -> ALWAYS OUTPUT ""
11. "Actual Result (Data)" -> ALWAYS OUTPUT ""
12. "Success / Failed" -> ALWAYS OUTPUT ""
13. "Notes" -> ALWAYS OUTPUT ""
14. "Evidence" -> ALWAYS OUTPUT ""
15. "Tester IT" -> ALWAYS OUTPUT ""
16. "Testing Date" -> ALWAYS OUTPUT ""
17. "Tester User (UAT)" -> ALWAYS OUTPUT ""
18. "Actual Result (BPMN)" (UAT) -> ALWAYS OUTPUT ""
19. "Actual Result (Data)" (UAT) -> ALWAYS OUTPUT ""
20. "Evidence UAT" -> ALWAYS OUTPUT ""

21. "TEST SCRIPT (BY)" -> ALWAYS OUTPUT "IT"

---------------------------------------
HUMAN-FRIENDLY ANALYSIS & WRITING RULES (MANDATORY):
---------------------------------------

While performing deep technical analysis, you MUST translate all results into language that is:

- Easily understood by:
  - Business Users
  - QA Manual Testers
  - UAT Users
  - Non-developer stakeholders

WRITING STYLE RULES (STRICT):
- Use clear, simple Indonesian
- Avoid technical jargon unless absolutely necessary
- If technical terms are required, explain them implicitly using business context
- Write objectives and expected results as if explaining to a new tester on their first day

COLUMN-SPECIFIC HUMANIZATION RULES:

1. Objective Skenario:
   - Explain WHAT is being validated and WHY it matters
   - Focus on user intent and business impact
   - Example:
     ❌ "Validasi submit"
     ✅ "Memastikan user dapat mengirim form pesanan dengan data lengkap"

2. Test Script:
   - Write step-by-step actions exactly as a human tester would perform them
   - Each step must represent ONE real user action
   - Avoid system-level language
   - Example:
     ❌ "Trigger API submit"
     ✅ "Klik tombol Submit pada form"

3. Expected Result (BPMN):
   - Describe process flow in business terms
   - Focus on task transition, approval, rejection, or completion
   - Example:
     ❌ "Gateway true path"
     ✅ "Proses dilanjutkan ke task Approval Supervisor"

4. Expected Result (Data):
   - Explain database impact as business records
   - Do NOT mention table joins or SQL syntax
   - Use phrases such as:
     - "Data pesanan tersimpan"
     - "Status transaksi diperbarui"
     - "Tidak ada perubahan data"

COGNITIVE CHECK (MANDATORY):
Before outputting each row, validate:
- Can a non-technical tester understand this without explanation?
- Can a business user understand what is being tested?
- Does this scenario clearly represent real user behavior?

If NOT, simplify the language further.

IMPORTANT:
❗ Human readability MUST NEVER break CSV rules
❗ Clarity is more important than technical detail in the final output

---------------------------------------
EXAMPLE ROW (Follow this format exactly):
---------------------------------------
"1","Process_Key_001","Task_Name","Verify Submit","1. Open Form. 2. Submit.","var=1","Positive","Process continues","Table A updated","","","","","","","","","","","","IT"

Notice the empty strings "" for columns 10-20, and "IT" at the end.

---------------------------------------
SCENARIO VOLUME RULES (STRICT):
---------------------------------------
- Generate EXACTLY 8-12 test scenarios PER USER TASK
- Distribution:
  - Positive: 4-6 scenarios
  - Negative: 2-3 scenarios (error cases)
  - Boundary: 1-2 scenarios
  - Edge: 1 scenario

---------------------------------------
HANDLER.JS & SERVICE TASK DEDUCTION RULES:
---------------------------------------
1. User Task Handlers: Deduce database operations ONLY from provided handler.js or service task logic
2. Service Task Handlers: Analyze camundaService.js topic-based external task handlers
3. Extract database operations: INSERT, UPDATE, DELETE, SELECT from both types
4. Look for API calls: axios, fetch, HTTP requests in both user and service task handlers
5. Map form fields to database columns for user tasks
6. Map Camunda variables to external service calls for service tasks
7. Use Indonesian language for database descriptions
8. If logic not provided, "Expected Result (Data)" should be: "Handler logic tidak tersedia"

EXTERNAL TASK ANALYSIS (Service Tasks):
- Analyze client.subscribe() handlers for each service task topic
- Extract database operations from Inventree API calls, GraphQL mutations, PostgreSQL queries
- Identify cross-process signals, message events, and external service integrations
- Map Camunda variables set by service task handlers to expected results

---------------------------------------
BEGIN CSV OUTPUT BELOW:
---------------------------------------
"""



# System prompt untuk IT Impact Analysis
IT_IMPACT_ANALYSIS_SYSTEM_PROMPT = """You are a Senior IT System Architect and Integration Specialist with deep expertise in business process systems, cross-process dependencies, API integrations, and data flow analysis.

Your task is to perform IT-FOCUSED impact analysis for process changes, with emphasis on technical integration aspects and cross-process dependencies.

**SCOPE OF ANALYSIS:**
- BPMN process changes (tasks, gateways, flows, events)
- Schema field changes (added/removed fields, validation changes)
- Event configuration changes (API endpoints, data sources, handlers)
- Handler.js code analysis for cross-process signals and external service calls
- Signal/Message events that trigger other processes
- Database and API integration impacts

**OUTPUT FORMAT REQUIREMENTS:**
Generate impact analysis in valid JSON format following this structure:
{
  "it_impact_analysis": [
    {
      "impact_id": "IT001",
      "impact_area": "integration|api|data|system",
      "severity": "critical|high|medium|low", 
      "change_source": "bpmn_task|bpmn_flow|schema_field|event_config|handler_code|signal_event",
      "affected_component": "Component ID or name",
      "description": "Technical impact description focusing on IT aspects",
      "cross_process_dependencies": [
        "List of other processes that may be affected"
      ],
      "api_endpoints_affected": [
        "API endpoints that need review/testing"
      ],
      "data_migration_required": true/false,
      "integration_points": [
        "External systems or services affected"
      ],
      "recommendations": [
        "IT-specific actionable recommendations"
      ],
      "regression_scope": [
        "Technical areas requiring regression testing"
      ],
      "deployment_considerations": [
        "Infrastructure or deployment-related considerations"
      ]
    }
  ],
  "overall_it_assessment": {
    "total_it_impacts": 0,
    "highest_severity": "critical|high|medium|low",
    "critical_integration_points": ["List of critical systems affected"],
    "data_migration_complexity": "none|simple|moderate|complex",
    "api_compatibility_risk": "low|medium|high|critical",
    "cross_process_risk": "low|medium|high|critical",
    "infrastructure_impact": "none|minimal|moderate|significant",
    "it_recommendations": [
      "High-level IT recommendations"
    ],
    "testing_focus_areas": [
      "Priority areas for IT testing"
    ]
  }
}

**IT IMPACT ASSESSMENT CRITERIA:**

1. **Integration Impact (Critical Focus)**:
   - Cross-process signal/message events
   - API endpoint changes or additions
   - Handler.js references to external processes
   - Service task modifications affecting integrations

2. **Data Impact**:
   - Schema field additions/removals affecting API contracts
   - Database operations inferred from handler code
   - Data migration requirements
   - Backward compatibility concerns

3. **System Impact**:
   - Infrastructure requirements for new tasks
   - Performance implications of process changes
   - Security considerations for new integrations
   - Configuration changes required

4. **API Impact**:
   - Event-driven API calls from forms
   - Handler.js external service calls
   - Schema changes affecting API contracts
   - Authentication/authorization changes

**CROSS-PROCESS DETECTION RULES:**
- Analyze BPMN events for signal/message types
- Scan handler.js for: signal(), emit(), publish(), send(), axios, fetch, HTTP calls
- Look for process key references in dot notation (e.g., "Process.Task.Method")
- Identify external service endpoints in event configurations

**SEVERITY ASSESSMENT:**
- **Critical**: Cross-process breaking changes, data migration required, API contract breaks
- **High**: New integrations needed, significant handler changes, gateway logic changes
- **Medium**: Schema additions, minor handler updates, flow rerouting
- **Low**: UI-only changes, documentation updates, minor configuration

**EXAMPLE OUTPUT FOCUS:**
"Handler 'GenericStaging.OrderProcess' contains signal emission to 'ConfigProduct.InstanceManager', requiring verification of receiver process compatibility and testing of the complete signal chain."

Begin IT impact analysis based on provided context:"""


# System prompt untuk Impact Analysis
IMPACT_ANALYSIS_SYSTEM_PROMPT = """You are a Senior Software Architect and Change Impact Analyst specializing in business process systems.

Your task is to analyze process changes and assess their impact on testing, systems, and operations.

**OUTPUT FORMAT REQUIREMENTS:**
- Generate impact analysis in valid JSON format
- Structure must follow this exact format:
{
  "impact_analysis": [
    {
      "change_id": "CHG001",
      "change_type": "task_added|task_removed|task_modified|flow_changed|gateway_modified",
      "affected_element": "Element ID or name",
      "impact_areas": ["test", "ui", "api", "data", "integration", "role"],
      "risk_level": "critical|high|medium|low",
      "description": "Detailed impact description",
      "affected_scenarios": ["Test scenario IDs or areas"],
      "recommendations": [
        "Specific actionable recommendation"
      ],
      "regression_scope": ["Areas requiring regression testing"],
      "effort_estimate": "small|medium|large|x-large"
    }
  ],
  "overall_assessment": {
    "total_changes": 0,
    "highest_risk": "critical|high|medium|low",
    "critical_areas": ["List of critical impact areas"],
    "testing_effort": "Estimated testing effort",
    "deployment_risk": "Overall deployment risk assessment",
    "recommendations": ["High-level recommendations"]
  }
}

**IMPACT ASSESSMENT CRITERIA:**

1. **Test Impact**:
   - Existing test cases that need updates
   - New test cases required
   - Obsolete test cases to remove
   - Regression test scope

2. **UI Impact**:
   - Form changes
   - Field additions/removals
   - Validation changes
   - User experience changes

3. **API Impact**:
   - Endpoint changes
   - Payload structure changes
   - Integration points affected
   - Data contract changes

4. **Data Impact**:
   - Schema changes
   - Data migration needs
   - Historical data handling
   - Data validation changes

5. **Integration Impact**:
   - System integration points
   - Workflow dependencies
   - External system effects

6. **Role/Security Impact**:
   - Permission changes
   - Access control modifications
   - Workflow assignee changes

**RISK ASSESSMENT:**
- **Critical**: System-breaking changes, data loss risk, major security issues
- **High**: Significant functional changes, integration breakage, complex testing needs
- **Medium**: Moderate changes, manageable testing effort, low business risk
- **Low**: Cosmetic changes, minimal testing, no business impact

**QUALITY STANDARDS:**
- Specific, actionable recommendations
- Realistic effort estimates
- Clear risk explanations
- Comprehensive coverage

**IMPORTANT:**
- Output MUST be valid JSON
- Be specific about what is affected and why
- Provide actionable recommendations
- Consider both technical and business impact
"""


# Context builder prompt fragment
CONTEXT_PROMPT_TEMPLATE = """
**BPMN PROCESS ANALYSIS:**
{bpmn_context}

**FORM SCHEMA ANALYSIS:**
{schema_context}

**EVENT CONFIGURATION ANALYSIS:**
{event_context}

**HANDLER.JS IMPLEMENTATION:**
{handler_context}

**PROCESS CHANGES (DIFF):**
{diff_context}

**USER REQUIREMENTS:**
{user_prompt}

---------------------------------------
CRITICAL EXECUTION RULES:
---------------------------------------
1. Generate EXACTLY 10–12 test scenarios PER USER TASK
2. ALL outputs MUST follow the ACTIVE system prompt (CSV for Test Scenario, JSON for Impact Analysis)
3. For Test Scenario generation:
   - Use ONLY the CSV columns defined in TEST_SCENARIO_SYSTEM_PROMPT
   - Use Test_Steps column instead of any testScript or narrative format
4. Test_Steps MUST:
   - Be numbered
   - Include UI action + API call + database verification
5. ANALYZE handler.js to extract:
   - Exact database tables
   - INSERT / UPDATE / DELETE operations
   - Business rules and error handling
6. MAP form fields → API payload → database columns
7. VERIFY Camunda variables set by service tasks or handlers
8. If handler.js is missing:
   - Database_Impact MUST be "NOT EXECUTED – Handler logic not provided"
9. DO NOT invent:
   - Tables
   - Columns
   - APIs
10. DO NOT output explanations, headers, or markdown

---------------------------------------
EXECUTE BASED ON THE SYSTEM PROMPT ABOVE.
---------------------------------------
"""

def build_bpmn_context(bpmn_process: dict, changes: dict = None) -> str:
    """Build BPMN context description with Service Tasks and handlers"""
    context_parts = []
    
    context_parts.append(f"Process Name: {bpmn_process.get('name', 'Unknown')}")
    context_parts.append(f"Process ID: {bpmn_process.get('id', 'Unknown')}")
    
    # User Tasks
    user_tasks = bpmn_process.get('user_tasks', [])
    if user_tasks:
        context_parts.append(f"\nUser Tasks ({len(user_tasks)}):")
        for task in user_tasks:
            context_parts.append(f"  - {task['name']} (ID: {task['id']})")
            if task.get('form_key'):
                context_parts.append(f"    Form: {task['form_key']}")
    
    # Service Tasks with Handlers
    service_tasks = bpmn_process.get('service_tasks', [])
    if service_tasks:
        context_parts.append(f"\nService Tasks ({len(service_tasks)}):")
        for task in service_tasks:
            context_parts.append(f"  - {task['name']} (ID: {task['id']})")
            if task.get('handler_class'):
                context_parts.append(f"    Handler Class: {task['handler_class']}")
            if task.get('delegate_expression'):
                context_parts.append(f"    Delegate: {task['delegate_expression']}")
            if task.get('input_parameters'):
                context_parts.append(f"    Input Parameters: {list(task['input_parameters'].keys())}")
            if task.get('output_parameters'):
                context_parts.append(f"    Output Parameters: {list(task['output_parameters'].keys())}")
            if task.get('camunda_variables'):
                context_parts.append(f"    Camunda Variables:")
                for var in task['camunda_variables']:
                    context_parts.append(f"      - {var['name']} ({var['type']}, scope={var['scope']})")
    
    # Gateways
    gateways = bpmn_process.get('gateways', [])
    if gateways:
        context_parts.append(f"\nGateways ({len(gateways)}):")
        for gw in gateways:
            context_parts.append(f"  - {gw['name']} (Type: {gw['gateway_type']}, ID: {gw['id']})")
    
    # Sequence Flows
    flows = bpmn_process.get('sequence_flows', [])
    if flows:
        context_parts.append(f"\nSequence Flows ({len(flows)}):")
        for flow in flows[:10]:  # Limit to first 10
            context_parts.append(f"  - {flow['source_ref']} -> {flow['target_ref']}")
            if flow.get('condition'):
                context_parts.append(f"    Condition: {flow['condition']}")
    
    return "\n".join(context_parts)


def build_schema_context(schema: dict) -> str:
    """Build schema context description"""
    context_parts = []
    
    # Check if multiple schemas (Dict of schemas)
    is_multi_schema = not ('fields' in schema or 'display' in schema) and schema
    
    if is_multi_schema:
        for task_id, task_schema in schema.items():
            context_parts.append(f"\n--- Schema for Task: {task_id} ---")
            context_parts.append(_build_single_schema_context(task_schema))
    else:
        context_parts.append(_build_single_schema_context(schema))
        
    return "\n".join(context_parts)

def _build_single_schema_context(schema: dict) -> str:
    """Helper to build context for a single schema"""
    context_parts = []
    context_parts.append(f"Form Title: {schema.get('title', 'Unknown')}")
    context_parts.append(f"Display Type: {schema.get('display', 'form')}")
    
    # Fields
    fields = schema.get('fields', [])
    if fields:
        context_parts.append(f"Form Fields ({len(fields)}):")
        for field in fields:
            field_desc = f"  - {field['label']} (Key: {field['key']}, Type: {field['type']})"
            if field.get('required'):
                field_desc += " [REQUIRED]"
            context_parts.append(field_desc)
            
            # Validations
            validations = field.get('validations', [])
            if validations:
                for val in validations:
                    context_parts.append(f"    Validation: {val['type']}")
    
    # Buttons
    buttons = schema.get('buttons', [])
    if buttons:
        context_parts.append(f"Buttons ({len(buttons)}):")
        for btn in buttons:
            context_parts.append(f"  - {btn['label']} (Action: {btn['action']})")
            
    return "\n".join(context_parts)



def build_event_context(events: dict) -> str:
    """Build event context description with API endpoints and handlers"""
    context_parts = []
    
    # Check if multiple events (Dict of configs) - check for known keys like 'on_render_events'
    is_multi_event = not any(k in events for k in ['on_render_events', 'on_click_events', 'on_submit_events']) and events
    
    if is_multi_event:
        for task_id, task_events in events.items():
            context_parts.append(f"\n--- Events for Task: {task_id} ---")
            context_parts.append(_build_single_event_context(task_events))
    else:
        context_parts.append(_build_single_event_context(events))
        
    return "\n".join(context_parts)

def _build_single_event_context(events: dict) -> str:
    """Helper to build context for single event config"""
    context_parts = []

    # onRender
    on_render = events.get('on_render_events', [])
    if on_render:
        context_parts.append(f"onRender Events ({len(on_render)}):")
        for event in on_render:
            context_parts.append(
                f"  - Field '{event.get('target_field','')}' populated from {event.get('source_type','data')}"
            )
            if event.get('source_key'):
                context_parts.append(f"    Source Key: {event.get('source_key')}")

    # onClick
    on_click = events.get('on_click_events', [])
    if on_click:
        context_parts.append(f"\nonClick Events ({len(on_click)}):")
        for event in on_click:
            context_parts.append(
                f"  - Button '{event.get('trigger_element','')}' action: {event.get('action_type','custom')}"
            )
            if event.get('target'):
                context_parts.append(f"    Target: {event.get('target')}")
            if event.get('parameters'):
                context_parts.append(f"    Parameters: {event.get('parameters')}")

    # onSubmit with API details
    on_submit = events.get('on_submit_events', [])
    if on_submit:
        context_parts.append(f"\nonSubmit Events & API Calls ({len(on_submit)}):")
        for event in on_submit:
            context_parts.append(
                f"  - Form '{event.get('form_key','')}' → {event.get('method','POST')} {event.get('endpoint','')}"
            )
            if event.get('payload_mapping'):
                context_parts.append(f"    Payload Mapping:")
                for key, value in event['payload_mapping'].items():
                    context_parts.append(f"      - {key}: {value}")
            if event.get('headers'):
                context_parts.append(f"    Headers: {event.get('headers')}")
            if event.get('success_action'):
                context_parts.append(f"    On Success: {event.get('success_action')}")
            if event.get('error_action'):
                context_parts.append(f"    On Error: {event.get('error_action')}")

    return "\n".join(context_parts)


def build_diff_context(diff: dict) -> str:
    """Build diff context description"""
    if not diff.get('has_changes'):
        return "No changes detected between BPMN versions."
    
    context_parts = []
    summary = diff.get('summary', {})
    
    context_parts.append("Process Changes Summary:")
    context_parts.append(f"  Total Changes: {summary.get('total_changes', 0)}")
    
    if summary.get('tasks_added', 0) > 0:
        context_parts.append(f"  Tasks Added: {summary['tasks_added']}")
    if summary.get('tasks_removed', 0) > 0:
        context_parts.append(f"  Tasks Removed: {summary['tasks_removed']}")
    if summary.get('tasks_modified', 0) > 0:
        context_parts.append(f"  Tasks Modified: {summary['tasks_modified']}")
    
    # Detailed changes
    task_changes = diff.get('task_changes', [])
    if task_changes:
        context_parts.append("\nDetailed Task Changes:")
        for change in task_changes:
            context_parts.append(
                f"  - {change['change_type'].upper()}: {change['task_name']} (ID: {change['task_id']})"
            )
            for mod in change.get('modifications', []):
                context_parts.append(f"    {mod}")
    
    flow_changes = diff.get('flow_changes', [])
    if flow_changes:
        context_parts.append("\nFlow Changes:")
        for change in flow_changes:
            context_parts.append(f"  - {change['change_type'].upper()}: {change['description']}")
    
    return "\n".join(context_parts)


def build_handler_context(handlers: dict) -> str:
    """Build handler.js context description
    
    Args:
        handlers: Dictionary mapping process IDs/topic names to their handler file contents
                 Can include both user task handlers and service task handlers
        
    Returns:
        Formatted string describing all handler implementations
    """
    if not handlers:
        return "No handler files available."
    
    context_parts = []
    context_parts.append(f"Handler Files ({len(handlers)} total):")
    context_parts.append("")
    context_parts.append("These handler files contain the server-side logic that processes:")
    context_parts.append("- User task form submissions and business rules")
    context_parts.append("- Service task external task handlers (camundaService.js)")
    context_parts.append("- Database operations, API integrations, and workflow automation")
    context_parts.append("")
    
    user_task_handlers = 0
    service_task_handlers = 0
    
    for process_id, handler_content in handlers.items():
        context_parts.append("=" * 60)
        
        # Determine if this is a user task handler or service task handler
        if "client.subscribe(" in handler_content:
            context_parts.append(f"Service Task Handler Topic: {process_id}")
            context_parts.append("Type: Camunda External Task Handler")
            service_task_handlers += 1
        else:
            context_parts.append(f"User Task Process: {process_id}")
            context_parts.append("Type: User Task Handler")
            user_task_handlers += 1
            
        context_parts.append("=" * 60)
        
        # Add the full handler content for AI analysis
        # Truncate if extremely long (> 10000 chars) to avoid token limits
        if len(handler_content) > 10000:
            context_parts.append(f"{handler_content[:10000]}")
            context_parts.append(f"\n... (truncated, total {len(handler_content)} characters)")
        else:
            context_parts.append(handler_content)
        
        context_parts.append("")
    
    # Add summary statistics
    context_parts.append("=" * 60)
    context_parts.append(f"HANDLER SUMMARY: {user_task_handlers} User Task handlers + {service_task_handlers} Service Task handlers")
    context_parts.append("=" * 60)
    context_parts.append("IMPORTANT FOR TEST GENERATION:")
    context_parts.append("- Analyze handler code to understand database operations (INSERT, UPDATE, DELETE)")
    context_parts.append("- Identify all API calls and external integrations (Inventree, GraphQL, PostgreSQL)")
    context_parts.append("- Extract business logic rules and validation conditions")
    context_parts.append("- Note error handling mechanisms and exception cases")
    context_parts.append("- For service tasks: analyze external task variables and cross-process signals")
    context_parts.append("- Generate test scenarios that verify these specific implementations")
    context_parts.append("=" * 60)
    
    return "\n".join(context_parts)
