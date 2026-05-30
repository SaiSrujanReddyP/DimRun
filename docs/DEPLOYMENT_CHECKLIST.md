# Deployment Checklist

Use this checklist to ensure your Deep Image Matching Pipeline Runner is properly configured and ready for use.

## Pre-Deployment

### RunPod Setup
- [ ] RunPod account created
- [ ] GPU pod deployed and running
- [ ] SSH access configured
- [ ] SSH connection tested successfully
- [ ] Deep Image Matching installed on pod
- [ ] Workspace directories created (`/workspace/images`, `/workspace/yaml`, `/workspace/runs`)
- [ ] Camera configuration file created
- [ ] GPU status verified with `nvidia-smi`

### Local Environment
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] Git installed
- [ ] Repository cloned
- [ ] SSH keys generated (if needed)

## Backend Configuration

### Installation
- [ ] Virtual environment created
- [ ] Virtual environment activated
- [ ] Dependencies installed from `requirements.txt`
- [ ] No installation errors

### Configuration
- [ ] `.env` file created from `.env.example`
- [ ] `RUNPOD_SSH_HOST` configured
- [ ] `RUNPOD_SSH_PORT` configured
- [ ] `RUNPOD_SSH_USER` configured
- [ ] `RUNPOD_SSH_KEY_PATH` configured and points to valid key
- [ ] SSH key file permissions set correctly (600)
- [ ] `UPLOAD_DIR` and `RESULTS_DIR` directories created
- [ ] `CORS_ORIGINS` configured for frontend URL

### Testing
- [ ] Backend starts without errors: `uvicorn app.main:app --reload`
- [ ] Root endpoint accessible: http://localhost:8000
- [ ] API docs accessible: http://localhost:8000/docs
- [ ] Health check returns success: http://localhost:8000/api/health
- [ ] `runpod_connected: true` in health check
- [ ] `gpu_available: true` in health check
- [ ] No errors in terminal logs

## Frontend Configuration

### Installation
- [ ] Dependencies installed: `npm install`
- [ ] No installation errors or warnings

### Configuration
- [ ] `.env.local` file created from `.env.local.example`
- [ ] `NEXT_PUBLIC_API_URL` points to backend (http://localhost:8000)
- [ ] `NEXT_PUBLIC_WS_URL` points to backend WebSocket (ws://localhost:8000)

### Testing
- [ ] Frontend starts without errors: `npm run dev`
- [ ] Application accessible: http://localhost:3000
- [ ] UI loads correctly
- [ ] No console errors in browser
- [ ] File upload area visible
- [ ] Configuration panel visible
- [ ] Log viewer visible

## Integration Testing

### File Upload
- [ ] Test ZIP file prepared (contains images)
- [ ] Drag-and-drop works
- [ ] File selection dialog works
- [ ] Upload completes successfully
- [ ] Success message displayed
- [ ] Run ID generated

### Pipeline Configuration
- [ ] Pipeline dropdown works
- [ ] Strategy dropdown works
- [ ] Quality dropdown works
- [ ] Overlap input works (for sequential)
- [ ] Tiling checkbox works
- [ ] Configuration changes reflected in UI

### Pipeline Execution
- [ ] "Run Pipeline" button enabled after upload
- [ ] Pipeline starts when button clicked
- [ ] WebSocket connection established
- [ ] Logs appear in real-time
- [ ] Status updates correctly (uploading → processing → completed)
- [ ] No errors in logs
- [ ] Pipeline completes successfully

### Result Download
- [ ] Download button appears after completion
- [ ] Download starts when button clicked
- [ ] File downloads successfully
- [ ] Downloaded file is valid tar.gz
- [ ] Extracted results contain expected files

## Production Readiness

### Security
- [ ] SSH keys stored securely (not in repository)
- [ ] Environment files not committed to git
- [ ] CORS origins restricted to known domains
- [ ] File upload size limits configured
- [ ] File type validation working
- [ ] HTTPS configured (for production)
- [ ] WSS configured (for production)

### Performance
- [ ] Upload speed acceptable
- [ ] Pipeline execution time reasonable
- [ ] Log streaming smooth
- [ ] Download speed acceptable
- [ ] No memory leaks observed
- [ ] GPU utilization monitored

### Monitoring
- [ ] Backend logs configured
- [ ] Frontend logs configured
- [ ] Error tracking set up
- [ ] GPU monitoring set up
- [ ] Disk usage monitoring set up
- [ ] Cost tracking configured

### Documentation
- [ ] README.md reviewed
- [ ] QUICKSTART.md reviewed
- [ ] SETUP_GUIDE.md reviewed
- [ ] API.md reviewed
- [ ] PIPELINES.md reviewed
- [ ] DEPLOYMENT.md reviewed

## Optional Enhancements

### Docker Deployment
- [ ] Docker installed
- [ ] Docker Compose installed
- [ ] `docker-compose.yml` configured
- [ ] Services start: `docker-compose up -d`
- [ ] Services accessible
- [ ] Logs viewable: `docker-compose logs -f`

### Advanced Features
- [ ] Multiple pipeline presets configured
- [ ] Custom camera configurations added
- [ ] Cleanup jobs scheduled
- [ ] Backup strategy implemented
- [ ] Monitoring dashboard set up
- [ ] Alerting configured

### Testing
- [ ] Backend tests pass: `pytest`
- [ ] Manual test cases documented
- [ ] Edge cases tested
- [ ] Error scenarios tested
- [ ] Load testing performed (if needed)

## Post-Deployment

### Verification
- [ ] All endpoints responding
- [ ] WebSocket connections stable
- [ ] File uploads working
- [ ] Pipeline execution working
- [ ] Downloads working
- [ ] No errors in logs

### User Acceptance
- [ ] Test with real datasets
- [ ] Verify results quality
- [ ] Check processing times
- [ ] Validate output format
- [ ] Confirm user experience

### Maintenance
- [ ] Cleanup old files regularly
- [ ] Monitor disk usage
- [ ] Monitor GPU costs
- [ ] Update dependencies periodically
- [ ] Review logs for errors
- [ ] Backup important data

## Troubleshooting Checklist

If something doesn't work, check:

### Backend Issues
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] `.env` file exists and configured
- [ ] Port 8000 available
- [ ] SSH key path correct
- [ ] SSH key permissions correct (600)
- [ ] RunPod pod running
- [ ] Network connectivity to RunPod

### Frontend Issues
- [ ] Dependencies installed
- [ ] `.env.local` file exists
- [ ] Port 3000 available
- [ ] Backend URL correct
- [ ] Backend running and accessible
- [ ] No CORS errors in console

### RunPod Issues
- [ ] Pod status is "Running"
- [ ] GPU available
- [ ] Disk space available
- [ ] DIM installed
- [ ] Workspace directories exist
- [ ] SSH access working

### Pipeline Issues
- [ ] Images valid format
- [ ] ZIP file not corrupted
- [ ] Sufficient GPU memory
- [ ] Sufficient disk space
- [ ] DIM command correct
- [ ] Configuration valid

## Success Criteria

Your deployment is successful when:

✅ Backend starts without errors
✅ Frontend loads correctly
✅ Health check shows RunPod connected
✅ File upload completes
✅ Pipeline executes successfully
✅ Logs stream in real-time
✅ Results download successfully
✅ No errors in logs or console

## Next Steps After Deployment

1. **Test with Real Data**
   - Upload actual datasets
   - Verify results quality
   - Measure processing times

2. **Optimize Configuration**
   - Tune pipeline parameters
   - Adjust quality settings
   - Configure presets

3. **Set Up Monitoring**
   - Monitor GPU usage
   - Track costs
   - Set up alerts

4. **Plan for Scale**
   - Consider multiple pods
   - Implement job queue
   - Add load balancing

5. **Gather Feedback**
   - Document issues
   - Collect user feedback
   - Plan improvements

## Support Resources

- **Documentation**: `/docs` directory
- **Quick Start**: `QUICKSTART.md`
- **Setup Guide**: `SETUP_GUIDE.md`
- **API Reference**: http://localhost:8000/docs
- **Project Summary**: `PROJECT_SUMMARY.md`

---

**Date Completed**: _______________

**Deployed By**: _______________

**Notes**: _______________________________________________
