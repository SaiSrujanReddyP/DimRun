'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface ConfigEditorProps {
  pipelineId: string
  template: any
  onConfigChange: (config: any, yamlStr: string) => void
  disabled?: boolean
}

export default function ConfigEditor({ pipelineId, template, onConfigChange, disabled = false }: ConfigEditorProps) {
  const [mode, setMode] = useState<'form' | 'yaml'>('form')
  const [config, setConfig] = useState<any>(template?.config || {})
  const [yamlStr, setYamlStr] = useState<string>(template?.yaml_str || '')
  const [validationErrors, setValidationErrors] = useState<string[]>([])
  const [validationWarnings, setValidationWarnings] = useState<string[]>([])

  // Update when template changes
  useEffect(() => {
    if (template) {
      setConfig(template.config)
      setYamlStr(template.yaml_str)
      validateConfig(template.config)
    }
  }, [template])

  // Notify parent of changes
  useEffect(() => {
    onConfigChange(config, yamlStr)
  }, [config, yamlStr])

  const validateConfig = async (configToValidate: any) => {
    try {
      const response = await axios.post(`${API_URL}/api/pipelines/validate`, configToValidate)
      setValidationErrors(response.data.errors || [])
      setValidationWarnings(response.data.warnings || [])
    } catch (err) {
      console.error('Validation failed:', err)
    }
  }

  const handleFormChange = async (section: string, field: string, value: any) => {
    const newConfig = {
      ...config,
      [section]: {
        ...config[section],
        [field]: value
      }
    }
    setConfig(newConfig)
    
    // Convert to YAML
    try {
      const response = await axios.post(`${API_URL}/api/pipelines/config-to-yaml`, newConfig)
      setYamlStr(response.data.yaml)
    } catch (err) {
      console.error('Failed to convert to YAML:', err)
    }
    
    // Validate
    await validateConfig(newConfig)
  }

  const handleYamlChange = async (newYaml: string) => {
    setYamlStr(newYaml)
    
    // Try to parse YAML to config
    try {
      const response = await axios.post(`${API_URL}/api/pipelines/yaml-to-config`, newYaml, {
        headers: { 'Content-Type': 'text/plain' }
      })
      setConfig(response.data.config)
      await validateConfig(response.data.config)
    } catch (err) {
      console.error('Failed to parse YAML:', err)
    }
  }

  const renderFormField = (section: string, field: string, value: any) => {
    const fieldId = `${section}-${field}`
    
    // Special handling for different field types
    if (field === 'geom_verification') {
      return (
        <div key={fieldId} className="mb-4">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            {field}
          </label>
          <select
            value={value}
            onChange={(e) => handleFormChange(section, field, e.target.value)}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
          >
            <option value="NONE">NONE</option>
            <option value="PYDEGENSAC">PYDEGENSAC</option>
            <option value="MAGSAC">MAGSAC</option>
            <option value="RANSAC">RANSAC</option>
            <option value="LMEDS">LMEDS</option>
            <option value="RHO">RHO</option>
            <option value="USAC_DEFAULT">USAC_DEFAULT</option>
            <option value="USAC_MAGSAC">USAC_MAGSAC</option>
          </select>
        </div>
      )
    }
    
    if (typeof value === 'boolean') {
      return (
        <div key={fieldId} className="mb-4 flex items-center">
          <input
            type="checkbox"
            id={fieldId}
            checked={value}
            onChange={(e) => handleFormChange(section, field, e.target.checked)}
            disabled={disabled}
            className="mr-2 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 dark:border-gray-600 rounded bg-white dark:bg-gray-800"
          />
          <label htmlFor={fieldId} className="text-sm font-medium text-gray-700 dark:text-gray-300">
            {field}
          </label>
        </div>
      )
    }
    
    if (typeof value === 'number') {
      return (
        <div key={fieldId} className="mb-4">
          <label htmlFor={fieldId} className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            {field}
          </label>
          <input
            type="number"
            id={fieldId}
            value={value}
            onChange={(e) => handleFormChange(section, field, parseFloat(e.target.value) || 0)}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
          />
        </div>
      )
    }
    
    // Default: text input
    return (
      <div key={fieldId} className="mb-4">
        <label htmlFor={fieldId} className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          {field}
        </label>
        <input
          type="text"
          id={fieldId}
          value={value}
          onChange={(e) => handleFormChange(section, field, e.target.value)}
          disabled={disabled}
          className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
        />
      </div>
    )
  }

  const renderFormSection = (sectionName: string, sectionData: any) => {
    if (!sectionData || typeof sectionData !== 'object') return null

    return (
        <div key={sectionName} className="mb-6">
        <h3 className="text-lg font-semibold text-gray-800 dark:text-white mb-3 capitalize">
          {sectionName} Settings
        </h3>
        <div className="space-y-2">
          {Object.entries(sectionData).map(([field, value]) =>
            renderFormField(sectionName, field, value)
          )}
        </div>
      </div>
    )
  }

  if (!template) {
    return (
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
        <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
          2. Configure Pipeline
        </h2>
        <p className="text-gray-600 dark:text-gray-400">Please select a pipeline first</p>
      </div>
    )
  }

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
      <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
        2. Configure Pipeline
      </h2>

      {/* Mode Toggle */}
      <div className="flex space-x-2 mb-6 border-b border-gray-200 dark:border-gray-700">
        <button
          onClick={() => setMode('form')}
          className={`px-4 py-2 font-medium transition-colors ${
            mode === 'form'
              ? 'text-blue-600 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
              : 'text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200'
          }`}
        >
          Form Editor
        </button>
        <button
          onClick={() => setMode('yaml')}
          className={`px-4 py-2 font-medium transition-colors ${
            mode === 'yaml'
              ? 'text-blue-600 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
              : 'text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200'
          }`}
        >
          Raw YAML
        </button>
      </div>

      {/* Validation Messages */}
      {validationErrors.length > 0 && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm font-semibold text-red-800 mb-1">Errors:</p>
          <ul className="list-disc list-inside text-sm text-red-700">
            {validationErrors.map((error, idx) => (
              <li key={idx}>{error}</li>
            ))}
          </ul>
        </div>
      )}

      {validationWarnings.length > 0 && (
        <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
          <p className="text-sm font-semibold text-yellow-800 mb-1">Warnings:</p>
          <ul className="list-disc list-inside text-sm text-yellow-700">
            {validationWarnings.map((warning, idx) => (
              <li key={idx}>{warning}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Form Mode */}
      {mode === 'form' && (
        <div className="space-y-6">
          {Object.entries(config).map(([section, data]) =>
            renderFormSection(section, data)
          )}
        </div>
      )}

      {/* YAML Mode */}
      {mode === 'yaml' && (
        <div>
          <textarea
            value={yamlStr}
            onChange={(e) => handleYamlChange(e.target.value)}
            disabled={disabled}
            rows={20}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 font-mono text-sm text-gray-900 dark:text-white bg-white dark:bg-gray-800"
            placeholder="# YAML configuration"
          />
          <p className="text-xs text-gray-500 mt-2">
            💡 Edit YAML directly. Changes will sync with form editor.
          </p>
        </div>
      )}
    </div>
  )
}
