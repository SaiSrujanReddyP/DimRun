'use client'

import { useState } from 'react'
import { UserButton } from '@clerk/nextjs'
import ThemeToggle from '@/components/ThemeToggle'
import FileUpload from '@/components/FileUpload'
import LogViewer from '@/components/LogViewer'
import SetupPanel from '@/components/SetupPanel'
import RunPodConnection from '@/components/RunPodConnection'
import PipelineSelector from '@/components/PipelineSelector'
import ConfigEditor from '@/components/ConfigEditor'
import AdvancedOptions from '@/components/AdvancedOptions'
import { RunStatus } from '@/types'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

export default function DashboardPage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  
  // Pipeline configuration state
  const [pipelineId, setPipelineId] = useState<string>('')
  const [template, setTemplate] = useState<any>(null)
  const [pipelineConfig, setPipelineConfig] = useState<any>(null)
  const [yamlStr, setYamlStr] = useState<string>('')
  const [advancedOptions, setAdvancedOptions] = useState({
    strategy: 'matching_lowres',
    quality: 'medium',
    tiling: false,
    overlap: null as number | null
  })
  
  // Execution state
  const [logs, setLogs] = useState<string[]>([])
  const [isRunning, setIsRunning] = useState(false)
  const [runId, setRunId] = useState<string | null>(null)
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null)
  const [status, setStatus] = useState<RunStatus | null>(null)

  const handlePipelineSelect = (selectedPipelineId: string, selectedTemplate: any) => {
    setPipelineId(selectedPipelineId)
    setTemplate(selectedTemplate)
    setLogs(prev => [...prev, `Selected pipeline: ${selectedPipelineId}`])
  }

  const handleConfigChange = (config: any, yaml: string) => {
    setPipelineConfig(config)
    setYamlStr(yaml)
  }

  const handleOptionsChange = (options: any) => {
    setAdvancedOptions(options)
  }

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
    setLogs([`Selected file: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`])
  }

  const handleFileRemove = () => {
    setSelectedFile(null)
    setLogs(prev => [...prev, '🗑️ Removed selected file'])
  }

  const handleRun = async () => {
    if (!isConnected) {
      alert('⚠️ Please connect to your RunPod instance first')
      return
    }

    if (!selectedFile) {
      alert('⚠️ Please select a ZIP file first')
      return
    }

    if (!pipelineId || !pipelineConfig) {
      alert('⚠️ Please select and configure a pipeline first')
      return
    }

    setIsRunning(true)
    setLogs([])
    setDownloadUrl(null)
    setStatus(RunStatus.PENDING)

    try {
      // Step 1: Upload dataset file
      const formData = new FormData()
      formData.append('file', selectedFile)

      setLogs(prev => [...prev, '📤 Uploading dataset...'])
      const uploadResponse = await axios.post(`${API_URL}/api/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })

      const uploadRunId = uploadResponse.data.run_id
      setLogs(prev => [...prev, `✅ Upload complete. Run ID: ${uploadRunId}`])

      // Step 2: Prepare pipeline execution (upload YAML config)
      setLogs(prev => [...prev, '⚙️ Preparing pipeline configuration...'])
      
      const executeResponse = await axios.post(`${API_URL}/api/pipelines/execute`, {
        pipeline_id: pipelineId,
        config: pipelineConfig,
        strategy: advancedOptions.strategy,
        quality: advancedOptions.quality,
        tiling: advancedOptions.tiling,
        overlap: advancedOptions.overlap
      })

      const pipelineRunId = executeResponse.data.run_id
      setRunId(pipelineRunId)
      
      setLogs(prev => [...prev, `✅ Configuration uploaded to ${executeResponse.data.yaml_path}`])
      setLogs(prev => [...prev, `📋 Command: ${executeResponse.data.command}`])
      setLogs(prev => [...prev, '🚀 Starting pipeline execution...'])
      setLogs(prev => [...prev, ''])

      // Step 3: Connect to WebSocket for real-time logs
      const ws = new WebSocket(`${WS_URL}/api/ws/pipeline/${pipelineRunId}`)

      ws.onopen = () => {
        setLogs(prev => [...prev, '🔗 Connected to pipeline execution stream'])
        setStatus(RunStatus.PROCESSING)
      }

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)
        
        if (data.status) {
          setStatus(data.status as RunStatus)
        }

        if (data.type === 'log' && data.message) {
          setLogs(prev => [...prev, data.message])
        }

        if (data.message && !data.type) {
          setLogs(prev => [...prev, data.message])
        }

        if (data.error) {
          setLogs(prev => [...prev, `❌ ERROR: ${data.error}`])
        }

        if (data.download_url) {
          setDownloadUrl(`${API_URL}${data.download_url}`)
          setLogs(prev => [...prev, ''])
          setLogs(prev => [...prev, '✅ Pipeline completed successfully!'])
          setLogs(prev => [...prev, '📥 Results are ready for download'])
        }
      }

      ws.onerror = (error) => {
        setLogs(prev => [...prev, `❌ WebSocket error: ${error}`])
        setIsRunning(false)
        setStatus(RunStatus.FAILED)
      }

      ws.onclose = () => {
        setLogs(prev => [...prev, '🔌 Pipeline execution stream closed'])
        setIsRunning(false)
      }

    } catch (error: any) {
      setLogs(prev => [...prev, `❌ Error: ${error.response?.data?.detail || error.message}`])
      setStatus(RunStatus.FAILED)
      setIsRunning(false)
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-950 p-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              Deep Image Matching Pipeline Runner
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Run DIM pipelines on RunPod GPU instances
            </p>
          </div>
          <div className="flex items-center gap-4">
            <ThemeToggle />
            <UserButton afterSignOutUrl="/" />
          </div>
        </header>

        {/* RunPod Connection Panel - ALWAYS FIRST */}
        <RunPodConnection onConnectionChange={setIsConnected} />

        {/* Setup Panel */}
        <SetupPanel 
          onSetupComplete={() => setLogs(prev => [...prev, '✅ Environment is ready for pipeline execution'])}
          disabled={!isConnected}
        />

        {/* Pipeline Selector */}
        <PipelineSelector
          onPipelineSelect={handlePipelineSelect}
          disabled={isRunning}
        />

        {/* Config Editor */}
        {pipelineId && template && (
          <ConfigEditor
            pipelineId={pipelineId}
            template={template}
            onConfigChange={handleConfigChange}
            disabled={isRunning}
          />
        )}

        {/* Advanced Options */}
        {pipelineId && (
          <AdvancedOptions
            onOptionsChange={handleOptionsChange}
            disabled={isRunning}
          />
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column */}
          <div className="space-y-6">
            {/* File Upload */}
            <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow">
              <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
                4. Upload Dataset
              </h2>
              <FileUpload 
                onFileSelect={handleFileSelect}
                onFileRemove={handleFileRemove}
                selectedFile={selectedFile}
                disabled={isRunning || !isConnected}
              />
              {!isConnected && (
                <div className="mt-4 p-3 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded">
                  <p className="text-sm text-yellow-800 dark:text-yellow-200">
                    Connect to RunPod first to upload files
                  </p>
                </div>
              )}
            </div>

            {/* Run Button */}
            <button
              onClick={handleRun}
              disabled={!selectedFile || !pipelineId || isRunning || !isConnected}
              className={`w-full py-4 px-6 rounded-lg font-semibold text-white text-lg transition-colors
                ${!selectedFile || !pipelineId || isRunning || !isConnected
                  ? 'bg-gray-400 dark:bg-gray-700 cursor-not-allowed'
                  : 'bg-blue-600 dark:bg-blue-500 hover:bg-blue-700 dark:hover:bg-blue-600'
                }`}
            >
              {isRunning ? 'Running...' : '5. Run Pipeline'}
            </button>

            {/* Download Button */}
            {downloadUrl && (
              <a
                href={downloadUrl}
                download
                className="block w-full py-4 px-6 rounded-lg font-semibold text-white text-lg bg-green-600 dark:bg-green-500 hover:bg-green-700 dark:hover:bg-green-600 text-center transition-colors"
              >
                Download Results
              </a>
            )}
          </div>

          {/* Right Column - Logs */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-gray-800 dark:text-white">
                Pipeline Logs
              </h2>
              {status && (
                <span className={`px-3 py-1 rounded-full text-sm font-medium
                  ${status === RunStatus.COMPLETED ? 'bg-green-100 text-green-800' :
                    status === RunStatus.FAILED ? 'bg-red-100 text-red-800' :
                    status === RunStatus.PROCESSING ? 'bg-blue-100 text-blue-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                  {status}
                </span>
              )}
            </div>
            <LogViewer logs={logs} isRunning={isRunning} />
          </div>
        </div>
      </div>
    </main>
  )
}
