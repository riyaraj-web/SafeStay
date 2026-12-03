'use client'

import { Clock, CheckCircle2, AlertCircle } from 'lucide-react'
import { AgentEvent } from '@/lib/api'

interface Props {
  events: AgentEvent[]
  isRunning: boolean
}

export default function AgentTrace({ events, isRunning }: Props) {
  const getStepIcon = (type: string) => {
    switch (type) {
      case 'complete':
        return <CheckCircle2 className="w-5 h-5 text-green-500" />
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return <Clock className="w-5 h-5 text-blue-500" />
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 sticky top-8">
      <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
        <Clock className="w-5 h-5" />
        Agent Reasoning Trace
      </h2>

      {isRunning && events.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
          <p>Starting agent...</p>
        </div>
      )}

      <div className="space-y-4 max-h-[600px] overflow-y-auto">
        {events.map((event, idx) => (
          <div key={idx} className="border-l-4 border-indigo-200 pl-4 py-2">
            <div className="flex items-start gap-2">
              {getStepIcon(event.type)}
              <div className="flex-1">
                <div className="font-medium text-sm text-gray-900 capitalize">
                  {event.type === 'step' ? event.data.node : event.type}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {new Date(event.timestamp).toLocaleTimeString()}
                </div>
                {event.data.data && (
                  <div className="mt-2 text-sm text-gray-700">
                    {event.type === 'step' && event.data.node === 'tool_executor' && (
                      <div className="bg-gray-50 p-2 rounded text-xs">
                        Tools: {event.data.data.tool_calls?.length || 0} calls
                      </div>
                    )}
                    {event.type === 'step' && event.data.node === 'planner' && event.data.data.plan && (
                      <div className="bg-blue-50 p-2 rounded text-xs">
                        Plan: {event.data.data.plan.length} tools
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {!isRunning && events.length > 0 && (
        <div className="mt-4 pt-4 border-t">
          <div className="text-sm text-gray-600">
            <strong>Total Steps:</strong> {events.length}
          </div>
        </div>
      )}
    </div>
  )
}
