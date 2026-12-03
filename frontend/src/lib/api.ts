const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export interface AgentEvent {
  type: string
  data: any
  timestamp: string
}

export async function startAgentRun(
  query: string,
  onEvent: (event: AgentEvent) => void,
  onComplete: () => void,
  onError: (error: string) => void
): Promise<void> {
  try {
    let token = localStorage.getItem('safestay-access-token')
    if (!token) {
      token = await createDemoSession()
    }
    let response = await fetch(`${API_URL}/api/agent/run`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ goal: query }),
    })

    if (response.status === 401) {
      localStorage.removeItem('safestay-access-token')
      token = await createDemoSession()
      response = await fetch(`${API_URL}/api/agent/run`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ goal: query }),
      })
    }

    if (!response.ok) {
      throw new Error(await readApiError(response))
    }

    // Read SSE stream
    const reader = response.body?.getReader()
    const decoder = new TextDecoder()

    if (!reader) {
      throw new Error('No response body')
    }

    while (true) {
      const { done, value } = await reader.read()
      
      if (done) {
        onComplete()
        break
      }

      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          try {
            const event: AgentEvent = JSON.parse(data)
            onEvent(event)
            
            if (event.type === 'complete' || event.type === 'error') {
              onComplete()
              return
            }
          } catch (e) {
            console.error('Failed to parse event:', e)
          }
        }
      }
    }
  } catch (error) {
    console.error('Agent run error:', error)
    onError(error instanceof Error ? error.message : 'Unknown error')
  }
}

async function createDemoSession(): Promise<string> {
  const response = await fetch(`${API_URL}/api/auth/demo`, { method: 'POST' })
  if (!response.ok) {
    throw new Error(await readApiError(response))
  }
  const data = await response.json()
  localStorage.setItem('safestay-access-token', data.access_token)
  return data.access_token
}

async function readApiError(response: Response): Promise<string> {
  try {
    const body = await response.json()
    const detail = body.detail
    return typeof detail === 'string' ? detail : JSON.stringify(detail ?? body)
  } catch {
    return `Request failed (${response.status})`
  }
}

export async function login(email: string, password: string) {
  const response = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams({
      username: email,
      password,
    }),
  })

  if (!response.ok) {
    throw new Error('Login failed')
  }

  return response.json()
}

export async function register(email: string, password: string, fullName: string) {
  const response = await fetch(`${API_URL}/api/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email,
      password,
      full_name: fullName,
    }),
  })

  if (!response.ok) {
    throw new Error('Registration failed')
  }

  return response.json()
}

export async function getListings(params?: {
  sector?: string
  min_price?: number
  max_price?: number
  gender_preference?: string
  page?: number
  page_size?: number
}) {
  const queryParams = new URLSearchParams()
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) {
        queryParams.append(key, value.toString())
      }
    })
  }

  const response = await fetch(
    `${API_URL}/api/listings?${queryParams.toString()}`
  )

  if (!response.ok) {
    throw new Error('Failed to fetch listings')
  }

  return response.json()
}

export async function getRuns(token: string) {
  const response = await fetch(`${API_URL}/api/runs/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })

  if (!response.ok) {
    throw new Error('Failed to fetch runs')
  }

  return response.json()
}
