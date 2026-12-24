import { useEffect, useRef } from 'react'

export type RemoteButton = 'left' | 'right' | 'up' | 'down' | 'ok' | 'back'
export type RemoteActions = Partial<Record<RemoteButton, () => void>>

/** Many USB and Bluetooth remotes send ordinary keyboard keys. Add yours here. */
const KEYS: Record<string, RemoteButton> = {
  ArrowLeft: 'left',
  ArrowRight: 'right',
  ArrowUp: 'up',
  ArrowDown: 'down',
  Enter: 'ok',
  ' ': 'ok',
  Escape: 'back',
  Backspace: 'back',
  BrowserBack: 'back',
  GoBack: 'back',
}

/** Connects the remote's buttons to the screen that is showing. */
export function useRemoteControl(actions: RemoteActions) {
  const latest = useRef(actions)
  useEffect(() => {
    latest.current = actions
  })

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const button = KEYS[event.key]
      if (!button || event.ctrlKey || event.altKey || event.metaKey) return
      event.preventDefault() // Also stops Enter from clicking a focused button twice.

      const isArrow = button !== 'ok' && button !== 'back'
      if (event.repeat && !isArrow) return // A held OK button counts once.
      latest.current[button]?.()
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])
}
