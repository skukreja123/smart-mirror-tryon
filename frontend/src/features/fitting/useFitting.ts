import { useEffect, useMemo, useReducer, useRef } from 'react'
import { ApiError, toMessage, tryOn } from '../../api/client'
import type { Garment } from '../../api/types'
import type { Customer } from '../../app/kioskMachine'
import { createFittingReducer, createInitialState } from './fittingState'

/** Connects the fitting state to the backend. */
export function useFitting(garments: Garment[], customer: Customer, onSessionLost: () => void) {
  const reducer = useMemo(() => createFittingReducer(garments), [garments])
  const [state, dispatch] = useReducer(reducer, garments, createInitialState)

  const onScreen = useRef(false)
  useEffect(() => {
    onScreen.current = true
    return () => void (onScreen.current = false)
  }, [])

  const wear = async (id: string) => {
    if (state.pendingId) return
    if (state.results[id]) return dispatch({ type: 'wear', id })

    dispatch({ type: 'requested', id })
    try {
      const picture = await tryOn(customer.sessionId, id)
      if (onScreen.current) dispatch({ type: 'finished', id, picture })
    } catch (error) {
      if (!onScreen.current) return
      if (error instanceof ApiError && error.code === 'session_not_found') return onSessionLost()
      dispatch({ type: 'failed', message: toMessage(error) })
    }
  }

  return { state, dispatch, wear }
}
