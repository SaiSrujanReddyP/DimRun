# Pipeline Configuration System - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Start Backend (Terminal 1)

```bash
cd backend
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Step 2: Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

You should see:
```
ready - started server on 0.0.0.0:3000
```

### Step 3: Open Browser

Navigate to: **http://localhost:3000/dashboard**

### Step 4: Test the New Features

#### 4.1 Pipeline Selector
1. Look for **"1. Select Pipeline"** section
2. Click the dropdown
3. You should see 9+ pipelines:
   - SuperPoint + LightGlue ⭐ (Recommended)
   - SuperPoint + SuperGlue
   - DISK + LightGlue ⭐ (Recommended)
   - ALIKED + LightGlue
   - SIFT + Kornia Matcher
   - KeyNet + AffNet + HardNet
   - DeDoDe + Kornia Matcher
   - LoFTR ⭐ (Recommended)
   - RoMa

4. Select **"SuperPoint + LightGlue"**
5. You should see:
   - Pipeline description
   - Extractor: superpoint
   - Matcher: lightglue

#### 4.2 Config Editor
1. Look for **"2. Configure Pipeline"** section
2. You should see two tabs:
   - **📝 Form Editor** (default)
   - **📄 Raw YAML**

3. **Test Form Editor**:
   - See sections: General Settings, Extractor Settings, Matcher Settings
   - Try changing `max_keypoints` from 2000 to 4000
   - Try toggling `flash` checkbox
   - Try changing `geom_verification` dropdown

4. **Test Raw YAML Editor**:
   - Click **"📄 Raw YAML"** tab
   - You should see full YAML config
   - Try editing a value
   - Switch back to **"📝 Form Editor"**
   - Your changes should be reflected!

#### 4.3 Advanced Options
1. Look for **"3. Advanced Options"** section
2. You should see:
   - **Matching Strategy** dropdown (default: Matching Lowres)
   - **Image Quality** dropdown (default: Medium)
   - **Enable Tiling** checkbox
   - **Overlap** input (only visible if strategy is Sequential)

3. **Test Strategy**:
   - Change to "Sequential"
   - Notice "Overlap" input appears
   - Change back to "Matching Lowres"
   - Notice "Overlap" input disappears

4. **Test Quality**:
   - Try different quality options
   - See descriptions update

#### 4.4 Full Workflow Test
1. **Connect to RunPod** (if you have one):
   - Enter SSH credentials
   - Click "Connect"

2. **Select Pipeline**:
   - Choose "SuperPoint + LightGlue"

3. **Configure**:
   - Edit some parameters in form
   - Switch to YAML view to verify

4. **Set Advanced Options**:
   - Strategy: Matching Lowres
   - Quality: Medium
   - Tiling: Enabled

5. **Upload Dataset**:
   - Select a ZIP file

6. **Run Pipeline**:
   - Click "▶️ 5. Run Pipeline"
   - Check logs for execution details

## 🧪 Quick API Tests

### Test 1: List Pipelines
```bash
curl http://localhost:8000/api/pipelines
```

Expected: JSON array with 9 pipelines

### Test 2: Get Template
```bash
curl http://localhost:8000/api/pipelines/superpoint+lightglue/template
```

Expected: JSON with `pipeline_id`, `config`, and `yaml_str`

### Test 3: Validate Config
```bash
curl -X POST http://localhost:8000/api/pipelines/validate \
  -H "Content-Type: application/json" \
  -d '{
    "general": {
      "tile_size": "(2400, 2000)",
      "geom_verification": "MAGSAC"
    },
    "extractor": {
      "name": "superpoint"
    },
    "matcher": {
      "name": "lightglue"
    }
  }'
```

Expected: `{"valid": true, "errors": [], "warnings": []}`

### Test 4: Get Strategies
```bash
curl http://localhost:8000/api/pipelines/strategies
```

Expected: JSON array with 5 strategies

### Test 5: Get Quality Options
```bash
curl http://localhost:8000/api/pipelines/quality-options
```

Expected: JSON array with 5 quality options

## ✅ Verification Checklist

After following the steps above, verify:

- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Dashboard loads at http://localhost:3000/dashboard
- [ ] Pipeline selector shows 9+ pipelines
- [ ] Selecting a pipeline loads its template
- [ ] Form editor displays all config fields
- [ ] Raw YAML editor shows YAML content
- [ ] Switching between form/YAML works
- [ ] Editing form updates YAML
- [ ] Editing YAML updates form
- [ ] Advanced options section appears
- [ ] Strategy dropdown works
- [ ] Quality dropdown works
- [ ] Tiling checkbox works
- [ ] Overlap input appears for Sequential strategy
- [ ] Run button is disabled without pipeline
- [ ] Run button is disabled without file
- [ ] All API endpoints respond correctly

## 🐛 Troubleshooting

### Backend won't start
**Error**: `ModuleNotFoundError: No module named 'yaml'`

**Solution**:
```bash
cd backend
pip install pyyaml
```

### Frontend won't start
**Error**: `Module not found: Can't resolve '@/components/PipelineSelector'`

**Solution**:
```bash
cd frontend
npm install
```

### Pipeline selector is empty
**Error**: Dropdown shows "-- Select a pipeline --" but no options

**Solution**:
1. Check backend is running: http://localhost:8000/api/pipelines
2. Check browser console for errors
3. Verify API_URL in frontend/.env.local

### Config editor doesn't load
**Error**: "Please select a pipeline first"

**Solution**:
1. Make sure you selected a pipeline from dropdown
2. Check browser console for errors
3. Verify template API: http://localhost:8000/api/pipelines/superpoint+lightglue/template

### Form and YAML don't sync
**Error**: Editing form doesn't update YAML or vice versa

**Solution**:
1. Check browser console for errors
2. Verify API endpoints:
   - POST /api/pipelines/config-to-yaml
   - POST /api/pipelines/yaml-to-config
3. Try refreshing the page

### Validation errors don't show
**Error**: Invalid config but no errors displayed

**Solution**:
1. Check browser console
2. Verify validation API: POST /api/pipelines/validate
3. Try a known invalid config (e.g., remove required field)

## 📞 Need Help?

If you encounter issues:

1. **Check browser console** (F12 → Console tab)
2. **Check backend logs** (terminal running uvicorn)
3. **Verify API endpoints** using curl commands above
4. **Check file structure**:
   ```
   backend/app/
   ├── pipeline_configs.py  ← New file
   ├── routes.py            ← Modified
   └── models.py            ← Modified
   
   frontend/src/components/
   ├── PipelineSelector.tsx    ← New file
   ├── ConfigEditor.tsx        ← New file
   └── AdvancedOptions.tsx     ← New file
   
   frontend/src/app/dashboard/
   └── page.tsx                ← Modified
   ```

## 🎉 Success!

If all checks pass, you're ready to use the new Pipeline Configuration System!

**What you can do now**:
- ✅ Select from 9+ pipelines
- ✅ Edit configs visually or as YAML
- ✅ Validate configs in real-time
- ✅ Set advanced matching options
- ✅ Execute pipelines with custom configs

**Next steps**:
- Try all 9 pipelines
- Experiment with different parameters
- Test form ↔ YAML sync
- Run a full pipeline on RunPod

---

**Happy matching! 🚀**

