import { useEffect, useRef } from 'react'
import type { Garment } from '../../api/types'

interface Props {
  garments: Garment[]
  focusedId: string | null
  wornId: string | null
  onFocus: (id: string) => void
}

/** The catalogue, hanging on a rail. The focused garment is pulled forward. */
export function ClothesRail({ garments, focusedId, wornId, onFocus }: Props) {
  const focusedRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    focusedRef.current?.scrollIntoView({ inline: 'center', block: 'nearest' })
  }, [focusedId, garments.length])

  return (
    <div className="rail">
      <div className="rail-items">
        {garments.map((garment) => {
          const focused = garment.id === focusedId
          return (
            <button
              key={garment.id}
              ref={focused ? focusedRef : null}
              type="button"
              className="hanging"
              aria-pressed={focused}
              aria-label={`${garment.name}, ${garment.colour}`}
              onClick={() => onFocus(garment.id)}
            >
              <Hanger />
              <img src={garment.image_url} alt="" />
              {garment.id === wornId && <span className="tag">On you</span>}
            </button>
          )
        })}
      </div>
    </div>
  )
}

function Hanger() {
  return (
    <svg className="hanger" viewBox="0 0 100 44" aria-hidden="true">
      <path d="M50 20v-6c7-1 8-11 0-11-5 0-7 3-7 6M50 20 14 40h72Z" />
    </svg>
  )
}
