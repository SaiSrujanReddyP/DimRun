'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Pipeline {
  id: string
  name: string
  description: string
  extractor: string
  matcher: string
  recommended: boolean
}

interface PipelineSelectorProps {
  onPipelineSelect: (pipelineId: string, template: any) => void
  disabled?: boolean
}

export default function PipelineSelector({ onPipelineSelect, disabled = false }: PipelineSelectorProps) {
  const [pipelines, setPipelines] = useState<Pipeline[]>([])
  const [selectedPipeline, setSelectedPipeline] = useState<string>('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')

  useEffect(() => {
    loadPipelines()
  }, [])

  const loadPipelines = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`${API_URL}/api/pipelines`)
      setPipelines(response.data)
      setError('')
    } catch (err: any) {
      setError('Failed to load pipelines')
      console.error('Failed to load pipelines:', err)
    } finally {
      setLoading(false)
    }
  }

  const handlePipelineChange = async (pipelineId: string) => {
    if (!pipelineId) return

    setSelectedPipeline(pipelineId)

    try {
      // Load template for selected pipeline
      const response = await axios.get(`${API_URL}/api/pipelines/${pipelineId}/template`)
      onPipelineSelect(pipelineId, response.data)
    } catch (err: any) {
      setError(`Failed to load template for ${pipelineId}`)
      console.error('Failed to load template:', err)
    }
  }

  if (loading) {
    return (
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
        <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
          1. Select Pipeline
        </h2>
        <div className="text-gray-600 dark:text-gray-400">Loading pipelines...</div>
      </div>
    )
  }

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
      <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
        1. Select Pipeline
      </h2>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm text-red-800">{error}</p>
        </div>
      )}

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Choose a pipeline configuration
        </label>
        <select
          value={selectedPipeline}
          onChange={(e) => handlePipelineChange(e.target.value)}
          disabled={disabled}
          className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
        >
          <option value="">-- Select a pipeline --</option>
          {pipelines.map((pipeline) => (
            <option key={pipeline.id} value={pipeline.id}>
              {pipeline.name}
            </option>
          ))}
        </select>
      </div>

      {selectedPipeline && (
        <div className="p-4 bg-blue-50 border border-blue-200 rounded-md">
          {pipelines
            .filter((p) => p.id === selectedPipeline)
            .map((pipeline) => (
              <div key={pipeline.id}>
                <h3 className="font-semibold text-blue-900 mb-2">
                  {pipeline.name}
                </h3>
                <p className="text-sm text-blue-800 mb-2">
                  {pipeline.description}
                </p>
                <div className="text-xs text-blue-700">
                  <span className="font-medium">Extractor:</span> {pipeline.extractor}
                  {' • '}
                  <span className="font-medium">Matcher:</span> {pipeline.matcher}
                </div>
              </div>
            ))}
        </div>
      )}
    </div>
  )
}
