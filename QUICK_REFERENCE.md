# 🚀 AutoTest Generator Web UI - Quick Reference

## Start Web UI

```powershell
.\run_web.ps1
```

Akses: **http://localhost:5000**

---

## 📁 File Structure

```
autotest-backend/
├── app.py                  # Flask server
├── templates/              # HTML pages
│   ├── base.html          # Base template
│   ├── index.html         # Home/upload
│   ├── results.html       # Results page
│   ├── error.html         # Error pages
│   └── status.html        # System status
├── static/
│   ├── css/style.css      # Custom styles
│   └── js/main.js         # JavaScript
├── uploads/               # Temp storage
└── output/                # Results
```

---

## 🎯 Pages

| Page | Route | Purpose |
|------|-------|---------|
| Home | `/` | Upload files & generate |
| Results | `/results/<id>` | View test scenarios |
| Status | `/status` | System health |
| Health | `/health` | JSON health check |
| Error | `/error` | Custom error pages |

---

## 📤 Upload Requirements

| File Type | Format | Required | Description |
|-----------|--------|----------|-------------|
| BPMN Before | `.xml` | ✅ | Current process |
| BPMN After | `.xml` | ❌ | New process (comparison) |
| Schema | `.json` | ✅ | Form.io schema |
| Events | `.json` | ✅ | Event configuration |

**Max Size**: 16 MB per file

---

## 🎨 Design Features

- ✅ Minimalist & modern
- ✅ Bootstrap 5 based
- ✅ Fully responsive
- ✅ Color-coded badges
- ✅ Smooth animations
- ✅ Touch-friendly
- ✅ Print-optimized

---

## 🎨 Color Scheme

```css
Primary:  #4f46e5 (Indigo)
Success:  #10b981 (Green)
Warning:  #f59e0b (Amber)
Danger:   #ef4444 (Red)
Info:     #3b82f6 (Blue)
```

---

## 📊 Results Page Features

### Summary Cards
- Total Scenarios
- Happy Path Count
- Edge Cases Count  
- Negative Cases Count

### Test Scenarios Tab
- Filter by category
- Filter by priority
- Detailed test steps
- Expected results

### Impact Analysis Tab
- Overall assessment
- Risk levels
- Affected components
- Recommendations

### Downloads
- JSON format
- Markdown format

---

## 🔧 Configuration

### Environment Variables

```env
# Google Cloud
GCP_PROJECT_ID=your-project-id
GCP_LOCATION=us-central1
GCP_CREDENTIALS_PATH=path/to/credentials.json

# AI Model
GEMINI_MODEL=gemini-1.5-pro
TEMPERATURE=0.7
MAX_TOKENS=8000

# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key
MAX_CONTENT_LENGTH=16777216
```

---

## 🛠️ Manual Start

```powershell
# Activate venv
.\venv\Scripts\activate

# Install deps
pip install -r requirements.txt

# Run app
python app.py
```

---

## 📦 Dependencies

```
Flask==3.0.0
Werkzeug==3.0.1
google-cloud-aiplatform==1.42.0
lxml==5.1.0
pydantic==2.5.3
python-dotenv==1.0.0
```

---

## 🔒 Security

- ✅ File size limits
- ✅ Extension validation
- ✅ Secure filenames
- ✅ Session isolation
- ✅ Error sanitization
- ✅ HTML escaping

---

## 🐛 Troubleshooting

### Upload Fails
- Check file size < 16MB
- Verify format (.xml/.json)
- Check browser console
- Review server logs

### Generation Error
- Verify .env config
- Check GCP credentials
- Test API connectivity
- Review Vertex AI quotas

### UI Not Loading
- Clear browser cache
- Check Flask logs
- Verify port 5000 free
- Try different browser

---

## 📱 Browser Support

✅ Chrome/Edge (Chromium)  
✅ Firefox  
✅ Safari  
✅ Mobile browsers  

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Ctrl+S | Auto-save form |
| Esc | Close modal |
| F5 | Refresh page |
| Ctrl+P | Print results |

---

## 🎭 JavaScript Utilities

```javascript
// Copy to clipboard
AutoTest.copyToClipboard(text, button)

// Show toast
AutoTest.showToast(message, type)

// Export JSON
AutoTest.exportToJSON(data, filename)

// Validate form
AutoTest.validateForm(formId)

// Local storage
AutoTest.storage.set(key, value)
AutoTest.storage.get(key)
```

---

## 📐 Responsive Breakpoints

| Device | Width | Layout |
|--------|-------|--------|
| Mobile | < 768px | Single column |
| Tablet | 768-991px | 2 columns |
| Desktop | >= 992px | Multi-column |

---

## 🎨 CSS Classes

```css
.shadow-sm    /* Small shadow */
.shadow-md    /* Medium shadow */
.shadow-lg    /* Large shadow */
.fade-in      /* Fade animation */
```

---

## 🔄 API Endpoints

```
GET  /                    Home page
POST /generate            Upload & generate
GET  /results/<id>        Results page
GET  /download/<type>/<id> Download file
GET  /api/session/<id>    Get session data
GET  /status              Status page
GET  /health              Health check
```

---

## 📝 Sample Session Flow

1. User visits `/`
2. Uploads files via form
3. POST to `/generate` with files
4. Session ID created (UUID)
5. Files saved to `uploads/<session_id>/`
6. Generation runs (AutoTestGenerator)
7. Results saved to `output/<session_id>/`
8. Redirect to `/results/<session_id>`
9. JavaScript loads data via `/api/session/<id>`
10. Display results with visualization
11. User downloads JSON/Markdown

---

## 🎯 Best Practices

### For Users
- Keep files < 10MB for faster upload
- Fill user requirements for better context
- Use descriptive file names
- Download results before closing

### For Developers  
- Follow Flask best practices
- Keep templates DRY
- Use semantic HTML
- Comment complex JS
- Test across browsers

---

## 📚 Documentation Files

| File | Description |
|------|-------------|
| `WEB_UI_README.md` | Complete UI docs |
| `WEB_UI_SUMMARY.md` | Detailed summary |
| `UI_PREVIEW.html` | Visual preview |
| `QUICK_REFERENCE.md` | This file |

---

## ✅ Checklist

### Pre-Launch
- [ ] .env configured
- [ ] GCP credentials valid
- [ ] Dependencies installed
- [ ] Port 5000 available
- [ ] Browser tested

### Post-Launch
- [ ] Upload works
- [ ] Generation completes
- [ ] Results display
- [ ] Downloads work
- [ ] Mobile responsive

---

## 🎉 Quick Tips

💡 **Tip 1**: Use `run_web.ps1` for easiest start  
💡 **Tip 2**: Check `/status` for system health  
💡 **Tip 3**: Download both JSON & Markdown  
💡 **Tip 4**: Use filters on results page  
💡 **Tip 5**: Results auto-save in sessions  

---

## 📞 Support

- 📖 Check documentation files
- 🔍 Review browser console
- 📝 Check Flask logs
- 🐛 Enable debug mode
- 💬 Open GitHub issue

---

**Version**: 1.0.0  
**Updated**: 2024  
**Status**: ✅ Production Ready

---

## 🚀 Start Now!

```powershell
.\run_web.ps1
```

Then open: **http://localhost:5000** 🎉
