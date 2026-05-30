'use client'

import { useEffect, useRef } from 'react'

interface LogViewerProps {
  logs: string[]
  isRunning: boolean
}

export default function LogViewer({ logs, isRunning }: LogViewerProps) {
  const logEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  return (
    <div className="bg-gray-900 dark:bg-gray-900 rounded-lg p-4 h-96 overflow-y-auto font-mono text-sm">
      {logs.length === 0 ? (
        <div className="text-gray-500 dark:text-gray-400 text-center py-8">
          {isRunning ? 'Waiting for logs...' : 'No logs yet. Start a pipeline to see output.'}
        </div>
      ) : (
        <div className="space-y-1">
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
                  : 'text-gray-300'
              }`}
            >
              {log}
            </div>
          ))}
          <div ref={logEndRef} />
        </div>
      )}
      {isRunning && (
        <div className="mt-4 flex items-center text-blue-400">
          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-400 mr-2"></div>
          Processing...
        </div>
      )}
    </div>
  )
}
