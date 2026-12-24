import type { Garment } from '../../api/types'
import type { Customer } from '../../app/kioskMachine'
import { ActionButton } from '../../components/ActionButton'
import { Curtain } from '../../components/Curtain'
import { useIdleTimeout } from '../../hooks/useIdleTimeout'
import { useObjectUrl } from '../../hooks/useObjectUrl'
import { useRemoteControl } from '../../hooks/useRemoteControl'
import { ClothesRail } from './ClothesRail'
import { FilterTabs } from './FilterTabs'
import { availableFilters, visibleGarments } from './fittingState'
import { useFitting } from './useFitting'

const price = new Intl.NumberFormat('en-PK', {
  style: 'currency',
  currency: 'PKR',
  maximumFractionDigits: 0,
})

interface Props {
  garments: Garment[]
  customer: Customer
  onFinish: () => void
}

/** The customer's picture on one side, the clothes rail on the other. */
export function FittingScreen({ garments, customer, onFinish }: Props) {
  const { state, dispatch, wear } = useFitting(garments, customer, onFinish)
  const { focusedId, wornId, pendingId, results } = state

  const find = (id: string | null) => garments.find((garment) => garment.id === id)
  const focused = find(focusedId)
  const pending = find(pendingId)
  const worn = find(wornId)
  const pictureUrl = useObjectUrl((wornId && results[wornId]) || customer.photo)

  const wearFocused = () => {
    if (focusedId) void wear(focusedId)
  }
  const goBack = () => {
    if (pendingId) return
    if (wornId) dispatch({ type: 'wear', id: null })
    else onFinish()
  }

  useRemoteControl({
    left: () => dispatch({ type: 'move', step: -1 }),
    right: () => dispatch({ type: 'move', step: 1 }),
    up: () => dispatch({ type: 'changeFilter', step: -1 }),
    down: () => dispatch({ type: 'changeFilter', step: 1 }),
    ok: wearFocused,
    back: goBack,
  })
  useIdleTimeout(onFinish, pendingId !== null)

  return (
    <main className="split">
      <div className="stage">
        <div className="frame">
          {pictureUrl && (
            <img src={pictureUrl} alt={worn ? `You in the ${worn.name}` : 'Your own photo'} />
          )}
          <Curtain closed={pending !== undefined}>
            <p role="status">Changing you into the {pending?.name.toLowerCase()}</p>
          </Curtain>
        </div>
      </div>

      <section className="panel">
        <FilterTabs
          filters={availableFilters(garments)}
          current={state.filter}
          onSelect={(filter) => dispatch({ type: 'selectFilter', filter })}
        />
        <ClothesRail
          garments={visibleGarments(garments, state.filter)}
          focusedId={focusedId}
          wornId={wornId}
          onFocus={(id) => dispatch({ type: 'focus', id })}
        />
        {focused && (
          <div className="details">
            <h1>{focused.name}</h1>
            <p>{focused.colour}</p>
            <p className="price">{price.format(focused.price_pkr)}</p>
          </div>
        )}
        {state.error && <p className="error" role="alert">{state.error}</p>}
        <div className="actions">
          <ActionButton
            remoteKey="OK"
            label={focusedId && focusedId === wornId ? 'You are wearing this' : 'Try it on'}
            onPress={wearFocused}
            disabled={pending !== undefined || !focusedId || focusedId === wornId}
          />
          <ActionButton
            remoteKey="Back"
            label={worn ? 'See my own photo' : 'Finish and delete my photo'}
            onPress={goBack}
            disabled={pending !== undefined}
          />
        </div>
        <p className="note">This shows style and colour. Please check your size before you buy.</p>
      </section>
    </main>
  )
}
