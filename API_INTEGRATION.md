# 🔌 API Integration - AutoTest Generator

## Overview

Web UI sekarang terintegrasi dengan API untuk fetch schema dan event configuration secara otomatis berdasarkan Process ID. Tidak perlu lagi upload file schema.json dan event.json secara manual!

## 🌐 API Endpoint

**Base URL**: `https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure`

**Parameter**: `process` (Process ID)

**Example**:
```
https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure?process=Mirorim_Operasional.Order.Adjustment_Order
```

## 📊 API Response Structure

```json
{
  "data": [
    {
      "event_json": {
        "onRender": { ... },
        "onSubmit": { ... }
      },
      "schema_json": {
        "display": "form",
        "components": [ ... ]
      },
      "schema_grid_json": null
    }
  ]
}
```

### Required Fields

- `data` (array): Array of configuration data
- `data[0].event_json` (object): Event configuration
- `data[0].schema_json` (object): Form.io schema

## 🚀 Cara Penggunaan

### Option 1: Menggunakan Process ID (Recommended)

1. Upload BPMN file
2. Masukkan Process ID (contoh: `Mirorim_Operasional.Order.Adjustment_Order`)
3. Klik "Generate Test Scenarios"

Backend akan otomatis:
- Build URL: `https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure?process={process_id}`
- Fetch data dari API
- Extract `event_json` dan `schema_json`
- Save ke temporary files
- Proses generation seperti biasa

### Option 2: Menggunakan Full API URL

1. Upload BPMN file
2. Masukkan full API URL (jika berbeda dari default)
3. Klik "Generate Test Scenarios"

Berguna jika:
- API URL berbeda dari default
- Menggunakan environment yang berbeda
- Testing dengan API lain

## 🔧 Implementation Details

### Backend (app.py)

```python
# 1. Get Process ID or API URL from form
process_id = request.form.get('process_id', '').strip()
api_url = request.form.get('api_url', '').strip()

# 2. Build API URL if needed
if process_id and not api_url:
    api_base = 'https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure'
    api_url = f"{api_base}?process={process_id}"

# 3. Fetch from API
response = requests.get(api_url, verify=False, timeout=30)
api_data = response.json()

# 4. Extract configuration
config_data = api_data['data'][0]
event_json = config_data.get('event_json')
schema_json = config_data.get('schema_json')

# 5. Save to temporary files
schema_path = session_folder / 'schema.json'
with open(schema_path, 'w', encoding='utf-8') as f:
    json.dump(schema_json, f, indent=2, ensure_ascii=False)

event_path = session_folder / 'event.json'
with open(event_path, 'w', encoding='utf-8') as f:
    json.dump(event_json, f, indent=2, ensure_ascii=False)
```

### Frontend (index.html)

```html
<!-- Process ID Input -->
<input type="text" name="process_id" 
       placeholder="e.g., Mirorim_Operasional.Order.Adjustment_Order">

<!-- API URL Input (Optional) -->
<input type="url" name="api_url" 
       placeholder="https://...">
```

### JavaScript Validation

```javascript
// Validate Process ID or API URL
const processId = formData.get('process_id');
const apiUrl = formData.get('api_url');

if (!processId && !apiUrl) {
    showError('Please provide either a Process ID or API URL');
    return;
}
```

## 🔒 Security & Error Handling

### SSL Verification

```python
# SSL verification disabled for internal API
response = requests.get(api_url, verify=False, timeout=30)
```

### Timeout

```python
# 30 second timeout for API calls
timeout=30
```

### Error Handling

1. **Request Failed**
   - Network error
   - Connection timeout
   - SSL error
   ```json
   {"success": false, "error": "Failed to fetch data from API: ..."}
   ```

2. **Invalid Response**
   - Missing `data` field
   - Empty `data` array
   - Missing `event_json` or `schema_json`
   ```json
   {"success": false, "error": "Invalid API response format: ..."}
   ```

3. **JSON Parse Error**
   - Malformed JSON response
   ```json
   {"success": false, "error": "Invalid API response format: ..."}
   ```

## 📝 Example Process IDs

```
Mirorim_Operasional.Order.Adjustment_Order
Mirorim_Operasional.Order.Create_Order
Mirorim_Operasional.Order.Update_Order
Mirorim_Operasional.Inventory.Stock_Management
```

## 🧪 Testing

### Test API Endpoint

```bash
curl -k "https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure?process=Mirorim_Operasional.Order.Adjustment_Order"
```

### Test Web UI

1. Start Flask app: `.\run_web.ps1`
2. Open browser: `http://localhost:5000`
3. Upload BPMN file
4. Enter Process ID: `Mirorim_Operasional.Order.Adjustment_Order`
5. Click "Generate Test Scenarios"
6. Check results

## 📊 Data Flow

```
User Input (Process ID)
    ↓
Build API URL
    ↓
Fetch from API (HTTPS GET)
    ↓
Parse JSON Response
    ↓
Extract event_json & schema_json
    ↓
Save to temporary files
    ↓
Pass to AutoTestGenerator
    ↓
Generate test scenarios
    ↓
Display results
```

## 🔄 Migration from File Upload

### Before (Old Approach)

```html
<!-- User uploads 3 files -->
<input type="file" name="bpmn_before" required>
<input type="file" name="schema" required>
<input type="file" name="event" required>
```

### After (New Approach)

```html
<!-- User uploads 1 file + provides Process ID -->
<input type="file" name="bpmn_before" required>
<input type="text" name="process_id" required>
<!-- Schema and event fetched from API -->
```

### Benefits

✅ **Easier for Users**: Only need BPMN file + Process ID  
✅ **Always Latest Data**: Schema and event pulled from API (always current)  
✅ **Less Upload Time**: Smaller payload (only BPMN)  
✅ **Centralized Config**: All process configs in one API  
✅ **No File Management**: Users don't need to manage schema/event files  

## 🐛 Troubleshooting

### Issue: API Request Failed

**Possible Causes**:
- Network connectivity
- API server down
- Firewall blocking
- SSL certificate issue

**Solutions**:
- Check network connection
- Verify API URL is accessible
- Check server logs
- Try with different Process ID

### Issue: Invalid Response Format

**Possible Causes**:
- Process ID not found
- API response structure changed
- Empty configuration

**Solutions**:
- Verify Process ID is correct
- Check API response manually (curl)
- Contact API maintainer
- Check server logs for details

### Issue: Missing event_json or schema_json

**Possible Causes**:
- Process not configured
- Configuration incomplete
- Wrong Process ID

**Solutions**:
- Verify Process ID exists in system
- Check if process has complete configuration
- Use different Process ID for testing

## 📚 Additional Notes

### Process ID dari BPMN

Process ID biasanya sesuai dengan Process Definition Key di BPMN:

```xml
<bpmn:process id="Mirorim_Operasional.Order.Adjustment_Order" ...>
```

### API Base URL

Default API base URL dapat diubah di `app.py`:

```python
api_base = 'https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure'
```

Untuk production, gunakan environment variable:

```python
api_base = os.environ.get('API_BASE_URL', 'https://...')
```

### Multiple Environments

Untuk multiple environments (dev/staging/prod):

```python
# .env file
API_BASE_URL_DEV=https://dev.mirorim.ddns.net:6789/backendbandung/dynamicConfigure
API_BASE_URL_STAGING=https://staging.mirorim.ddns.net:6789/backendbandung/dynamicConfigure
API_BASE_URL_PROD=https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure

# app.py
env = os.environ.get('ENVIRONMENT', 'prod')
api_base = os.environ.get(f'API_BASE_URL_{env.upper()}')
```

## ✅ Summary

API integration sekarang aktif! Users hanya perlu:

1. ✅ Upload BPMN file
2. ✅ Masukkan Process ID
3. ✅ Klik Generate

Schema dan event configuration akan di-fetch otomatis dari API! 🎉
