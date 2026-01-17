# AutoTest Generator - Web UI

Web interface untuk AutoTest Generator yang memungkinkan pengguna untuk mengunggah file dan menghasilkan test scenario serta impact analysis melalui browser.

## 🎨 Fitur UI

- **Upload Files**: Antarmuka drag & drop untuk upload BPMN, Schema, dan Event files
- **Real-time Generation**: Proses generate test scenarios dengan loading indicator
- **Results Visualization**: Tampilan hasil yang terstruktur dengan tabs, filters, dan badges
- **Download Options**: Download hasil dalam format JSON atau Markdown
- **Responsive Design**: Mobile-friendly dan adaptif untuk berbagai ukuran layar
- **Minimalist Design**: UI yang clean, modern, dan mudah digunakan

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Environment

Pastikan file `.env` sudah dikonfigurasi dengan benar:

```env
# Google Cloud Configuration
GCP_PROJECT_ID=your-project-id
GCP_LOCATION=your-location
GCP_CREDENTIALS_PATH=path/to/credentials.json

# AI Model Configuration
GEMINI_MODEL=gemini-1.5-pro
TEMPERATURE=0.7
MAX_TOKENS=8000
```

### 3. Run Flask Application

```bash
python app.py
```

Aplikasi akan berjalan di `http://localhost:5000`

### 4. Akses Web UI

Buka browser dan kunjungi `http://localhost:5000`

## 📁 Struktur File UI

```
autotest-backend/
├── app.py                      # Flask application
├── templates/
│   ├── base.html              # Base template dengan navigation
│   ├── index.html             # Home page dengan upload form
│   └── results.html           # Results page dengan visualization
├── static/
│   ├── css/
│   │   └── style.css          # Custom styles
│   └── js/
│       └── main.js            # JavaScript utilities
└── uploads/                   # Temporary upload storage (auto-created)
```

## 🎯 Cara Menggunakan

### 1. Upload Files

Di halaman home, upload file-file berikut:

- **BPMN Before** (Required): File BPMN XML saat ini
- **BPMN After** (Optional): File BPMN XML versi baru (untuk comparison)
- **Form.io Schema** (Required): File JSON schema dari Form.io
- **Event Configuration** (Required): File JSON konfigurasi event

### 2. Tambahkan User Requirements

Isi textarea dengan requirements atau context tambahan yang ingin dianalisis.

### 3. Generate

Klik tombol "Generate Test Scenarios" dan tunggu proses selesai.

### 4. Review Results

Hasil akan ditampilkan dalam dua tab:

- **Test Scenarios**: Daftar test scenarios yang ter-generate
  - Filter berdasarkan category (Happy Path, Negative, Edge Case)
  - Filter berdasarkan priority (Critical, High, Medium, Low)
  - Detail steps dan expected results

- **Impact Analysis**: Analisis dampak perubahan
  - Overall assessment
  - Risk levels
  - Recommendations

### 5. Download

Download hasil dalam format:
- **JSON**: Untuk integrasi dengan tools lain
- **Markdown**: Untuk dokumentasi

## 🎨 UI Components

### Home Page (index.html)

- **Hero Section**: Penjelasan singkat tentang tool
- **Upload Form**: 4 file inputs + textarea untuk requirements
- **Info Cards**: Fitur-fitur utama tool
- **Loading Modal**: Ditampilkan saat proses generation
- **Error Modal**: Menampilkan error jika ada

### Results Page (results.html)

- **Summary Cards**: Statistik total scenarios by category
- **Download Buttons**: Download JSON/Markdown
- **Tabs**: Switch antara Test Scenarios dan Impact Analysis
- **Filters**: Filter scenarios berdasarkan category/priority
- **Scenario Cards**: Detail setiap test scenario dengan:
  - Test ID dan Title
  - Category dan Priority badges
  - Preconditions
  - Test steps
  - Expected results

### Styling (style.css)

- Modern gradient backgrounds
- Smooth transitions dan hover effects
- Card-based layouts
- Color-coded badges (success, warning, danger, info)
- Responsive breakpoints untuk mobile
- Custom scrollbar styling
- Print-friendly styles

### JavaScript (main.js)

- File validation dan size checking
- Copy to clipboard functionality
- Toast notifications
- Auto-save form data
- Search/filter helpers
- Export utilities
- Local storage management

## 🔒 Security

- File size limit: 10MB per file
- Allowed file types: `.xml` untuk BPMN, `.json` untuk Schema/Events
- Secure filename handling dengan `werkzeug.utils.secure_filename`
- Session-based file storage dengan UUID
- Error handling untuk file upload failures

## 📱 Responsive Design

UI dioptimalkan untuk berbagai device:

- **Desktop**: Full layout dengan sidebar dan multi-column
- **Tablet**: Stacked layout dengan responsive cards
- **Mobile**: Single column, touch-friendly buttons

## 🎭 Customization

### Warna Theme

Edit CSS variables di `static/css/style.css`:

```css
:root {
    --primary-color: #4f46e5;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --danger-color: #ef4444;
}
```

### Logo dan Branding

Edit `templates/base.html`:

```html
<a class="navbar-brand" href="/">
    <i class="bi bi-robot"></i> Your Brand
</a>
```

### Footer

Edit footer di `templates/base.html`

## 🐛 Troubleshooting

### Upload Gagal

- Pastikan file size < 10MB
- Pastikan format file benar (.xml untuk BPMN, .json untuk lainnya)
- Cek console browser untuk error details

### Generation Error

- Pastikan `.env` sudah dikonfigurasi dengan benar
- Cek GCP credentials dan permissions
- Lihat logs di terminal Flask

### Results Tidak Muncul

- Cek browser console untuk JavaScript errors
- Pastikan session ID valid
- Cek endpoint `/api/session/<session_id>` di Network tab

## 🚀 Production Deployment

### Menggunakan Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Environment Variables

Set production environment variables:

```bash
export FLASK_ENV=production
export SECRET_KEY=your-secret-key
```

### Reverse Proxy (Nginx)

```nginx
location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

## 📝 API Endpoints

- `GET /` - Home page
- `POST /generate` - Upload files dan generate
- `GET /results/<session_id>` - View results page
- `GET /download/<type>/<session_id>` - Download JSON/Markdown
- `GET /api/session/<session_id>` - Get session data (AJAX)
- `GET /health` - Health check

## 🤝 Contributing

Untuk menambah fitur UI:

1. Edit template di `templates/`
2. Tambahkan styles di `static/css/style.css`
3. Tambahkan JavaScript di `static/js/main.js`
4. Update routes di `app.py` jika perlu

## 📄 License

Same as main project.

## 👥 Support

Jika ada pertanyaan atau issue terkait UI:

1. Cek browser console untuk errors
2. Cek Flask logs di terminal
3. Pastikan semua dependencies terinstall
4. Cek file permissions untuk folder uploads/
