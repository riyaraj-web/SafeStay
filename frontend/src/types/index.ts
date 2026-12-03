export interface User {
  id: number
  email: string
  full_name: string
  role: string
  is_active: boolean
}

export interface Listing {
  id: number
  title: string
  description: string
  sector: string
  area: string
  address: string
  price: number
  gender_preference: string
  room_type: string
  amenities: string[]
  has_cctv: boolean
  has_security_guard: boolean
  on_main_road: boolean
  near_police_station: boolean
  latitude: number
  longitude: number
  landlord_name?: string
  landlord_phone?: string
}

export interface AgentRun {
  id: number
  goal: string
  status: string
  total_tool_calls: number
  total_tokens: number
  estimated_cost: number
  duration_seconds?: number
  created_at: string
  completed_at?: string
}

export interface AgentEvent {
  type: 'step' | 'complete' | 'error'
  data: any
  timestamp: string
}

export interface ToolCall {
  tool_name: string
  input_params: any
  output_result?: any
  success: boolean
  error_message?: string
  duration_ms: number
  cache_hit: boolean
}

export interface SafetyScore {
  overall_score: number
  confidence: string
  breakdown: {
    area_safety?: any
    features?: any
    reviews?: any
  }
  explanation: string
}
