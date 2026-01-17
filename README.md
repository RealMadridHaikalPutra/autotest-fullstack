# Automated Test Scenario & Impact Analysis Generator

> **Senior Python Engineer, AI Engineer, QA Automation Architect Project**

Sistem end-to-end Python untuk menghasilkan Test Scenario dan Impact Analysis secara otomatis menggunakan Vertex AI Gemini berdasarkan analisis BPMN process, dynamic form schema (Form.io), dan event configuration.

## � Web UI Available!

**NEW**: Sekarang tersedia Web UI yang user-friendly untuk non-technical users!

### Quick Start Web UI

```powershell
.\run_web.ps1
```

Akses melalui browser: **http://localhost:5000**

**Fitur Web UI:**
- 🎨 Minimalist & modern design
- 📤 Easy file upload (drag & drop)
- ⚡ Real-time generation progress
- 📊 Visual results with charts & filters
- ⬇️ Download JSON & Markdown
- 📱 Fully responsive (mobile-friendly)

📚 **Dokumentasi Web UI**: Lihat [WEB_UI_README.md](WEB_UI_README.md) atau [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

## �🎯 Fitur Utama

- **BPMN Parser**: Analisis proses bisnis dari file BPMN XML (before/after comparison)
- **Schema Parser**: Ekstraksi dan analisis Form.io dynamic form schema
- **Event Analyzer**: Analisis onRender, onClick, onSubmit event behavior
- **AI-Powered Generation**: Menggunakan Vertex AI Gemini untuk menghasilkan test scenario
- **Impact Analysis**: Deteksi perubahan dan dampak terhadap testing, API, UI, dan data
- **Clean Architecture**: Modular, maintainable, dan scalable design

## 📁 Struktur Project

```
autotest-backend/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── bpmn_parser.py
│   │   ├── schema_parser.py
│   │   └── event_parser.py
│   ├── analyzers/
│   │   ├── __init__.py
│   │   ├── bpmn_diff_analyzer.py
│   │   └── impact_analyzer.py
│   ├── prompt/
│   │   ├── __init__.py
│   │   ├── system_prompt.py
│   │   └── prompt_builder.py
│   ├── ai/
│   │   ├── __init__.py
│   │   └── gemini_client.py
│   ├── generators/
│   │   ├── __init__.py
│   │   └── output_generator.py
│   └── main.py
├── examples/
│   ├── bpmn_before.xml
│   ├── bpmn_after.xml
│   ├── schema.json
│   └── event.json
├── tests/
│   └── __init__.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Installation

### Prerequisites

- Python 3.9+
- Google Cloud Platform account dengan Vertex AI API enabled
- Service Account key dengan permission Vertex AI User

### Setup Steps

1. **Clone dan masuk ke directory project**
```bash
cd c:\mirorim\autotest-backend
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
copy .env.example .env
# Edit .env dengan GCP credentials Anda
```

5. **Set GCP authentication**
```bash
set GOOGLE_APPLICATION_CREDENTIALS=path\to\your\service-account-key.json
```

## 📖 Usage

### Option 1: Web UI (Recommended for Non-Technical Users)

Cara termudah untuk menggunakan tool ini adalah melalui Web UI:

```powershell
# Quick start
.\run_web.ps1

# Manual start
python app.py
```

Buka browser: **http://localhost:5000**

**Web UI Features:**
- Upload files via drag & drop
- Fill user requirements
- Generate with one click
- View results dengan visualization
- Download JSON/Markdown

📚 **Full Documentation**: [WEB_UI_README.md](WEB_UI_README.md)

---

### Option 2: Command Line (For Developers & Automation)

### Basic Usage

```python
from src.main import AutoTestGenerator

# Initialize generator
generator = AutoTestGenerator()

# Generate dari BPMN before/after + schema + event
result = generator.generate(
    bpmn_before_path="examples/bpmn_before.xml",
    bpmn_after_path="examples/bpmn_after.xml",  # Optional
    schema_path="examples/schema.json",
    event_path="examples/event.json",
    user_prompt="Generate comprehensive test scenarios for loan approval process"
)

# Access results
print(result['test_scenarios'])
print(result['impact_analysis'])
```

### Command Line Interface

```bash
python -m src.main \
    --bpmn-before examples/bpmn_before.xml \
    --bpmn-after examples/bpmn_after.xml \
    --schema examples/schema.json \
    --event examples/event.json \
    --prompt "Generate test scenarios with focus on validation rules" \
    --output output/results.json
```

## 🧩 Komponen Utama

### 1. BPMN Parser
Membaca dan mengekstrak:
- Process definitions
- User tasks dan service tasks
- Gateways (exclusive, parallel, inclusive)
- Sequence flows dan conditions
- Events (start, end, intermediate)

### 2. Schema Parser (Form.io)
Menganalisis:
- Field types dan components
- Validation rules (required, regex, min/max)
- Default values dan conditional logic
- Button actions dan form submissions
- Field dependencies

### 3. Event Parser
Menganalisis tiga kategori:
- **onRender**: Default value logic, pre-population
- **onClick**: State changes, conditional behavior, navigation
- **onSubmit**: API endpoints, payload mapping, data flow

### 4. Diff Analyzer
Mendeteksi perubahan:
- Task baru/dihapus
- Flow sequence changes
- Gateway logic modifications
- Field schema changes
- Event behavior changes

### 5. Prompt Engineering
- **System Prompt**: Kontrol format, style, dan konsistensi AI
- **Context Builder**: Gabung hasil analisis + user prompt
- **Output Structuring**: Ensure JSON terstruktur

### 6. AI Integration
- Vertex AI Gemini client dengan retry logic
- Token management dan optimization
- Error handling dan fallback

## 📝 Output Format

### Test Scenario
```json
{
  "test_id": "TC001",
  "title": "Submit loan application with valid data",
  "category": "happy_path",
  "priority": "high",
  "preconditions": [...],
  "steps": [...],
  "expected_results": [...],
  "related_fields": [...],
  "related_events": [...]
}
```

### Impact Analysis
```json
{
  "change_type": "task_modified",
  "affected_task": "Review Application",
  "impact_areas": ["test", "ui", "api"],
  "risk_level": "medium",
  "description": "...",
  "recommendations": [...]
}
```

## 🔧 Configuration

Edit [.env](.env) untuk konfigurasi:

- `GCP_PROJECT_ID`: Google Cloud Project ID
- `GCP_LOCATION`: Region untuk Vertex AI (default: us-central1)
- `GEMINI_MODEL`: Model Gemini (gemini-1.5-pro, gemini-1.5-flash)
- `OUTPUT_FORMAT`: Format output (json/yaml)
- `LOG_LEVEL`: Level logging (INFO/DEBUG/WARNING)

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/
```

## 🏗️ Architecture Principles

- **Clean Architecture**: Separation of concerns dengan layer boundaries
- **Single Responsibility**: Setiap module fokus pada satu tugas
- **Dependency Injection**: Loose coupling antar komponen
- **Error Handling**: Comprehensive error handling dan logging
- **Extensibility**: Mudah ditambah parser/analyzer baru

## 📚 Best Practices

1. **Prompt Engineering**: System prompt terpisah dari user prompt
2. **Modular Design**: Parser, analyzer, generator terpisah
3. **Type Safety**: Gunakan Pydantic untuk data validation
4. **Logging**: Structured logging untuk debugging
5. **Configuration**: Environment-based configuration

## 🔐 Security

- Never commit `.env` atau GCP credentials
- Use service account dengan least privilege
- Validate dan sanitize input files
- Secure API key management

## 📄 License

Proprietary - Internal Use Only

## 👨‍💻 Author

Senior Python Engineer, AI Engineer, QA Automation Architect

---

**Note**: Project ini dirancang untuk production-ready dengan fokus pada maintainability, scalability, dan code quality.
