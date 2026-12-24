import { useCallback, useEffect, useState } from 'react'
import { loadShop, toMessage } from '../api/client'
import type { Shop } from '../api/types'

/** Loads the catalogue once, when the kiosk is switched on. */
export function useShop() {
  const [shop, setShop] = useState<Shop | null>(null)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(() => {
    setError(null)
    loadShop().then(setShop, (reason) => setError(toMessage(reason)))
  }, [])

  useEffect(load, [load])
  return { shop, error, retry: load }
}
