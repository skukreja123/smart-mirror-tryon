import { useEffect, useRef } from 'react'

const IDLE_SECONDS = 60

/** Calls onIdle when nobody has touched the kiosk for a minute. */
export function useIdleTimeout(onIdle: () => void, paused = false) {
  const latest = useRef(onIdle)
  useEffect(() => {
    latest.current = onIdle
  })

  useEffect(() => {
    if (paused) return
    let timer = 0
    const restart = () => {
      window.clearTimeout(timer)
      timer = window.setTimeout(() => latest.current(), IDLE_SECONDS * 1000)
    }
    restart()
    window.addEventListener('keydown', restart)
    window.addEventListener('pointerdown', restart)
    return () => {
      window.clearTimeout(timer)
      window.removeEventListener('keydown', restart)
      window.removeEventListener('pointerdown', restart)
    }
  }, [paused])
}
