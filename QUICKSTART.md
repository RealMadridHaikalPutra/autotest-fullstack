# Quick Start Guide - AutoTest Backend

## Panduan Cepat Memulai

### 1. Setup Environment

```powershell
# Clone atau navigasi ke project directory
cd c:\mirorim\autotest-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Konfigurasi GCP Credentials

```powershell
# Copy .env.example ke .env
Copy-Item .env.example .env

# Edit .env dengan text editor
notepad .env
```

Edit file `.env`:
```env
GCP_PROJECT_ID=your-actual-project-id
GCP_LOCATION=us-central1
GEMINI_MODEL=gemini-1.5-pro
OUTPUT_FORMAT=json
LOG_LEVEL=INFO
```

Optional (not required for service account auth):
```env
# Optional: Google API key (some APIs support API keys; Vertex AI typically requires service account credentials)
GOOGLE_API_KEY=
```

### 3. Setup Google Cloud Authentication

```powershell
# Set environment variable untuk service account key
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\your\service-account-key.json"

# Atau tambahkan ke .env file
# GOOGLE_APPLICATION_CREDENTIALS=C:\path\to\your\service-account-key.json
```

> Note: Vertex AI commonly requires service account credentials (`GOOGLE_APPLICATION_CREDENTIALS`).
> A plain `GOOGLE_API_KEY` can work for some Google APIs but may not be sufficient for all Vertex AI operations.
> Prefer using a service account JSON for production.

### Optional: Provide `GOOGLE_API_KEY` (if you have one)

```powershell
# Set temporarily in current session
$env:GOOGLE_API_KEY="YOUR_API_KEY"

# Or add to your `.env` file:
# GOOGLE_API_KEY=YOUR_API_KEY
```

### Run the Web UI (recommended for non-technical users)

```powershell
# Start helper script (creates venv, installs deps, runs Flask)
.\run_web.ps1

# Or manual:
.\venv\Scripts\Activate.ps1
#python app.py
```

Open `http://localhost:5000` in your browser.

### 4. Test dengan Example Files

```powershell
# Test basic generation (before BPMN only)
python -m src.main `
  --bpmn-before examples/bpmn_before.xml `
  --schema examples/schema.json `
  --event examples/event.json `
  --prompt "Generate comprehensive test scenarios for loan application process with focus on validation rules and edge cases"

# Test dengan BPMN diff analysis (before + after)
python -m src.main `
  --bpmn-before examples/bpmn_before.xml `
  --bpmn-after examples/bpmn_after.xml `
  --schema examples/schema.json `
  --event examples/event.json `
  --prompt "Analyze changes and generate test scenarios focusing on new tasks and modified flows" `
  --output loan_app_analysis.json
```

## Cara Penggunaan

### Command Line Interface

#### Basic Usage
```powershell
python -m src.main `
  --bpmn-before <path-to-before-bpmn> `
  --schema <path-to-schema> `
  --event <path-to-event> `
  --prompt "<your-requirements>"
```

#### Full Options
```powershell
python -m src.main `
  --bpmn-before examples/bpmn_before.xml `
  --bpmn-after examples/bpmn_after.xml `      # Optional
  --schema examples/schema.json `
  --event examples/event.json `
  --prompt "Your detailed requirements here" `
  --output custom_output.json `                # Optional
  --no-markdown `                               # Skip markdown report
  --log-level DEBUG                             # DEBUG|INFO|WARNING|ERROR
```

### Python API Usage

```python
from src.main import AutoTestGenerator

# Initialize generator
generator = AutoTestGenerator()

# Generate test scenarios and impact analysis
result = generator.generate(
    bpmn_before_path="examples/bpmn_before.xml",
    bpmn_after_path="examples/bpmn_after.xml",  # Optional
    schema_path="examples/schema.json",
    event_path="examples/event.json",
    user_prompt="Generate comprehensive test scenarios with focus on validation",
    output_file="my_analysis.json",
    generate_markdown=True
)

# Check result
if result['success']:
    print(f"✅ Success!")
    print(f"Test Scenarios: {len(result['test_scenarios'])}")
    print(f"Output: {result['output_files']['json']}")
else:
    print(f"❌ Error: {result['error']}")
```

## Contoh User Prompts

### 1. Comprehensive Testing
```
Generate comprehensive test scenarios covering happy path, negative cases, and edge cases. 
Focus on field validation, conditional logic, and form submission flows.
```

### 2. Validation-Focused
```
Generate test scenarios specifically for validation testing. Include tests for:
- Required field validation
- Format validation (email, phone, zip code)
- Range validation (loan amount, age)
- Conditional field validation
- Custom validation rules
```

### 3. Integration Testing
```
Generate integration test scenarios focusing on:
- BPMN task transitions
- Gateway decision paths
- API endpoint interactions
- Data flow between tasks
- Event-driven behavior
```

### 4. Change Impact Focus
```
Analyze all changes between BPMN versions and generate:
- Test scenarios for new tasks
- Regression tests for modified flows
- Impact analysis for removed tasks
- Risk assessment for gateway changes
```

### 5. Performance & Load Testing
```
Generate test scenarios for performance and load testing including:
- Concurrent user submissions
- Large data volume handling
- API response time validation
- System behavior under load
```

## Output Files

### JSON Output (`test_analysis_YYYYMMDD_HHMMSS.json`)
```json
{
  "metadata": {
    "generated_at": "2026-01-16T10:30:00",
    "generator": "AutoTest Backend",
    "version": "1.0.0"
  },
  "test_scenarios": [...],
  "impact_analysis": {...},
  "summary": {...}
}
```

### Markdown Report (`test_report_YYYYMMDD_HHMMSS.md`)
Human-readable report dengan:
- Test scenarios grouped by category
- Detailed test steps
- Impact analysis summary
- Recommendations

## Troubleshooting

### Error: "GCP_PROJECT_ID is required"
**Solution**: Edit `.env` file dan set `GCP_PROJECT_ID`

### Error: "Could not authenticate"
**Solution**: Set `GOOGLE_APPLICATION_CREDENTIALS` environment variable

### Error: "Empty response from Gemini"
**Solution**: 
- Check GCP quota
- Verify Vertex AI API is enabled
- Check service account permissions

### Error: "JSON parse error"
**Solution**: AI response tidak dalam format JSON yang valid. Cek raw_response di output.

### Slow Generation
**Solution**:
- Use `gemini-1.5-flash` untuk response lebih cepat
- Reduce prompt complexity
- Check network connection

## Best Practices

### 1. Prompt Engineering
- Be specific tentang test coverage yang diinginkan
- Sebutkan fokus area (validation, integration, edge cases)
- Berikan context tentang business requirements

### 2. File Organization
- Simpan BPMN files dengan versioning yang jelas
- Maintain schema.json yang up-to-date dengan form
- Document event configuration dengan jelas

### 3. Output Management
- Review generated test scenarios untuk accuracy
- Customize test data sesuai real conditions
- Use impact analysis untuk prioritize testing

### 4. Iterative Refinement
- Run dengan different prompts untuk explore coverage
- Compare results dan merge best scenarios
- Refine prompts based on output quality

## Advanced Usage

### Custom System Prompts
Edit [src/prompt/system_prompt.py](src/prompt/system_prompt.py) untuk customize:
- Output format
- Test coverage requirements
- Quality standards
- Risk assessment criteria

### Extending Parsers
Tambah custom parsers di [src/parsers/](src/parsers/) untuk:
- Additional BPMN elements
- Custom form components
- New event types

### Custom AI Models
Modify [src/ai/gemini_client.py](src/ai/gemini_client.py) untuk:
- Use different Gemini models
- Adjust generation parameters
- Implement custom retry logic

## Support & Documentation

- **Full Documentation**: [README.md](README.md)
- **Architecture**: See module docstrings
- **Examples**: [examples/](examples/) directory
- **Logs**: Check `autotest_generator.log`

## Quick Reference

| Command | Description |
|---------|-------------|
| `python -m src.main --help` | Show help |
| `pip install -r requirements.txt` | Install dependencies |
| `python -m src.main --bpmn-before ... --schema ... --event ... --prompt "..."` | Generate |
| Check output in `output/` directory | Results location |

---

**Happy Testing! 🚀**
