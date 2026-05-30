'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Strategy {
  id: string
  name: string
  description: string
}

interface Quality {
  id: string
  name: string
  description: string
}

interface AdvancedOptionsProps {
  onOptionsChange: (options: {
    strategy: string
    quality: string
    tiling: boolean
    overlap: number | null
  }) => void
  disabled?: boolean
}

export default function AdvancedOptions({ onOptionsChange, disabled = false }: AdvancedOptionsProps) {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [qualityOptions, setQualityOptions] = useState<Quality[]>([])
  
  const [strategy, setStrategy] = useState<string>('matching_lowres')
  const [quality, setQuality] = useState<string>('medium')
  const [tiling, setTiling] = useState<boolean>(false)
  const [overlap, setOverlap] = useState<number>(5)

  useEffect(() => {
    loadOptions()
  }, [])

  useEffect(() => {
    onOptionsChange({
      strategy,
      quality,
      tiling,
      overlap: strategy === 'sequential' ? overlap : null
    })
  }, [strategy, quality, tiling, overlap])

  const loadOptions = async () => {
    try {
      const [strategiesRes, qualityRes] = await Promise.all([
        axios.get(`${API_URL}/api/pipelines/strategies`),
        axios.get(`${API_URL}/api/pipelines/quality-options`)
      ])
      
      setStrategies(strategiesRes.data)
      setQualityOptions(qualityRes.data)
    } catch (err) {
      console.error('Failed to load options:', err)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow mb-6">
      <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
        3. Advanced Options
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Strategy */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Matching Strategy
            <span className="ml-1 text-gray-400 dark:text-gray-500 cursor-help" title="How image pairs are selected for matching">
              ℹ️
            </span>
          </label>
          <select
            value={strategy}
            onChange={(e) => setStrategy(e.target.value)}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
          >
            {strategies.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
          {strategies.find((s) => s.id === strategy) && (
            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
              {strategies.find((s) => s.id === strategy)?.description}
            </p>
          )}
        </div>

        {/* Quality */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Image Quality
            <span className="ml-1 text-gray-400 dark:text-gray-500 cursor-help" title="Controls image resolution during matching">
              ℹ️
            </span>
          </label>
          <select
            value={quality}
            onChange={(e) => setQuality(e.target.value)}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
          >
            {qualityOptions.map((q) => (
              <option key={q.id} value={q.id}>
                {q.name}
              </option>
            ))}
          </select>
          {qualityOptions.find((q) => q.id === quality) && (
            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
              {qualityOptions.find((q) => q.id === quality)?.description}
            </p>
          )}
        </div>

        {/* Tiling */}
        <div>
          <div className="flex items-center mb-1">
            <input
              type="checkbox"
              id="tiling"
              checked={tiling}
              onChange={(e) => setTiling(e.target.checked)}
              disabled={disabled}
              className="mr-2 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 dark:border-gray-600 rounded bg-white dark:bg-gray-800"
            />
            <label htmlFor="tiling" className="text-sm font-medium text-gray-700 dark:text-gray-300">
              Enable Tiling
              <span className="ml-1 text-gray-400 dark:text-gray-500 cursor-help" title="Split images into tiles for large resolution processing">
                ℹ️
              </span>
            </label>
          </div>
          <p className="text-xs text-gray-600 dark:text-gray-400 ml-6">
            Process large images in tiles to reduce memory usage
          </p>
        </div>

        {/* Overlap (only for sequential) */}
        {strategy === 'sequential' && (
          <div>
            <label htmlFor="overlap" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Overlap
              <span className="ml-1 text-gray-400 dark:text-gray-500 cursor-help" title="Number of overlapping images in sequential matching">
                ℹ️
              </span>
            </label>
            <input
              type="number"
              id="overlap"
              value={overlap}
              onChange={(e) => setOverlap(parseInt(e.target.value) || 5)}
              min={1}
              max={20}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 text-gray-900 dark:text-white bg-white dark:bg-gray-800"
            />
            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
              Number of overlapping images (1-20)
            </p>
          </div>
        )}
      </div>

      {/* Info Box */}
      <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
        <p className="text-sm text-blue-800">
          💡 <strong>Tip:</strong> Start with "Matching Lowres" strategy and "Medium" quality for best balance of speed and accuracy.
        </p>
      </div>
    </div>
  )
}
