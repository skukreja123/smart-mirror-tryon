import { ActionButton } from '../../components/ActionButton'
import { Curtain } from '../../components/Curtain'
import { useRemoteControl } from '../../hooks/useRemoteControl'

interface Props {
  ready: boolean
  error: string | null
  onStart: () => void
  onRetry: () => void
}

export function WelcomeScreen({ ready, error, onStart, onRetry }: Props) {
  const press = error ? onRetry : ready ? onStart : undefined
  useRemoteControl({ ok: press })

  return (
    <main className="welcome">
      <Curtain closed>
        <h1>Try it on without changing</h1>
        <p>{error ?? 'Take one photo, then see our clothes on you.'}</p>
        <ActionButton
          remoteKey="OK"
          label={error ? 'Try again' : 'Start'}
          onPress={() => press?.()}
          disabled={!press}
        />
      </Curtain>
    </main>
  )
}
