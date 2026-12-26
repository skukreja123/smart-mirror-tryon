import { ActionButton } from '../../components/ActionButton'
import { useIdleTimeout } from '../../hooks/useIdleTimeout'
import { useRemoteControl } from '../../hooks/useRemoteControl'

/** Tell the customer truthfully where their photo goes. */
const PHOTO_NOTICE: Record<string, string> = {
  demo: 'It stays on this machine. This is a demo, so no AI service sees it.',
  local: 'It stays on this machine, where our AI draws the clothes on you.',
  huggingface: 'We send it to Hugging Face, an online AI service, which draws the clothes on you.',
  fashn: 'We send it to FASHN, an online AI service, which draws the clothes on you.',
}
const UNKNOWN_PROVIDER_NOTICE = 'We send it to an online AI service, which draws the clothes on you.'

interface Props {
  provider: string
  onAgree: () => void
  onExit: () => void
}

/** The camera stays off until the customer agrees here. */
export function ConsentScreen({ provider, onAgree, onExit }: Props) {
  useRemoteControl({ ok: onAgree, back: onExit })
  useIdleTimeout(onExit)

  return (
    <main className="consent">
      <h1>Can we take your photo?</h1>
      <ul>
        <li>We take one photo of you, standing.</li>
        <li>{PHOTO_NOTICE[provider] ?? UNKNOWN_PROVIDER_NOTICE}</li>
        <li>The shop's copy is deleted when you finish, or if you walk away.</li>
        <li>If you are under 18, ask a parent first.</li>
      </ul>
      <div className="actions">
        <ActionButton remoteKey="OK" label="I agree" onPress={onAgree} />
        <ActionButton remoteKey="Back" label="No, thanks" onPress={onExit} />
      </div>
    </main>
  )
}
