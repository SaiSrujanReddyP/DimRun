'use client'

import { useState, useEffect } from 'react'
import { SetupStatus, SetupCheckResponse } from '@/types'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

interface SetupPanelProps {
  onSetupComplete?: () => void
  disabled?: boolean
}

export default function SetupPanel({ onSetupComplete, disabled = false }: SetupPanelProps) {
  const [setupStatus, setSetupStatus] = useState<SetupStatus>(SetupStatus.NOT_STARTED)
  const [logs, setLogs] = useState<string[]>([])
  const [envStatus, setEnvStatus] = useState<SetupCheckResponse | null>(null)
  const [isChecking, setIsChecking] = useState(false)
  const [showLogs, setShowLogs] = useState(false)

  useEffect(() => {
    checkEnvironment()
  }, [])

  const checkEnvironment = async () => {
    setIsChecking(true)
    try {
      const response = await axios.get(`${API_URL}/api/setup/check`)
      setEnvStatus(response.data)
      
      if (response.data.dim_installed && response.data.workspace_ready) {
        setSetupStatus(SetupStatus.COMPLETED)
      }
    } catch (error: any) {
      console.error('Failed to check environment:', error)
      setLogs(prev => [...prev, `Error checking environment: ${error.message}`])
    } finally {
      setIsChecking(false)
    }
  }

  const startSetup = (reinstall: boolean = false) => {
    setSetupStatus(SetupStatus.IN_PROGRESS)
    setLogs([])
    setShowLogs(true)

    const ws = new WebSocket(`${WS_URL}/api/ws/setup?reinstall=${reinstall}`)

    ws.onopen = () => {
      setLogs(prev => [...prev, 'Connected to setup service...'])
    }

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)

      if (data.status) {
        if (data.status === 'completed') {
          setSetupStatus(SetupStatus.COMPLETED)
          setLogs(prev => [...prev, data.message])
          setEnvStatus({
            dim_installed: data.dim_installed,
            workspace_ready: data.workspace_ready,
            gpu_available: data.gpu_available,
            message: data.message
          })
          if (onSetupComplete) {
            onSetupComplete()
          }
        } else if (data.status === 'failed') {
          setSetupStatus(SetupStatus.FAILED)
          setLogs(prev => [...prev, (data.error || data.message)])
        } else {
          setLogs(prev => [...prev, data.message])
        }
      }

      if (data.message && data.type === 'log') {
        setLogs(prev => [...prev, data.message])
      }
    }

    ws.onerror = (error) => {
      setLogs(prev => [...prev, `WebSocket error: ${error}`])
      setSetupStatus(SetupStatus.FAILED)
    }

    ws.onclose = () => {
      setLogs(prev => [...prev, 'Connection closed'])
    }
  }

  const getStatusBadge = () => {
    if (!envStatus) return null

    const allReady = envStatus.dim_installed && envStatus.workspace_ready && envStatus.gpu_available

    return (
      <div className="flex flex-wrap gap-2 text-sm">
        <span className={`px-2 py-1 rounded ${envStatus.dim_installed ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
          DIM: {envStatus.dim_installed ? 'Installed' : 'Not Installed'}
        </span>
        <span className={`px-2 py-1 rounded ${envStatus.workspace_ready ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
          Workspace: {envStatus.workspace_ready ? 'Ready' : 'Not Ready'}
        </span>
        <span className={`px-2 py-1 rounded ${envStatus.gpu_available ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}`}>
          GPU: {envStatus.gpu_available ? 'Available' : 'Not Available'}
        </span>
      </div>
    )
  }

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-xl font-semibold text-gray-800 dark:text-white">RunPod Environment</h2>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
            Prepare your RunPod instance for Deep Image Matching
          </p>
        </div>
        
        {setupStatus === SetupStatus.COMPLETED && (
          <div className="flex items-center text-green-600">
            <svg className="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span className="font-medium">Ready</span>
          </div>
        )}
      </div>

      {/* Status Badges */}
      {envStatus && (
        <div className="mb-4">
          {getStatusBadge()}
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-3">
        <button
          onClick={() => startSetup(false)}
          disabled={setupStatus === SetupStatus.IN_PROGRESS || isChecking || disabled}
          className={`px-4 py-2 rounded-lg font-medium transition-colors ${
            setupStatus === SetupStatus.IN_PROGRESS || isChecking || disabled
              ? 'bg-gray-400 dark:bg-gray-700 cursor-not-allowed text-white'
              : setupStatus === SetupStatus.COMPLETED
              ? 'bg-green-600 dark:bg-green-500 hover:bg-green-700 dark:hover:bg-green-600 text-white'
              : 'bg-blue-600 dark:bg-blue-500 hover:bg-blue-700 dark:hover:bg-blue-600 text-white'
          }`}
        >
          {setupStatus === SetupStatus.IN_PROGRESS ? (
            <span className="flex items-center">
              <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Setting up...
            </span>
          ) : setupStatus === SetupStatus.COMPLETED ? (
            'Environment Ready'
          ) : (
            'Setup Environment'
          )}
        </button>

        {envStatus?.dim_installed && (
          <button
            onClick={() => startSetup(true)}
            disabled={setupStatus === SetupStatus.IN_PROGRESS || isChecking || disabled}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              setupStatus === SetupStatus.IN_PROGRESS || isChecking || disabled
                ? 'bg-gray-400 dark:bg-gray-700 cursor-not-allowed text-white'
                : 'bg-orange-600 dark:bg-orange-500 hover:bg-orange-700 dark:hover:bg-orange-600 text-white'
            }`}
          >
            Reinstall Environment
          </button>
        )}

        <button
          onClick={checkEnvironment}
          disabled={setupStatus === SetupStatus.IN_PROGRESS || isChecking || disabled}
          className="px-4 py-2 rounded-lg font-medium bg-gray-600 dark:bg-gray-700 hover:bg-gray-700 dark:hover:bg-gray-600 text-white transition-colors disabled:bg-gray-400 dark:disabled:bg-gray-800 disabled:cursor-not-allowed"
        >
          {isChecking ? 'Checking...' : 'Check Status'}
        </button>

        {logs.length > 0 && (
          <button
            onClick={() => setShowLogs(!showLogs)}
            className="px-4 py-2 rounded-lg font-medium bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-800 dark:text-white transition-colors"
          >
            {showLogs ? 'Hide Logs' : 'Show Logs'}
          </button>
        )}
      </div>

      {/* Logs Panel */}
      {showLogs && logs.length > 0 && (
        <div className="mt-4 bg-gray-900 rounded-lg p-4 max-h-96 overflow-y-auto">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-medium text-gray-300">Setup Logs</h3>
            <button
              onClick={() => setLogs([])}
              className="text-xs text-gray-400 hover:text-gray-200"
            >
              Clear
            </button>
          </div>
          <div className="space-y-1 font-mono text-sm">
            {logs.map((log, index) => (
              <div
                key={index}
                className={`${
                  log.includes('ERROR') || log.includes('Failed')
                    ? 'text-red-400'
                    : log.includes('SUCCESS') || log.includes('completed')
                    ? 'text-green-400'
                    : log.includes('WARNING')
                    ? 'text-yellow-400'
                    : log.includes('===')
                    ? 'text-blue-400 font-bold'
                    : 'text-gray-300'
                }`}
              >
                {log}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Help Text */}
      {setupStatus === SetupStatus.NOT_STARTED && !envStatus?.dim_installed && (
        <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded text-sm text-blue-800">
          <strong>First time?</strong> Click "Setup Environment" to install Deep Image Matching and prepare your RunPod instance.
        </div>
      )}

      {setupStatus === SetupStatus.FAILED && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded text-sm text-red-800">
          <strong>Setup failed.</strong> Please check the logs above and try again. Make sure your RunPod instance is running and accessible.
        </div>
      )}
    </div>
  )
}
