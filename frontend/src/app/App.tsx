/** Shows the screen the kiosk is on, and cleans up when a customer leaves. */
import { useCallback, useEffect, useReducer } from 'react'
import { endSession } from '../api/client'
import { CaptureScreen } from '../features/capture/CaptureScreen'
import { ConsentScreen } from '../features/consent/ConsentScreen'
import { FittingScreen } from '../features/fitting/FittingScreen'
import { WelcomeScreen } from '../features/welcome/WelcomeScreen'
import { useShop } from '../hooks/useShop'
import { initialKioskState, kioskReducer } from './kioskMachine'

export function App() {
  const [state, dispatch] = useReducer(kioskReducer, initialKioskState)
  const { shop, error, retry } = useShop()
  const exit = useCallback(() => dispatch({ type: 'exit' }), [])

  const sessionId = state.screen === 'fitting' ? state.customer.sessionId : null
  useEffect(() => {
    if (!sessionId) return
    const end = () => endSession(sessionId)
    window.addEventListener('pagehide', end)
    return () => window.removeEventListener('pagehide', end)
  }, [sessionId])

  const finish = useCallback(() => {
    if (sessionId) endSession(sessionId)
    exit()
  }, [sessionId, exit])

  if (!shop || state.screen === 'welcome') {
    return (
      <WelcomeScreen
        ready={shop !== null}
        error={error}
        onStart={() => dispatch({ type: 'start' })}
        onRetry={retry}
      />
    )
  }

  switch (state.screen) {
    case 'consent':
      return (
        <ConsentScreen
          provider={shop.provider}
          onAgree={() => dispatch({ type: 'agree' })}
          onExit={exit}
        />
      )
    case 'capture':
      return (
        <CaptureScreen
          hasSamplePerson={shop.hasSamplePerson}
          onAccepted={(customer) => dispatch({ type: 'photoAccepted', customer })}
          onExit={exit}
        />
      )
    case 'fitting':
      return <FittingScreen garments={shop.garments} customer={state.customer} onFinish={finish} />
  }
}
