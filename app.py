"""
Flask Web Application for AutoTest Generator
Provides a user-friendly web interface for generating test scenarios and impact analysis
"""
import os
import sys
import json
import logging
import requests
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
import uuid

from src.main import AutoTestGenerator
from src.parsers.bpmn_parser import BPMNParser
from src.config.settings import Settings

# Configure logging with UTF-8 encoding for Windows
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
    encoding='utf-8',
    force=True
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure upload folder
UPLOAD_FOLDER = Path('uploads')
UPLOAD_FOLDER.mkdir(exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Allowed file extensions
ALLOWED_EXTENSIONS = {'xml', 'bpmn', 'json'}

# History configuration
HISTORY_FILE = Path('history.json')

def parse_camunda_service_handlers(camunda_service_content: str, service_task_topics: set, session_id: str) -> dict:
    """
    Parse camundaService.js content to extract handler logic for specific service task topics
    
    Args:
        camunda_service_content: Full content of camundaService.js file
        service_task_topics: Set of service task topic names to extract
        session_id: Session ID for logging
        
    Returns:
        Dictionary mapping topic names to their handler code
    """
    handlers = {}
    
    # Split content by lines for easier parsing
    lines = camunda_service_content.split('\n')
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Look for client.subscribe patterns
        if 'client.subscribe(' in line:
            # Extract topic name from the line
            import re
            topic_match = re.search(r'client\.subscribe\s*\(\s*["\']([^"\']+)["\']', line)
            
            if topic_match:
                topic_name = topic_match.group(1)
                
                # Check if this topic is in our required service tasks
                if topic_name in service_task_topics:
                    # Find the opening brace and collect the entire function body
                    handler_lines = [line]
                    brace_count = line.count('{') - line.count('}')
                    i += 1
                    
                    # Continue collecting lines until braces are balanced
                    while i < len(lines) and brace_count > 0:
                        current_line = lines[i]
                        handler_lines.append(current_line)
                        brace_count += current_line.count('{') - current_line.count('}')
                        i += 1
                    
                    # Join all lines to form complete handler
                    complete_handler = '\n'.join(handler_lines)
                    
                    # Clean up and format
                    clean_handler = f"""// Service Task Handler for topic: {topic_name}
{complete_handler}"""
                    
                    handlers[topic_name] = clean_handler
                    logger.info(f"Session {session_id}: Extracted handler for service task topic: {topic_name} ({len(complete_handler)} chars)")
                    
                    # Continue from current position
                    continue
        
        i += 1
    
    # Log topics that weren't found
    missing_topics = service_task_topics - set(handlers.keys())
    if missing_topics:
        logger.warning(f"Session {session_id}: Could not find handlers for service task topics: {missing_topics}")
        
        # For debugging, log available topics found in the file
        available_topics = set()
        for line in lines:
            if 'client.subscribe(' in line:
                import re
                topic_match = re.search(r'client\.subscribe\s*\(\s*["\']([^"\']+)["\']', line)
                if topic_match:
                    available_topics.add(topic_match.group(1))
        
        logger.debug(f"Session {session_id}: Available topics in camundaService.js: {available_topics}")
    
    return handlers

def load_history():
    """Load test scenario history from file"""
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_history_entry(entry):
    """Save a new history entry"""
    history = load_history()
    
    # Add timestamp if not present
    if 'timestamp' not in entry:
        entry['timestamp'] = datetime.now().isoformat()
    
    # Insert at the beginning (newest first)
    history.insert(0, entry)
    
    # Keep only the last 100 entries
    history = history[:100]
    
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except IOError as e:
        logger.error(f"Failed to save history: {e}")

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_extension(filename):
    """Get file extension"""
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

@app.route('/')
def index():
    """Home page with upload form"""
    return render_template('index.html')

@app.route('/history')
def history():
    """Display test scenario history"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = 10  # Show 10 entries per page
        
        history_data = load_history()
        
        # Calculate pagination
        total = len(history_data)
        start = (page - 1) * per_page
        end = start + per_page
        entries = history_data[start:end]
        
        # Calculate pagination info
        has_prev = page > 1
        has_next = end < total
        prev_num = page - 1 if has_prev else None
        next_num = page + 1 if has_next else None
        
        return render_template('history.html', 
                             entries=entries, 
                             page=page,
                             per_page=per_page,
                             total=total,
                             has_prev=has_prev,
                             has_next=has_next,
                             prev_num=prev_num,
                             next_num=next_num)
    except Exception as e:
        logger.exception("Error in history endpoint")
        return render_template('error.html', error_code=500, 
                             error_message='Error loading history'), 500

@app.route('/generate', methods=['POST'])
def generate():
    """Handle test scenario generation request"""
    try:
        # Validate BPMN file (now only 'bpmn_before' is required, which represents current/recent BPMN)
        if 'bpmn_before' not in request.files:
            return jsonify({'success': False, 'error': 'BPMN file is required'}), 400
        
        # Get files and form data
        bpmn_before_file = request.files['bpmn_before']
        bpmn_after_file = request.files.get('bpmn_after')  # Optional, for backward compatibility
        
        # Validate BPMN file
        if bpmn_before_file.filename == '':
            return jsonify({'success': False, 'error': 'BPMN file is required'}), 400
        
        # Validate file type
        if not allowed_file(bpmn_before_file.filename):
            return jsonify({'success': False, 'error': 'BPMN file must be .xml or .bpmn format'}), 400
        
        # Get user prompt
        user_prompt = request.form.get('prompt', '')
        if not user_prompt:
            user_prompt = "Generate comprehensive test scenarios covering happy path, negative cases, and edge cases. Focus on validation rules and integration flows."
        
        # Create unique session ID for this generation
        session_id = str(uuid.uuid4())[:8]
        session_folder = UPLOAD_FOLDER / session_id
        session_folder.mkdir(exist_ok=True)
        
        # Save uploaded BPMN files
        bpmn_before_path = session_folder / secure_filename(bpmn_before_file.filename)
        bpmn_before_file.save(str(bpmn_before_path))
        
        # Parse BPMN to extract process IDs from user tasks
        logger.info(f"Session {session_id}: Parsing BPMN to extract process IDs...")
        parser = BPMNParser()
        bpmn_process = parser.parse_file(bpmn_before_path)
        
        # Extract unique process IDs from user tasks (using form_key or task id)
        process_ids = set()
        service_task_topics = set()  # NEW: Extract Service Task topic names
        
        for task in bpmn_process.user_tasks:
            # Try form_key first (usually contains process definition)
            if task.form_key:
                process_ids.add(task.form_key)
                logger.info(f"Session {session_id}: Found process ID from form_key: {task.form_key}")
            # Also try task id if it looks like a process definition
            if '.' in task.id and not task.id.startswith('Activity_'):
                process_ids.add(task.id)
                logger.info(f"Session {session_id}: Found process ID from task id: {task.id}")
            
        # Extract Service Task topic names for camundaService.js analysis
        for task in bpmn_process.service_tasks:
            # Extract topic name from task name or ID for camunda external task
            topic_name = None
            
            # Priority 1: Use task name if it looks like a topic
            if task.name and not any(skip in task.name.lower() for skip in ['task', 'activity', 'service']):
                topic_name = task.name.strip()
            # Priority 2: Use task ID if it doesn't start with generic patterns
            elif task.id and not task.id.startswith(('Activity_', 'ServiceTask_', 'Task_')):
                topic_name = task.id
            # Priority 3: Try to extract from implementation attribute
            elif task.implementation:
                topic_name = task.implementation
                
            if topic_name:
                service_task_topics.add(topic_name)
                logger.info(f"Session {session_id}: Found service task topic: {topic_name}")
            
            # Also extract process IDs from service tasks for schema/event fetching
            if task.handler_class and '.' in task.handler_class:
                # Extract process-like ID from handler class
                handler_parts = task.handler_class.split('.')
                if len(handler_parts) >= 3:
                    potential_process_id = '.'.join(handler_parts[-3:])  # Take last 3 parts
                    process_ids.add(potential_process_id)
                    logger.info(f"Session {session_id}: Found process ID from service task handler: {potential_process_id}")
            elif task.delegate_expression:
                # Sometimes delegate expression contains process info
                if '.' in task.delegate_expression:
                    process_ids.add(task.delegate_expression.replace('$', '').replace('{', '').replace('}', ''))
                    logger.info(f"Session {session_id}: Found process ID from delegate expression: {task.delegate_expression}")
        
        if not process_ids:
            # Use the main process ID as fallback
            process_ids.add(bpmn_process.id)
            logger.warning(f"Session {session_id}: No form_key found in user tasks, using process ID: {bpmn_process.id}")
        
        logger.info(f"Session {session_id}: Found {len(process_ids)} unique process IDs: {process_ids}")
        logger.info(f"Session {session_id}: Found {len(service_task_topics)} service task topics: {service_task_topics}")
        
        # Get API base URL from settings
        api_base = Settings.API_BASE_URL
        
        # Fetch schema and event configuration for each process ID
        # Store all configurations in multi-task format
        schemas_multi = {}
        events_multi = {}
        
        for process_id in process_ids:
            api_url = f"{api_base}?process={process_id}"
            logger.info(f"Session {session_id}: Fetching config from API: {api_url}")
            
            try:
                response = requests.get(api_url, verify=False, timeout=30)
                response.raise_for_status()
                api_data = response.json()
                
                # Validate API response structure
                if not isinstance(api_data, dict) or 'data' not in api_data:
                    logger.warning(f"Session {session_id}: Invalid API response structure for process {process_id}")
                    continue
                
                if not api_data['data'] or len(api_data['data']) == 0:
                    logger.warning(f"Session {session_id}: No configuration data for process {process_id}")
                    continue
                
                # Extract configuration from first data item
                config_data = api_data['data'][0]
                
                # Extract event_json and schema_json
                fetched_event = config_data.get('event_json')
                fetched_schema = config_data.get('schema_json')
                
                if fetched_event:
                    events_multi[process_id] = fetched_event
                    logger.info(f"Session {session_id}: Got event_json from process {process_id}")
                
                if fetched_schema:
                    schemas_multi[process_id] = fetched_schema
                    logger.info(f"Session {session_id}: Got schema_json from process {process_id}")
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Session {session_id}: API request failed for process {process_id}: {str(e)}")
                continue
            except (KeyError, IndexError, json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Session {session_id}: Failed to parse API response for process {process_id}: {str(e)}")
                continue
        
        # Check if we got any data
        if not events_multi:
            return jsonify({'success': False, 'error': 'Could not fetch event_json from API for any process ID'}), 500
        if not schemas_multi:
            return jsonify({'success': False, 'error': 'Could not fetch schema_json from API for any process ID'}), 500
            
        logger.info(f"Session {session_id}: Collected schemas for {len(schemas_multi)} processes: {list(schemas_multi.keys())}")
        logger.info(f"Session {session_id}: Collected events for {len(events_multi)} processes: {list(events_multi.keys())}")
        
        # Fetch handler.js files for each process ID from GitHub
        handler_contents = {}
        github_base_urls = [
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/main/src/public",
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/main/public",
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/master/src/public",
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/master/public"
        ]
        
        for process_id in process_ids:
            handler_found = False
            
            # Try multiple GitHub URLs and filename variations
            for github_base_url in github_base_urls:
                # Try various filename patterns
                filename_patterns = [
                    f"{process_id}/handler.js",
                    f"{process_id.replace('.', '/')}/handler.js",
                    f"{process_id.split('.')[-1]}/handler.js"  # Just the last part
                ]
                
                for filename_pattern in filename_patterns:
                    handler_url = f"{github_base_url}/{filename_pattern}"
                    logger.debug(f"Session {session_id}: Trying handler.js from: {handler_url}")
                    
                    try:
                        response = requests.get(handler_url, timeout=30)
                        if response.status_code == 200:
                            handler_contents[process_id] = response.text
                            logger.info(f"Session {session_id}: Successfully fetched handler.js for process {process_id} from {handler_url} ({len(response.text)} bytes)")
                            handler_found = True
                            break
                    except requests.exceptions.RequestException as e:
                        logger.debug(f"Session {session_id}: Failed to fetch handler.js from {handler_url}: {str(e)}")
                
                if handler_found:
                    break
            
            if not handler_found:
                logger.warning(f"Session {session_id}: handler.js not found for process {process_id} in any GitHub location")
        
        if not handler_contents:
            logger.warning(f"Session {session_id}: No handler.js files could be fetched from GitHub")
        else:
            logger.info(f"Session {session_id}: Fetched {len(handler_contents)} handler.js files: {list(handler_contents.keys())}")
        
        # Fetch camundaService.js for Service Task analysis
        service_task_handlers = {}
        if service_task_topics:
            logger.info(f"Session {session_id}: Fetching camundaService.js for service task analysis...")
            camunda_service_urls = [
                "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/main/src/utils/camunda/camundaService.js",
                "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/master/src/utils/camunda/camundaService.js"
            ]
            
            camunda_service_content = None
            for camunda_url in camunda_service_urls:
                try:
                    logger.debug(f"Session {session_id}: Trying to fetch camundaService.js from: {camunda_url}")
                    response = requests.get(camunda_url, timeout=30)
                    if response.status_code == 200:
                        camunda_service_content = response.text
                        logger.info(f"Session {session_id}: Successfully fetched camundaService.js ({len(response.text)} bytes)")
                        break
                except requests.exceptions.RequestException as e:
                    logger.debug(f"Session {session_id}: Failed to fetch camundaService.js from {camunda_url}: {str(e)}")
            
            if camunda_service_content:
                # Parse service task handlers from camundaService.js
                service_task_handlers = parse_camunda_service_handlers(camunda_service_content, service_task_topics, session_id)
                logger.info(f"Session {session_id}: Parsed {len(service_task_handlers)} service task handlers: {list(service_task_handlers.keys())}")
            else:
                logger.warning(f"Session {session_id}: Could not fetch camundaService.js from GitHub")
        
        # Save to temporary JSON files in multi-task format
        schema_path = session_folder / 'schema.json'
        with open(schema_path, 'w', encoding='utf-8') as f:
            json.dump(schemas_multi, f, indent=2, ensure_ascii=False)
        
        event_path = session_folder / 'event.json'
        with open(event_path, 'w', encoding='utf-8') as f:
            json.dump(events_multi, f, indent=2, ensure_ascii=False)
        
        # Save handler.js contents to file (combine both user task handlers and service task handlers)
        handler_path = None
        combined_handlers = {}
        combined_handlers.update(handler_contents)  # User task handlers
        combined_handlers.update(service_task_handlers)  # Service task handlers
        
        if combined_handlers:
            handler_path = session_folder / 'handlers.json'
            with open(handler_path, 'w', encoding='utf-8') as f:
                json.dump(combined_handlers, f, indent=2, ensure_ascii=False)
            logger.info(f"Session {session_id}: Combined handler data saved successfully ({len(handler_contents)} user task + {len(service_task_handlers)} service task handlers)")
        elif handler_contents:
            # Fallback to only user task handlers
            handler_path = session_folder / 'handlers.json'
            with open(handler_path, 'w', encoding='utf-8') as f:
                json.dump(handler_contents, f, indent=2, ensure_ascii=False)
            logger.info(f"Session {session_id}: Handler data saved successfully")
        
        logger.info(f"Session {session_id}: Schema and event data saved successfully")
        
        bpmn_after_path = None
        if bpmn_after_file and bpmn_after_file.filename != '':
            if allowed_file(bpmn_after_file.filename):
                bpmn_after_path = session_folder / secure_filename(bpmn_after_file.filename)
                bpmn_after_file.save(str(bpmn_after_path))
        
        logger.info(f"Session {session_id}: Files uploaded successfully")
        
        # Initialize generator
        generator = AutoTestGenerator()
        
        # Generate test scenarios and impact analysis
        logger.info(f"Session {session_id}: Starting generation...")
        result = generator.generate(
            bpmn_before_path=str(bpmn_before_path),
            bpmn_after_path=str(bpmn_after_path) if bpmn_after_path else None,
            schema_path=str(schema_path),
            event_path=str(event_path),
            handler_path=str(handler_path) if handler_path else None,
            user_prompt=user_prompt,
            output_file=f'session_{session_id}_results.json',
            generate_markdown=True
        )
        
        if result['success']:
            logger.info(f"Session {session_id}: Generation successful")
            
            # Prepare response
            response_data = {
                'success': True,
                'session_id': session_id,
                'test_scenarios': result['test_scenarios'],
                'impact_analysis': result['impact_analysis'],
                'output_files': result['output_files'],
                'metadata': result['metadata'],
                'summary': {
                    'total_scenarios': len(result['test_scenarios']),
                    'by_category': {},
                    'by_priority': {}
                }
            }
            
            # Calculate summary
            for scenario in result['test_scenarios']:
                cat = scenario.get('category', 'unknown')
                pri = scenario.get('priority', 'unknown')
                response_data['summary']['by_category'][cat] = response_data['summary']['by_category'].get(cat, 0) + 1
                response_data['summary']['by_priority'][pri] = response_data['summary']['by_priority'].get(pri, 0) + 1
            
            # Save to history
            history_entry = {
                'session_id': session_id,
                'timestamp': datetime.now().isoformat(),
                'status': 'completed',
                'bpmn_filename': secure_filename(bpmn_before_file.filename),
                'process_ids': list(process_ids),
                'prompt': user_prompt,
                'results': {
                    'test_scenarios_count': len(result['test_scenarios']),
                    'impact_analysis_count': len(result.get('impact_analysis', [])),
                    'file_size': os.path.getsize(Path('output') / f'session_{session_id}_results.json') if (Path('output') / f'session_{session_id}_results.json').exists() else 0
                },
                'output_file': f'session_{session_id}_results.json'
            }
            save_history_entry(history_entry)
            
            return jsonify(response_data)
        else:
            logger.error(f"Session {session_id}: Generation failed - {result.get('error')}")
            
            # Save failed attempt to history
            history_entry = {
                'session_id': session_id,
                'timestamp': datetime.now().isoformat(),
                'status': 'failed',
                'bpmn_filename': secure_filename(bpmn_before_file.filename),
                'process_ids': list(process_ids) if 'process_ids' in locals() else [],
                'prompt': user_prompt,
                'error': result.get('error', 'Unknown error occurred')
            }
            save_history_entry(history_entry)
            
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error occurred')
            }), 500
    
    except Exception as e:
        logger.exception("Error in generate endpoint")
        
        # Try to save error to history if we have session info
        try:
            if 'session_id' in locals() and 'user_prompt' in locals():
                history_entry = {
                    'session_id': session_id,
                    'timestamp': datetime.now().isoformat(),
                    'status': 'failed',
                    'bpmn_filename': secure_filename(bpmn_before_file.filename) if 'bpmn_before_file' in locals() else 'unknown',
                    'process_ids': list(process_ids) if 'process_ids' in locals() else [],
                    'prompt': user_prompt,
                    'error': f'Server error: {str(e)}'
                }
                save_history_entry(history_entry)
        except:
            pass  # Don't let history saving errors affect the main error response
            
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/results/<session_id>')
def results(session_id):
    """Display results page"""
    return render_template('results.html', session_id=session_id)

@app.route('/it_impact')
def it_impact_index():
    """Display IT configuration impact analyzer main page"""
    return render_template('it_impact.html')

@app.route('/analyze-configuration', methods=['POST'])
def analyze_configuration():
    """Handle configuration impact analysis request"""
    try:
        # Validate BPMN before file
        if 'bpmn_before' not in request.files:
            return jsonify({'success': False, 'error': 'BPMN Before file is required'}), 400
        
        bpmn_before_file = request.files['bpmn_before']
        if bpmn_before_file.filename == '':
            return jsonify({'success': False, 'error': 'BPMN Before file is required'}), 400
        
        if not allowed_file(bpmn_before_file.filename):
            return jsonify({'success': False, 'error': 'BPMN file must be .xml or .bpmn format'}), 400
        
        # Get optional BPMN after file
        bpmn_after_file = request.files.get('bpmn_after')
        
        # Get form data
        event_binding = request.form.get('event_binding', 'auto')
        schema_binding = request.form.get('schema_binding', 'auto')
        handler_binding = request.form.get('handler_binding', 'auto')
        user_prompt = request.form.get('prompt', 'Analyze configuration impact between BPMN versions')
        
        # Create unique session ID
        session_id = str(uuid.uuid4())[:8]
        session_folder = UPLOAD_FOLDER / session_id
        session_folder.mkdir(exist_ok=True)
        
        # Save BPMN files
        bpmn_before_path = session_folder / secure_filename(bpmn_before_file.filename)
        bpmn_before_file.save(str(bpmn_before_path))
        
        bpmn_after_path = None
        if bpmn_after_file and bpmn_after_file.filename != '' and allowed_file(bpmn_after_file.filename):
            bpmn_after_path = session_folder / secure_filename(bpmn_after_file.filename)
            bpmn_after_file.save(str(bpmn_after_path))
        
        logger.info(f"Configuration Analysis Session {session_id}: Starting analysis...")
        logger.info(f"Session {session_id}: BPMN Before: {bpmn_before_file.filename}")
        logger.info(f"Session {session_id}: BPMN After: {bpmn_after_file.filename if bpmn_after_file else 'None'}")
        logger.info(f"Session {session_id}: Bindings - Event: {event_binding}, Schema: {schema_binding}, Handler: {handler_binding}")
        
        # Parse BPMN files to get process IDs
        parser = BPMNParser()
        bpmn_before_process = parser.parse_file(bpmn_before_path)
        
        bpmn_after_process = None
        if bpmn_after_path:
            bpmn_after_process = parser.parse_file(bpmn_after_path)
        
        # Determine which BPMN to use for configuration fetching based on bindings
        target_bpmn = bpmn_before_process
        if event_binding == 'after' or schema_binding == 'after' or handler_binding == 'after':
            if bpmn_after_process:
                target_bpmn = bpmn_after_process
            else:
                logger.warning(f"Session {session_id}: After binding requested but no BPMN After provided, using Before")
        
        # Extract process IDs from target BPMN
        process_ids = set()
        for task in target_bpmn.user_tasks:
            if task.form_key:
                process_ids.add(task.form_key)
            if '.' in task.id and not task.id.startswith('Activity_'):
                process_ids.add(task.id)
        
        for task in target_bpmn.service_tasks:
            if task.handler_class and '.' in task.handler_class:
                handler_parts = task.handler_class.split('.')
                if len(handler_parts) >= 3:
                    potential_process_id = '.'.join(handler_parts[-3:])
                    process_ids.add(potential_process_id)
        
        if not process_ids:
            process_ids.add(target_bpmn.id)
        
        logger.info(f"Session {session_id}: Found {len(process_ids)} unique process IDs: {process_ids}")
        
        # Fetch configurations from API
        api_base = Settings.API_BASE_URL
        schemas_multi = {}
        events_multi = {}
        handler_contents = {}
        
        # Fetch schema and event configurations
        for process_id in process_ids:
            api_url = f"{api_base}?process={process_id}"
            logger.info(f"Session {session_id}: Fetching config from API: {api_url}")
            
            try:
                response = requests.get(api_url, verify=False, timeout=30)
                response.raise_for_status()
                api_data = response.json()
                
                if isinstance(api_data, dict) and 'data' in api_data and api_data['data']:
                    config_data = api_data['data'][0]
                    
                    fetched_event = config_data.get('event_json')
                    fetched_schema = config_data.get('schema_json')
                    
                    if fetched_event:
                        events_multi[process_id] = fetched_event
                        logger.info(f"Session {session_id}: Got event_json from process {process_id}")
                    
                    if fetched_schema:
                        schemas_multi[process_id] = fetched_schema
                        logger.info(f"Session {session_id}: Got schema_json from process {process_id}")
                        
            except Exception as e:
                logger.warning(f"Session {session_id}: API request failed for process {process_id}: {str(e)}")
                continue
        
        # Fetch handler.js files from GitHub (simplified)
        github_base_urls = [
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/main/src/public",
            "https://raw.githubusercontent.com/TmtechSocial/bandungbackend/main/public"
        ]
        
        for process_id in process_ids:
            for github_base_url in github_base_urls:
                handler_url = f"{github_base_url}/{process_id}/handler.js"
                try:
                    response = requests.get(handler_url, timeout=30)
                    if response.status_code == 200:
                        handler_contents[process_id] = response.text
                        logger.info(f"Session {session_id}: Fetched handler.js for {process_id}")
                        break
                except:
                    continue
        
        # Save configuration files
        schema_path = session_folder / 'schema.json'
        with open(schema_path, 'w', encoding='utf-8') as f:
            json.dump(schemas_multi, f, indent=2, ensure_ascii=False)
        
        event_path = session_folder / 'event.json'
        with open(event_path, 'w', encoding='utf-8') as f:
            json.dump(events_multi, f, indent=2, ensure_ascii=False)
        
        handler_path = None
        if handler_contents:
            handler_path = session_folder / 'handlers.json'
            with open(handler_path, 'w', encoding='utf-8') as f:
                json.dump(handler_contents, f, indent=2, ensure_ascii=False)
        
        # Initialize generator with comprehensive IT analysis focus
        generator = AutoTestGenerator()
        
        # Determine schema/event paths for before/after comparison
        schema_before_path = schema_path if schema_binding in ['before', 'auto'] else None
        schema_after_path = schema_path if schema_binding in ['after', 'auto'] else None
        event_before_path = event_path if event_binding in ['before', 'auto'] else None
        event_after_path = event_path if event_binding in ['after', 'auto'] else None
        
        # Generate comprehensive IT impact analysis
        result = generator.generate_comprehensive_it_impact(
            bpmn_before_path=str(bpmn_before_path),
            bpmn_after_path=str(bpmn_after_path) if bpmn_after_path else None,
            schema_before_path=str(schema_before_path) if schema_before_path else None,
            schema_after_path=str(schema_after_path) if schema_after_path else None,
            event_before_path=str(event_before_path) if event_before_path else None,
            event_after_path=str(event_after_path) if event_after_path else None,
            handler_files=handler_contents,
            user_prompt=user_prompt
        )
        
        if result['success']:
            logger.info(f"Configuration Analysis Session {session_id}: Comprehensive IT analysis completed successfully")
            
            # Get the comprehensive assessment
            comprehensive_assessment = result.get('comprehensive_assessment', {})
            
            # Process results for configuration-focused response
            analysis_result = {
                'success': True,
                'session_id': session_id,
                'analysis_type': 'comprehensive_it_impact',
                'comprehensive_assessment': comprehensive_assessment,
                'summary': {
                    'total_component_impacts': len(comprehensive_assessment.get('component_impacts', [])),
                    'total_technical_impacts': len(comprehensive_assessment.get('technical_impacts', [])),
                    'total_risks': len(comprehensive_assessment.get('identified_risks', [])),
                    'total_mitigation_strategies': len(comprehensive_assessment.get('mitigation_strategies', [])),
                    'total_post_deploy_checks': len(comprehensive_assessment.get('post_deploy_checks', [])),
                    'overall_risk_level': comprehensive_assessment.get('overall_risk_level', 'unknown'),
                    'confidence_level': comprehensive_assessment.get('confidence_assessment', {}).get('level', 'unknown'),
                    'deployment_ready': comprehensive_assessment.get('readiness_for_deployment', False)
                },
                'metadata': result.get('metadata', {})
            }
            
            # Save to history
            history_entry = {
                'session_id': session_id,
                'timestamp': datetime.now().isoformat(),
                'status': 'completed',
                'analysis_type': 'comprehensive_it_impact',
                'bpmn_before_filename': secure_filename(bpmn_before_file.filename),
                'bpmn_after_filename': secure_filename(bpmn_after_file.filename) if bpmn_after_file else None,
                'bindings': {
                    'event': event_binding,
                    'schema': schema_binding,
                    'handler': handler_binding
                },
                'prompt': user_prompt,
                'results': {
                    'component_impacts': analysis_result['summary']['total_component_impacts'],
                    'technical_impacts': analysis_result['summary']['total_technical_impacts'],
                    'risks_identified': analysis_result['summary']['total_risks'],
                    'overall_risk_level': analysis_result['summary']['overall_risk_level'],
                    'confidence_level': analysis_result['summary']['confidence_level']
                }
            }
            save_history_entry(history_entry)
            
            return jsonify(analysis_result)
        else:
            logger.error(f"Configuration Analysis Session {session_id}: Comprehensive IT analysis failed - {result.get('error')}")
            return jsonify({
                'success': False,
                'error': result.get('error', 'Comprehensive IT impact analysis failed')
            }), 500
    
    except Exception as e:
        logger.exception("Error in analyze_configuration endpoint")
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/it-impact/<session_id>')
def it_impact(session_id):
    """Display IT impact analysis page"""
    return render_template('it_impact.html', session_id=session_id)

@app.route('/download/<file_type>/<session_id>')
def download(file_type, session_id):
    """Download result files"""
    try:
        output_dir = Path('output')
        
        if file_type == 'json':
            filename = f'session_{session_id}_results.json'
        elif file_type == 'markdown':
            filename = f'session_{session_id}_results.md'
        else:
            return jsonify({'error': 'Invalid file type'}), 400
        
        file_path = output_dir / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.exception("Error in download endpoint")
        return jsonify({'error': str(e)}), 500

@app.route('/download_file/<filename>')
def download_file(filename):
    """Download file by filename (for history page)"""
    try:
        output_dir = Path('output')
        file_path = output_dir / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.exception("Error in download_file endpoint")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions')
def get_sessions():
    """Get list of all sessions for selection"""
    try:
        history_data = load_history()
        # Filter only completed sessions
        completed_sessions = [
            entry for entry in history_data 
            if entry.get('status') == 'completed' and entry.get('session_id')
        ]
        return jsonify(completed_sessions)
    except Exception as e:
        logger.exception("Error in get_sessions endpoint")
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/<session_id>')
def get_session_data(session_id):
    """Get session data (for AJAX requests)"""
    try:
        output_dir = Path('output')
        json_file = output_dir / f'session_{session_id}_results.json'
        
        if not json_file.exists():
            return jsonify({'error': 'Session not found'}), 404
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Normalize IT impact fields for frontend compatibility
        impact = data.get('impact_analysis', {})
        # Provide both legacy and new keys
        data['it_impact_analysis'] = {
            'impact_areas': impact.get('it_assessment', {}).get('impact_areas', impact.get('it_impacts', [])),
            'test_recommendations': impact.get('it_assessment', {}).get('it_recommendations', impact.get('it_assessment', {}).get('testing_focus_areas', [])),
            'regression_scope': impact.get('it_assessment', {}).get('regression_scope', impact.get('it_assessment', {}).get('regression_scope', [])),
            'migration_notes': impact.get('it_assessment', {}).get('migration_notes', impact.get('it_assessment', {}).get('migration_notes', [])),
            'change_summary': impact.get('it_assessment', {}).get('change_summary', impact.get('it_assessment', {}).get('summary', '')),
            'overall_risk_level': impact.get('it_assessment', {}).get('highest_severity', impact.get('it_assessment', {}).get('overall_risk_level', 'low'))
        }

        return jsonify(data)
    
    except Exception as e:
        logger.exception("Error in get_session_data endpoint")
        return jsonify({'error': str(e)}), 500
@app.route('/api/it-impact/<session_id>')
def get_it_impact_data(session_id):
    """Get IT impact analysis data for a session"""
    try:
        output_dir = Path('output')
        json_file = output_dir / f'session_{session_id}_results.json'
        
        if not json_file.exists():
            return jsonify({'error': 'Session not found'}), 404
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract IT impact analysis
        impact_analysis = data.get('impact_analysis', {})
        it_impacts = impact_analysis.get('it_impacts', [])
        it_assessment = impact_analysis.get('it_assessment', {})
        
        return jsonify({
            'it_impacts': it_impacts,
            'it_assessment': it_assessment,
            'session_id': session_id
        })
    
    except Exception as e:
        logger.exception("Error in get_it_impact_data endpoint")
        return jsonify({'error': 'Failed to load IT impact data'}), 500
@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/status')
def status():
    """System status page"""
    return render_template('status.html')

@app.errorhandler(404)
def not_found(error):
    """Handle 404 error"""
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Not found'}), 404
    return render_template('error.html', error_code=404, error_message=None), 404

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    if request.path.startswith('/api/') or request.is_json:
        return jsonify({
            'success': False,
            'error': 'File too large. Maximum file size is 16MB.'
        }), 413
    return render_template('error.html', error_code=413, 
                         error_message='File too large. Maximum file size is 16MB per file.'), 413

@app.errorhandler(500)
def internal_server_error(error):
    """Handle internal server error"""
    logger.exception("Internal server error")
    if request.path.startswith('/api/') or request.is_json:
        return jsonify({
            'success': False,
            'error': 'Internal server error. Please try again.'
        }), 500
    return render_template('error.html', error_code=500, 
                         error_message='An unexpected error occurred. Please try again.'), 500

if __name__ == '__main__':
    # Create necessary directories
    UPLOAD_FOLDER.mkdir(exist_ok=True)
    Path('output').mkdir(exist_ok=True)
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.environ.get('FLASK_ENV') == 'development'
    )
