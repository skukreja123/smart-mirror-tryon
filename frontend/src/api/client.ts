/** Every call to the backend. No other file uses fetch. */
import type { Garment, Shop } from './types'

export class ApiError extends Error {
  constructor(
    readonly code: string,
    message: string,
  ) {
    super(message)
  }
}

async function request(path: string, init?: RequestInit): Promise<Response> {
  let response: Response
  try {
    response = await fetch(`/api${path}`, init)
  } catch {
    throw new ApiError('offline', 'The mirror cannot reach its server. Please ask a member of staff.')
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new ApiError(
      body.code ?? 'unexpected',
      body.message ?? 'The server is not answering properly. Please ask a member of staff.',
    )
  }
  return response
}

export async function loadShop(): Promise<Shop> {
  const [garments, health] = await Promise.all([request('/garments'), request('/health')])
  const { provider, sample_person } = (await health.json()) as {
    provider: string
    sample_person: boolean
  }
  return {
    garments: (await garments.json()) as Garment[],
    provider,
    hasSamplePerson: sample_person,
  }
}

export async function loadSamplePerson(): Promise<Blob> {
  return (await request('/sample-person')).blob()
}

/** Uploads the photo and returns the new session's id. */
export async function startSession(photo: Blob): Promise<string> {
  const form = new FormData()
  form.append('photo', photo, 'photo.jpg')
  const response = await request('/sessions', { method: 'POST', body: form })
  return ((await response.json()) as { id: string }).id
}

export async function tryOn(sessionId: string, garmentId: string): Promise<Blob> {
  const response = await request(`/sessions/${sessionId}/try-ons`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ garment_id: garmentId }),
  })
  return response.blob()
}

/** Deletes the customer's photo. If this fails, the server's idle timer does it. */
export function endSession(sessionId: string): void {
  // keepalive lets the request finish even if the page is closing.
  void request(`/sessions/${sessionId}`, { method: 'DELETE', keepalive: true }).catch(() => {})
}

export function toMessage(error: unknown): string {
  return error instanceof ApiError ? error.message : 'Something went wrong. Please try again.'
}
