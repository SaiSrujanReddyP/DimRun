'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface ConnectionDetails {
  host: string
  port: number
  username: string
  privateKey: string
}

interface ConnectionStatus {
  connected: boolean
  message: string
  details?: {
    host: string
    port: number
    username: string
    pod_id?: string
  }
  podInfo?: {
    workspace: boolean
    gpu: boolean
    dim: boolean
  }
}

interface RunPodConnectionProps {
  onConnectionChange: (connected: boolean) => void
}

export default function RunPodConnection({ onConnectionChange }: RunPodConnectionProps) {
  const [details, setDetails] = useState<ConnectionDetails>({
    host: '',
    port: 22,
    username: 'root',
    privateKey: ''
  })
  
  const [status, setStatus] = useState<'disconnected' | 'connecting' | 'connected'>('disconnected')
  const [statusMessage, setStatusMessage] = useState<string>('Not connected')
  const [showKey, setShowKey] = useState(false)
  const [gpuOutput, setGpuOutput] = useState<string>('')
  const [showGpuOutput, setShowGpuOutput] = useState(false)
  const [isTestingConnection, setIsTestingConnection] = useState(false)
  const [podId, setPodId] = useState<string | null>(null)

  // Check connection status on mount
  useEffect(() => {
    checkConnectionStatus()
  }, [])

  const checkConnectionStatus = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/connection/status`)
      if (response.data.connected) {
        setStatus('connected')
        setStatusMessage(response.data.message || 'Connected')
        setPodId(response.data.details?.pod_id || null)
        onConnectionChange(true)
      } else {
        setStatus('disconnected')
        setStatusMessage('Not connected')
        setPodId(null)
        onConnectionChange(false)
      }
    } catch (error) {
      setStatus('disconnected')
      setStatusMessage('Not connected')
      setPodId(null)
      onConnectionChange(false)
    }
  }

  const handleConnect = async () => {
    if (!details.host || !details.privateKey) {
      alert('Please provide SSH Host and SSH Private Key')
      return
    }

    setStatus('connecting')
    setStatusMessage('Connecting...')

    try {
      const response = await axios.post(`${API_URL}/api/connection/connect`, details)
      
      if (response.data.success) {
        setStatus('connected')
        setStatusMessage(response.data.message || 'Connected successfully')
        
        // Extract pod ID from host if it's a proxy connection
        let extractedPodId = null
        if (details.host.includes('.proxy.runpod.net')) {
          extractedPodId = details.host.split('.proxy.runpod.net')[0]
        } else if (details.host.includes('.runpod.io')) {
          extractedPodId = details.host.split('.')[0]
        }
        setPodId(extractedPodId)
        
        onConnectionChange(true)
      } else {
        setStatus('disconnected')
        setStatusMessage(response.data.message || 'Connection failed')
        setPodId(null)
        onConnectionChange(false)
      }
    } catch (error: any) {
      setStatus('disconnected')
      setStatusMessage(error.response?.data?.detail || 'Connection failed')
      setPodId(null)
      onConnectionChange(false)
    }
  }

  const handleTestConnection = async () => {
    if (!details.host || !details.privateKey) {
      alert('Please provide Pod IP and SSH Private Key')
      return
    }

    setIsTestingConnection(true)
    setStatusMessage('Testing connection...')

    try {
      const response = await axios.post(`${API_URL}/api/connection/test`, details)
      
      if (response.data.success) {
        alert(`Connection Test Successful!\n\n${response.data.message}`)
      } else {
        alert(`Connection Test Failed\n\n${response.data.message}`)
      }
    } catch (error: any) {
      alert(`Connection Test Failed\n\n${error.response?.data?.detail || 'Unknown error'}`)
    } finally {
      setIsTestingConnection(false)
    }
  }

  const handleDisconnect = async () => {
    try {
      await axios.post(`${API_URL}/api/connection/disconnect`)
      setStatus('disconnected')
      setStatusMessage('Disconnected')
      setPodId(null)
      onConnectionChange(false)
    } catch (error) {
      console.error('Disconnect error:', error)
    }
  }

  const handleTestKey = async () => {
    if (!details.privateKey) {
      alert('Please enter a private key first')
      return
    }

    try {
      const response = await axios.post(`${API_URL}/api/connection/test-key`, details)
      
      if (response.data.success) {
        alert(`Key Format Valid!\n\n${response.data.message}`)
      } else {
        alert(`Key Format Invalid\n\n${response.data.message}`)
      }
    } catch (error: any) {
      alert(`Key Test Failed\n\n${error.response?.data?.detail || error.message}`)
    }
  }

  const handleCheckGPU = async () => {
    if (status !== 'connected') {
      alert('Please connect to RunPod first')
      return
    }

    setShowGpuOutput(true)
    setGpuOutput('Checking GPU...')

    try {
      const response = await axios.get(`${API_URL}/api/connection/gpu`)
      setGpuOutput(response.data.output || 'No GPU information available')
    } catch (error: any) {
      setGpuOutput(`Error: ${error.response?.data?.detail || 'Failed to check GPU'}`)
    }
  }

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (event) => {
        const key = event.target?.result as string
        setDetails({ ...details, privateKey: key })
      }
      reader.readAsText(file)
    }
  }

  const getStatusIcon = () => {
    switch (status) {
      case 'connected':
        return '●'
      case 'connecting':
        return '●'
      default:
        return '●'
    }
  }

  const getStatusColor = () => {
    switch (status) {
      case 'connected':
        return 'text-green-600'
      case 'connecting':
        return 'text-yellow-600'
      default:
        return 'text-red-600'
    }
  }

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-gray-800 dark:text-white">
          RunPod Connection
        </h2>
        <div className={`flex items-center space-x-2 ${getStatusColor()}`}>
          <span className="text-2xl">{getStatusIcon()}</span>
          <span className="font-medium">{statusMessage}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        {/* SSH Host */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            SSH Host (IP or Hostname) *
          </label>
          <input
            type="text"
            value={details.host}
            onChange={(e) => setDetails({ ...details, host: e.target.value })}
            placeholder="e.g. 74.xx.xx.xx or pod-id.proxy.runpod.net"
            disabled={status === 'connected'}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 bg-white dark:bg-gray-800"
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            Copy from RunPod Console → Connect → SSH command
          </p>
        </div>

        {/* SSH Port */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            SSH Port *
          </label>
          <input
            type="number"
            value={details.port}
            onChange={(e) => setDetails({ ...details, port: parseInt(e.target.value) || 22 })}
            placeholder="e.g. 22, 14441, 15522"
            disabled={status === 'connected'}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 bg-white dark:bg-gray-800"
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            Port from RunPod SSH command (often not 22)
          </p>
        </div>

        {/* SSH Username */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            SSH Username
          </label>
          <input
            type="text"
            value={details.username}
            onChange={(e) => setDetails({ ...details, username: e.target.value })}
            placeholder="root"
            disabled={status === 'connected'}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 bg-white dark:bg-gray-800"
          />
        </div>

        {/* File Upload */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Upload SSH Key
          </label>
          <input
            type="file"
            accept=".pem,.key,.txt"
            onChange={handleFileUpload}
            disabled={status === 'connected'}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 bg-white dark:bg-gray-800 text-gray-900 dark:text-white file:mr-4 file:py-1 file:px-4 file:rounded file:border-0 file:text-sm file:font-semibold file:bg-blue-50 dark:file:bg-blue-900 file:text-blue-700 dark:file:text-blue-200 hover:file:bg-blue-100 dark:hover:file:bg-blue-800"
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            RSA or Ed25519 private key (PEM format)
          </p>
        </div>
      </div>

      {/* SSH Private Key Textarea */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-1">
          <label className="block text-sm font-medium text-gray-700">
            SSH Private Key *
          </label>
          <button
            type="button"
            onClick={() => setShowKey(!showKey)}
            className="text-sm text-blue-600 hover:text-blue-800"
          >
            {showKey ? 'Hide' : 'Show'}
          </button>
        </div>
        <textarea
          value={details.privateKey}
          onChange={(e) => setDetails({ ...details, privateKey: e.target.value })}
          placeholder="-----BEGIN RSA PRIVATE KEY-----&#10;...&#10;-----END RSA PRIVATE KEY-----"
          disabled={status === 'connected'}
          rows={showKey ? 8 : 3}
          className={`w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 font-mono text-sm text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 bg-white dark:bg-gray-800 ${
            showKey ? '' : 'text-security-disc'
          }`}
          style={showKey ? {} : { WebkitTextSecurity: 'disc' }}
        />
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
          Your private key is stored in session memory only and never saved to disk
        </p>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-3 mb-4">
        {status === 'disconnected' && (
          <>
            <button
              onClick={handleConnect}
              disabled={!details.host || !details.privateKey}
              className="px-4 py-2 bg-blue-600 dark:bg-blue-500 text-white rounded-md hover:bg-blue-700 dark:hover:bg-blue-600 disabled:bg-gray-400 dark:disabled:bg-gray-700 disabled:cursor-not-allowed font-medium transition-colors"
            >
              Connect
            </button>
            <button
              onClick={handleTestConnection}
              disabled={!details.host || !details.privateKey || isTestingConnection}
              className="px-4 py-2 bg-green-600 dark:bg-green-500 text-white rounded-md hover:bg-green-700 dark:hover:bg-green-600 disabled:bg-gray-400 dark:disabled:bg-gray-700 disabled:cursor-not-allowed font-medium transition-colors"
            >
              {isTestingConnection ? 'Testing...' : 'Test Connection'}
            </button>
            <button
              onClick={handleTestKey}
              disabled={!details.privateKey}
              className="px-4 py-2 bg-purple-600 dark:bg-purple-500 text-white rounded-md hover:bg-purple-700 dark:hover:bg-purple-600 disabled:bg-gray-400 dark:disabled:bg-gray-700 disabled:cursor-not-allowed font-medium transition-colors"
            >
              Test Key Format
            </button>
          </>
        )}

        {status === 'connected' && (
          <>
            <button
              onClick={handleDisconnect}
              className="px-4 py-2 bg-red-600 dark:bg-red-500 text-white rounded-md hover:bg-red-700 dark:hover:bg-red-600 font-medium transition-colors"
            >
              Disconnect
            </button>
            <button
              onClick={handleCheckGPU}
              className="px-4 py-2 bg-purple-600 dark:bg-purple-500 text-white rounded-md hover:bg-purple-700 dark:hover:bg-purple-600 font-medium transition-colors"
            >
              Check GPU
            </button>
            <button
              onClick={() => {
                // Hardcoded Jupyter Lab URL
                const jupyterUrl = 'https://es9509futawud9-8888.proxy.runpod.net/lab'
                window.open(jupyterUrl, '_blank')
              }}
              className="px-4 py-2 bg-orange-600 dark:bg-orange-500 text-white rounded-md hover:bg-orange-700 dark:hover:bg-orange-600 font-medium transition-colors"
            >
              Open Jupyter Lab
            </button>
            <button
              onClick={() => {
                // Hardcoded Web Terminal URL
                const terminalUrl = 'https://es9509futawud9-19123.proxy.runpod.net/bdrxls37zk3czlr8uhtdd44j55x9z97v/'
                window.open(terminalUrl, '_blank')
              }}
              className="px-4 py-2 bg-indigo-600 dark:bg-indigo-500 text-white rounded-md hover:bg-indigo-700 dark:hover:bg-indigo-600 font-medium transition-colors"
            >
              Open Web Terminal
            </button>
          </>
        )}
      </div>

      {/* GPU Output */}
      {showGpuOutput && (
        <div className="mt-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-semibold text-gray-700">GPU Information</h3>
            <button
              onClick={() => setShowGpuOutput(false)}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              ✕ Close
            </button>
          </div>
          <pre className="bg-gray-900 text-green-400 p-4 rounded-md overflow-x-auto text-xs font-mono">
            {gpuOutput}
          </pre>
        </div>
      )}

      {/* Connection Info */}
      {status === 'connected' && (
        <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-md">
          <p className="text-sm text-green-800">
            Connected to <strong>{details.username}@{details.host}:{details.port}</strong>
          </p>
          {podId && (
            <p className="text-xs text-green-600 mt-1">
              Pod ID: <strong>{podId}</strong> (using RunPod proxy URLs)
            </p>
          )}
          <p className="text-xs text-green-600 mt-1">
            You can now upload datasets and run pipelines
          </p>
        </div>
      )}

      {/* Warning when not connected */}
      {status === 'disconnected' && (
        <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
          <p className="text-sm text-yellow-800">
            Please connect to your RunPod instance before running pipelines
          </p>
        </div>
      )}
    </div>
  )
}
