'use client'

import { PipelineConfig, PipelineType, StrategyType, QualityType } from '@/types'

interface ConfigPanelProps {
  config: PipelineConfig
  onChange: (config: PipelineConfig) => void
  disabled?: boolean
}

export default function ConfigPanel({ config, onChange, disabled }: ConfigPanelProps) {
  const updateConfig = (updates: Partial<PipelineConfig>) => {
    onChange({ ...config, ...updates })
  }

  return (
    <div className="space-y-6 bg-white p-6 rounded-lg shadow">
      <h2 className="text-xl font-semibold text-gray-800">Pipeline Configuration</h2>
      
      <div className="space-y-4">
        {/* Pipeline Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Pipeline
          </label>
          <select
            value={config.pipeline}
            onChange={(e) => updateConfig({ pipeline: e.target.value as PipelineType })}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 text-gray-900 bg-white"
          >
            <option value={PipelineType.SUPERPOINT_LIGHTGLUE}>SuperPoint + LightGlue</option>
            <option value={PipelineType.KEYNETAFFNETHARDNET_KORNIA}>KeyNetAffNetHardNet + Kornia</option>
            <option value={PipelineType.ROMA}>RoMa</option>
            <option value={PipelineType.LOFTR}>LoFTR</option>
            <option value={PipelineType.DISK_LIGHTGLUE}>DISK + LightGlue</option>
          </select>
        </div>

        {/* Strategy Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Strategy
          </label>
          <select
            value={config.strategy}
            onChange={(e) => updateConfig({ strategy: e.target.value as StrategyType })}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 text-gray-900 bg-white"
          >
            <option value={StrategyType.MATCHING_LOWRES}>Matching Low-Res</option>
            <option value={StrategyType.BRUTEFORCE}>Brute Force</option>
            <option value={StrategyType.SEQUENTIAL}>Sequential</option>
            <option value={StrategyType.RETRIEVAL}>Retrieval</option>
          </select>
        </div>

        {/* Quality Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Quality
          </label>
          <select
            value={config.quality}
            onChange={(e) => updateConfig({ quality: e.target.value as QualityType })}
            disabled={disabled}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 text-gray-900 bg-white"
          >
            <option value={QualityType.LOW}>Low</option>
            <option value={QualityType.MEDIUM}>Medium</option>
            <option value={QualityType.HIGH}>High</option>
            <option value={QualityType.HIGHEST}>Highest</option>
          </select>
        </div>

        {/* Overlap (for sequential) */}
        {config.strategy === StrategyType.SEQUENTIAL && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Overlap (1-20)
            </label>
            <input
              type="number"
              min="1"
              max="20"
              value={config.overlap || 5}
              onChange={(e) => updateConfig({ overlap: parseInt(e.target.value) })}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 text-gray-900 placeholder-gray-400"
            />
          </div>
        )}

        {/* Tiling */}
        <div className="flex items-center">
          <input
            type="checkbox"
            id="tiling"
            checked={config.tiling}
            onChange={(e) => updateConfig({ tiling: e.target.checked })}
            disabled={disabled}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
          />
          <label htmlFor="tiling" className="ml-2 block text-sm text-gray-700">
            Enable tiling for large images
          </label>
        </div>
      </div>
    </div>
  )
}
