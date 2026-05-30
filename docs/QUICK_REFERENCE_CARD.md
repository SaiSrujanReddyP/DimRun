# Pipeline Configuration System - Quick Reference Card

## 🚀 Quick Start (30 seconds)

```bash
# Terminal 1
cd backend && uvicorn app.main:app --reload

# Terminal 2
cd frontend && npm run dev

# Browser: http://localhost:3000/dashboard
```

## 📋 Workflow Checklist

- [ ] 1. Connect to RunPod (SSH credentials)
- [ ] 2. Setup Environment (if first time)
- [ ] 3. Select Pipeline (9+ options)
- [ ] 4. Configure Pipeline (form or YAML)
- [ ] 5. Set Advanced Options (strategy, quality)
- [ ] 6. Upload Dataset (ZIP file)
- [ ] 7. Run Pipeline (watch logs)
- [ ] 8. Download Results

## 🎯 9 Available Pipelines

| Pipeline | Recommended | Use Case |
|----------|-------------|----------|
| SuperPoint + LightGlue | ⭐ Yes | Fast & accurate |
| DISK + LightGlue | ⭐ Yes | Dense features |
| LoFTR | ⭐ Yes | Detector-free |
| SuperPoint + SuperGlue | No | Classic learned |
| ALIKED + LightGlue | No | Lightweight |
| SIFT + Kornia | No | Traditional |
| KeyNet + AffNet + HardNet | No | Multi-stage |
| DeDoDe + Kornia | No | Dense matching |
| RoMa | No | Robust dense |

## ⚙️ Configuration Options

### Strategies
- **matching_lowres** ⭐ (Recommended) - Fast, downsample first
- **bruteforce** - Match all pairs (slow)
- **sequential** - For video/ordered images
- **retrieval** - Use image retrieval
- **custom_pairs** - Provide custom pairs

### Quality
- **highest** - Full resolution (slowest)
- **high** - High resolution
- **medium** ⭐ (Recommended) - Balanced
- **low** - Low resolution (faster)
- **lowest** - Lowest resolution (fastest)

### Advanced
- **Tiling**: Enable for large images
- **Overlap**: For sequential only (1-20)

## 🔧 Common Parameters

### General Settings
- `tile_size`: (2400, 2000) - Tile dimensions
- `geom_verification`: MAGSAC - Verification method
- `min_inliers_per_pair`: 10 - Minimum inliers
- `gv_threshold`: 1 - Verification threshold

### Extractor Settings (SuperPoint)
- `max_keypoints`: 2000 - Max keypoints (-1 = unlimited)
- `nms_radius`: 4 - Non-max suppression radius
- `keypoint_threshold`: 0.005 - Detection threshold

### Matcher Settings (LightGlue)
- `flash`: true - Enable FlashAttention
- `mp`: false - Mixed precision
- `filter_threshold`: 0.10 - Match threshold

## 🌐 API Endpoints

### Configuration
```bash
GET  /api/pipelines                    # List all
GET  /api/pipelines/{id}/template      # Get template
POST /api/pipelines/validate           # Validate
POST /api/pipelines/execute            # Execute
```

### Options
```bash
GET /api/pipelines/strategies          # Get strategies
GET /api/pipelines/quality-options     # Get quality
```

### WebSocket
```bash
WS /api/ws/pipeline/{run_id}           # Real-time logs
```

## 🧪 Quick Tests

### Test 1: List Pipelines
```bash
curl http://localhost:8000/api/pipelines
```

### Test 2: Get Template
```bash
curl http://localhost:8000/api/pipelines/superpoint+lightglue/template
```

### Test 3: Validate Config
```bash
curl -X POST http://localhost:8000/api/pipelines/validate \
  -H "Content-Type: application/json" \
  -d '{"general":{"geom_verification":"MAGSAC"},"extractor":{"name":"superpoint"},"matcher":{"name":"lightglue"}}'
```

## 🐛 Troubleshooting

### Backend won't start
```bash
pip install asyncssh pyyaml
```

### Frontend won't start
```bash
npm install
```

### Pipeline selector empty
- Check backend is running
- Check http://localhost:8000/api/pipelines
- Check browser console

### Config editor doesn't load
- Select a pipeline first
- Check browser console
- Verify template API works

### Logs don't stream
- Check WebSocket connection
- Check backend logs
- Verify RunPod connection

## 📁 Key Files

### Backend
- `backend/app/pipeline_configs.py` - Pipeline manager
- `backend/app/routes.py` - API endpoints
- `backend/app/connection.py` - SSH connection
- `backend/app/models.py` - Data models

### Frontend
- `frontend/src/components/PipelineSelector.tsx` - Pipeline selector
- `frontend/src/components/ConfigEditor.tsx` - Config editor
- `frontend/src/components/AdvancedOptions.tsx` - Advanced options
- `frontend/src/app/dashboard/page.tsx` - Main dashboard

### Config
- `config/*.yaml` - Pipeline templates

## 💡 Pro Tips

### For Best Results
1. Start with recommended pipelines (⭐)
2. Use default settings first
3. Use "matching_lowres" strategy
4. Use "medium" quality
5. Test with small datasets first

### For Speed
1. Use "lowest" quality
2. Disable tiling
3. Reduce max_keypoints
4. Use "sequential" strategy for ordered images

### For Accuracy
1. Use "highest" quality
2. Enable tiling for large images
3. Increase max_keypoints
4. Use "matching_lowres" strategy

### For Debugging
1. Check browser console (F12)
2. Check backend logs
3. Test API with curl
4. Verify RunPod connection first

## 📊 Status Indicators

- 🔴 Not Connected - Connect to RunPod
- 🟡 Connecting... - Wait
- 🟢 Connected - Ready to run
- ⏳ Running... - Pipeline executing
- ✅ Completed - Success!
- ❌ Failed - Check logs

## 🎯 Common Use Cases

### Use Case 1: Quick Test
```
Pipeline: SuperPoint + LightGlue
Strategy: matching_lowres
Quality: medium
Tiling: disabled
```

### Use Case 2: High Accuracy
```
Pipeline: DISK + LightGlue
Strategy: matching_lowres
Quality: highest
Tiling: enabled
```

### Use Case 3: Video Sequence
```
Pipeline: LoFTR
Strategy: sequential
Quality: medium
Overlap: 5
```

### Use Case 4: Large Dataset
```
Pipeline: SuperPoint + LightGlue
Strategy: retrieval
Quality: high
Tiling: enabled
```

## 📞 Help Resources

### Documentation
- `PIPELINE_CONFIG_QUICKSTART.md` - Quick start guide
- `PIPELINE_CONFIG_IMPLEMENTATION_SUMMARY.md` - Full details
- `PIPELINE_EXECUTION_INTEGRATION_COMPLETE.md` - Integration guide
- `IMPLEMENTATION_STATUS_FINAL.md` - Status report

### Online
- Backend API: http://localhost:8000/docs
- Frontend: http://localhost:3000/dashboard

## ⚡ Keyboard Shortcuts

- `Ctrl+Shift+I` - Open browser console
- `Ctrl+R` - Refresh page
- `Ctrl+C` - Stop backend/frontend

## 🎉 Success Checklist

- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Can list pipelines
- [ ] Can load template
- [ ] Can edit config (form)
- [ ] Can edit config (YAML)
- [ ] Form ↔ YAML sync works
- [ ] Validation works
- [ ] Can connect to RunPod
- [ ] Can run pipeline
- [ ] Logs stream in real-time
- [ ] Can see completion status

---

**Quick Reference Card v1.0**
**Last Updated**: 2026-04-24
**Status**: ✅ Complete

**Print this card and keep it handy! 📋**

