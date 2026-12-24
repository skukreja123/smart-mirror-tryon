/** What the customer is browsing and wearing. Pure logic, no network calls. */
import type { Category, Garment } from '../../api/types'

export type Filter = 'all' | Category

export interface FittingState {
  filter: Filter
  /** The garment the remote is pointing at. */
  focusedId: string | null
  /** The garment in the picture. Null means the customer's own photo. */
  wornId: string | null
  /** The garment the AI is drawing now. */
  pendingId: string | null
  /** Finished pictures, by garment id. */
  results: Record<string, Blob>
  error: string | null
}

export type FittingEvent =
  | { type: 'move'; step: 1 | -1 }
  | { type: 'changeFilter'; step: 1 | -1 }
  | { type: 'selectFilter'; filter: Filter }
  | { type: 'focus'; id: string }
  | { type: 'requested'; id: string }
  | { type: 'finished'; id: string; picture: Blob }
  | { type: 'failed'; message: string }
  | { type: 'wear'; id: string | null }

export function createInitialState(garments: Garment[]): FittingState {
  return {
    filter: 'all',
    focusedId: garments[0]?.id ?? null,
    wornId: null,
    pendingId: null,
    results: {},
    error: null,
  }
}

/** Only the categories this shop sells. */
export function availableFilters(garments: Garment[]): Filter[] {
  const order: Category[] = ['top', 'bottom', 'one_piece']
  return ['all', ...order.filter((category) => garments.some((g) => g.category === category))]
}

export function visibleGarments(garments: Garment[], filter: Filter): Garment[] {
  return filter === 'all' ? garments : garments.filter((g) => g.category === filter)
}

/** The reducer needs the catalogue to know what is next to what. */
export function createFittingReducer(garments: Garment[]) {
  const showFilter = (state: FittingState, filter: Filter): FittingState => {
    const visible = visibleGarments(garments, filter)
    const stillVisible = visible.some((g) => g.id === state.focusedId)
    return { ...state, filter, focusedId: stillVisible ? state.focusedId : (visible[0]?.id ?? null) }
  }

  return function fittingReducer(state: FittingState, event: FittingEvent): FittingState {
    switch (event.type) {
      case 'move': {
        const visible = visibleGarments(garments, state.filter)
        const next = visible[visible.findIndex((g) => g.id === state.focusedId) + event.step]
        return next ? { ...state, focusedId: next.id, error: null } : state
      }
      case 'changeFilter': {
        const filters = availableFilters(garments)
        const next = filters[filters.indexOf(state.filter) + event.step]
        return next ? showFilter(state, next) : state
      }
      case 'selectFilter':
        return showFilter(state, event.filter)
      case 'focus':
        return { ...state, focusedId: event.id, error: null }
      case 'requested':
        return { ...state, pendingId: event.id, error: null }
      case 'finished':
        return {
          ...state,
          pendingId: null,
          wornId: event.id,
          results: { ...state.results, [event.id]: event.picture },
        }
      case 'failed':
        return { ...state, pendingId: null, error: event.message }
      case 'wear':
        return { ...state, wornId: event.id, error: null }
    }
  }
}
