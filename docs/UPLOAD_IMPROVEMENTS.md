# Upload Improvements Summary

## ✅ Changes Made

### 1. Added Remove Button for Uploaded Files

**File**: `frontend/src/app/dashboard/page.tsx`

**Changes**:
- Added `handleFileRemove()` function to clear selected file
- Added "🗑️ Remove" button next to uploaded file info
- Button is disabled while pipeline is running
- Logs the removal action

**UI Update**:
```tsx
{selectedFile && (
  <div className="flex items-center justify-between">
    <p>✓ filename.zip (5.23 MB)</p>
    <button onClick={handleFileRemove}>
      🗑️ Remove
    </button>
  </div>
)}
```

### 2. Changed Upload Storage to Workspace Folder

**Files Updated**:
- `backend/app/config.py` - Added `runpod_uploads_dir` setting
- `backend/app/pipeline.py` - Updated upload destination

**Changes**:
- Added new config: `runpod_uploads_dir: str = "/workspace/uploads"`
- Uploads now go to `/workspace/uploads/` on RunPod (persistent storage)
- Creates uploads directory automatically if it doesn't exist
- Old location: `/workspace/upload_{run_id}.zip` (root of workspace)
- New location: `/workspace/uploads/upload_{run_id}.zip` (organized in subfolder)

**Benefits**:
- ✅ Uploads stored in persistent workspace
- ✅ Better organization (separate uploads folder)
- ✅ Survives pod restarts (workspace is persistent)
- ✅ Easy to clean up old uploads

---

## 🎯 How It Works Now

### Upload Flow

1. **User selects file** → File stored in browser memory
2. **User clicks "Run Pipeline"** → File uploaded to backend
3. **Backend saves locally** → Temporary storage in `./uploads/`
4. **Backend uploads to RunPod** → Transferred to `/workspace/uploads/`
5. **Extraction** → Unzipped to `/workspace/images/`
6. **Pipeline runs** → Uses images from `/workspace/images/`

### Remove Flow

1. **User clicks "🗑️ Remove"** → Clears selected file from state
2. **File removed from UI** → Upload area becomes available again
3. **Log entry added** → "🗑️ Removed selected file"
4. **Can select new file** → Upload area is re-enabled

---

## 📂 Directory Structure on RunPod

```
/workspace/
├── uploads/              # NEW: Uploaded ZIP files (persistent)
│   ├── upload_abc123.zip
│   └── upload_def456.zip
├── images/               # Extracted images
│   ├── image1.jpg
│   └── image2.jpg
├── yaml/                 # Pipeline configs
│   └── superpoint+lightglue.yaml
├── runs/                 # Pipeline outputs
│   └── abc123/
│       └── results/
└── deep-image-matching/  # DIM installation
```

---

## 🧪 Testing

### Test Remove Button

1. **Upload a file**:
   - Select a ZIP file
   - See file info displayed

2. **Click Remove**:
   - Click "🗑️ Remove" button
   - File info disappears
   - Upload area becomes available
   - Log shows "🗑️ Removed selected file"

3. **Upload another file**:
   - Select a different file
   - New file info displayed

### Test Workspace Storage

1. **Connect to RunPod**
2. **Upload and run pipeline**
3. **SSH into pod**:
   ```bash
   ssh -i key -p port root@host
   ```

4. **Check uploads directory**:
   ```bash
   ls -la /workspace/uploads/
   ```

5. **Should see**:
   ```
   upload_abc123.zip
   ```

---

## 🔧 Configuration

### Backend Config (`backend/app/config.py`)

```python
# Local storage (temporary)
upload_dir: str = "./uploads"
results_dir: str = "./results"

# RunPod storage (persistent)
runpod_workspace: str = "/workspace"
runpod_uploads_dir: str = "/workspace/uploads"  # NEW
runpod_images_dir: str = "/workspace/images"
runpod_yaml_dir: str = "/workspace/yaml"
runpod_runs_dir: str = "/workspace/runs"
```

### Environment Variables (`.env`)

No changes needed! The new `runpod_uploads_dir` uses a sensible default.

If you want to customize:
```env
RUNPOD_UPLOADS_DIR=/workspace/my-uploads
```

---

## 💡 Benefits

### Remove Button
- ✅ **Better UX** - Users can change their mind
- ✅ **Cleaner workflow** - No need to refresh page
- ✅ **Clear feedback** - Log entry confirms removal
- ✅ **Prevents errors** - Can't accidentally run with wrong file

### Workspace Storage
- ✅ **Persistent** - Survives pod restarts
- ✅ **Organized** - Separate folder for uploads
- ✅ **Debuggable** - Easy to check what was uploaded
- ✅ **Manageable** - Can clean up old uploads manually

---

## 🚀 Usage

### Removing an Uploaded File

```
1. Select file → "dataset.zip (125 MB)"
2. Click "🗑️ Remove"
3. File cleared → Upload area available
4. Select new file if needed
```

### Checking Uploaded Files on RunPod

```bash
# SSH into pod
ssh -i key -p port root@host

# List uploads
ls -la /workspace/uploads/

# Check specific upload
ls -lh /workspace/uploads/upload_abc123.zip

# Clean up old uploads (optional)
rm /workspace/uploads/upload_*.zip
```

---

## 📋 Future Improvements

### Potential Enhancements

1. **Upload History** - Show list of previous uploads
2. **Auto-cleanup** - Delete old uploads after X days
3. **Progress Bar** - Show upload progress percentage
4. **Drag to Replace** - Drag new file to replace current
5. **Multiple Files** - Support uploading multiple datasets

### Cleanup Script

You could add a cleanup endpoint:

```python
@router.post("/cleanup/uploads")
async def cleanup_old_uploads(days: int = 7):
    """Remove uploads older than X days"""
    command = f"find {settings.runpod_uploads_dir} -name 'upload_*.zip' -mtime +{days} -delete"
    result = await connection_manager.execute_command(command)
    return {"success": result.get("success"), "message": "Cleanup complete"}
```

---

## 🎉 Summary

Both improvements are now live:

1. ✅ **Remove button** - Users can remove uploaded files
2. ✅ **Workspace storage** - Uploads stored in `/workspace/uploads/`

The changes improve user experience and file organization! 🚀
