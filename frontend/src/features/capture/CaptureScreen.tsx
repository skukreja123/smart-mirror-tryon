import { useEffect, useRef, useState } from 'react'
import { endSession, loadSamplePerson, startSession, toMessage } from '../../api/client'
import type { Customer } from '../../app/kioskMachine'
import { ActionButton } from '../../components/ActionButton'
import { useIdleTimeout } from '../../hooks/useIdleTimeout'
import { useObjectUrl } from '../../hooks/useObjectUrl'
import { useRemoteControl } from '../../hooks/useRemoteControl'
import { BodyOutline } from './BodyOutline'
import { useCamera } from './useCamera'

const COUNTDOWN_FROM = 3

interface Props {
  hasSamplePerson: boolean
  onAccepted: (customer: Customer) => void
  onExit: () => void
}

/** Pose, count down, then keep the photo or take another. */
export function CaptureScreen({ hasSamplePerson, onAccepted, onExit }: Props) {
  const { videoRef, status, takePhoto } = useCamera()
  const [countdown, setCountdown] = useState<number | null>(null)
  const [photo, setPhoto] = useState<Blob | null>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const photoUrl = useObjectUrl(photo)

  const onScreen = useRef(false)
  useEffect(() => {
    onScreen.current = true
    return () => void (onScreen.current = false)
  }, [])

  useEffect(() => {
    if (countdown === null) return
    const timer = window.setTimeout(() => {
      if (countdown > 1) return setCountdown(countdown - 1)
      setCountdown(null)
      takePhoto().then(setPhoto, (reason) => setError(toMessage(reason)))
    }, 1000)
    return () => window.clearTimeout(timer)
  }, [countdown, takePhoto])

  const beginCountdown = () => {
    setError(null)
    setCountdown(COUNTDOWN_FROM)
  }

  const pickSamplePerson = () => {
    setError(null)
    loadSamplePerson().then(setPhoto, (reason) => setError(toMessage(reason)))
  }

  const retake = () => {
    setPhoto(null)
    setError(null)
  }

  const acceptPhoto = async () => {
    if (!photo) return
    setUploading(true)
    setError(null)
    try {
      const sessionId = await startSession(photo)
      if (onScreen.current) onAccepted({ sessionId, photo })
      else endSession(sessionId) // The customer left while it was uploading.
    } catch (reason) {
      setError(toMessage(reason))
      setUploading(false)
    }
  }

  const busy = countdown !== null || uploading
  const canPose = status === 'ready' && !photo && !busy
  // Works without a camera too, so it does not wait for one.
  const canPickSample = hasSamplePerson && !photo && !busy
  const ok = photo ? acceptPhoto : beginCountdown
  const okEnabled = photo ? !busy : canPose
  const back = photo ? retake : onExit

  useRemoteControl({
    ok: () => okEnabled && void ok(),
    back: () => !uploading && back(),
    down: () => canPickSample && pickSamplePerson(),
  })
  useIdleTimeout(onExit, busy)

  const { title, help } = photo
    ? { title: 'Is this photo good?', help: 'Your whole body should be clear and in the light.' }
    : status === 'unavailable'
      ? { title: 'The camera is not working', help: 'Check that it is plugged in and allowed in the browser.' }
      : { title: 'Stand inside the outline', help: 'Face the camera, with your arms a little away from your body.' }

  return (
    <main className="split">
      <div className="stage">
        <div className="frame">
          <video ref={videoRef} className="mirrored" muted playsInline />
          {!photo && <BodyOutline />}
          {photoUrl && <img src={photoUrl} alt="The photo just taken" />}
          {countdown !== null && (
            <div className="countdown" key={countdown} aria-live="assertive">
              {countdown}
            </div>
          )}
        </div>
      </div>
      <section className="panel panel-centred">
        <h1>{title}</h1>
        <p>{help}</p>
        {error && <p className="error" role="alert">{error}</p>}
        <div className="actions">
          <ActionButton
            remoteKey="OK"
            label={uploading ? 'Getting the clothes ready' : photo ? 'Use this photo' : 'Take photo'}
            onPress={() => void ok()}
            disabled={!okEnabled}
          />
          <ActionButton
            remoteKey="Back"
            label={photo ? 'Take another' : 'Leave'}
            onPress={back}
            disabled={uploading}
          />
          {canPickSample && (
            <ActionButton remoteKey="Down" label="Use sample person" onPress={pickSamplePerson} />
          )}
        </div>
      </section>
    </main>
  )
}
