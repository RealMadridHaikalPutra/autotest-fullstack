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
        for task in bpmn_process.user_tasks:
            # Try form_key first (usually contains process definition)
            if task.form_key:
                process_ids.add(task.form_key)
                logger.info(f"Session {session_id}: Found process ID from form_key: {task.form_key}")
            # Also try task id if it looks like a process definition
            if '.' in task.id and not task.id.startswith('Activity_'):
                process_ids.add(task.id)
                logger.info(f"Session {session_id}: Found process ID from task id: {task.id}")
            
            # Add service task process IDs as well (they might have handlers)
        for task in bpmn_process.service_tasks:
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
        
        # Save to temporary JSON files in multi-task format
        schema_path = session_folder / 'schema.json'
        with open(schema_path, 'w', encoding='utf-8') as f:
            json.dump(schemas_multi, f, indent=2, ensure_ascii=False)
        
        event_path = session_folder / 'event.json'
        with open(event_path, 'w', encoding='utf-8') as f:
            json.dump(events_multi, f, indent=2, ensure_ascii=False)
        
        # Save handler.js contents to file
        handler_path = None
        if handler_contents:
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
            
            return jsonify(response_data)
        else:
            logger.error(f"Session {session_id}: Generation failed - {result.get('error')}")
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error occurred')
            }), 500
    
    except Exception as e:
        logger.exception("Error in generate endpoint")
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/results/<session_id>')
def results(session_id):
    """Display results page"""
    return render_template('results.html', session_id=session_id)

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
        
        return jsonify(data)
    
    except Exception as e:
        logger.exception("Error in get_session_data endpoint")
        return jsonify({'error': str(e)}), 500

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
