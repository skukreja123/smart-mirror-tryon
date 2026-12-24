import { useCallback, useEffect, useRef, useState } from 'react'

/** Width divided by height of the photo. Must match .frame in styles.css. */
const PHOTO_RATIO = 2 / 3

export type CameraStatus = 'starting' | 'ready' | 'unavailable'

/** Turns the camera on while the screen is showing, and off when it leaves. */
export function useCamera() {
  const videoRef = useRef<HTMLVideoElement>(null)
  const [status, setStatus] = useState<CameraStatus>('starting')

  useEffect(() => {
    let stream: MediaStream | undefined
    let left = false
    const stop = () => stream?.getTracks().forEach((track) => track.stop())

    async function start() {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 1920 }, height: { ideal: 1080 } },
        })
        if (left) return stop()
        videoRef.current!.srcObject = stream
        await videoRef.current!.play()
        setStatus('ready')
      } catch {
        if (!left) setStatus('unavailable')
      }
    }

    void start()
    return () => {
      left = true
      stop()
    }
  }, [])

  /** Takes the same centred part of the picture that the preview shows. */
  const takePhoto = useCallback(async (): Promise<Blob> => {
    const video = videoRef.current!
    const height = Math.min(video.videoHeight, video.videoWidth / PHOTO_RATIO)
    const width = height * PHOTO_RATIO

    const canvas = document.createElement('canvas')
    canvas.width = Math.round(width)
    canvas.height = Math.round(height)
    canvas
      .getContext('2d')!
      .drawImage(
        video,
        (video.videoWidth - width) / 2,
        (video.videoHeight - height) / 2,
        width,
        height,
        0,
        0,
        canvas.width,
        canvas.height,
      )

    return new Promise((resolve, reject) =>
      canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('No photo'))), 'image/jpeg', 0.92),
    )
  }, [])

  return { videoRef, status, takePhoto }
}
