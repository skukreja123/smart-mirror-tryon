interface Props {
  /** The button to press on the remote. */
  remoteKey: 'OK' | 'Back' | 'Down'
  label: string
  onPress: () => void
  disabled?: boolean
}

/** Shows which remote button does what. It can also be clicked or tapped. */
export function ActionButton({ remoteKey, label, onPress, disabled }: Props) {
  return (
    <button
      type="button"
      className={`action ${remoteKey === 'OK' ? 'action-main' : ''}`}
      onClick={onPress}
      disabled={disabled}
    >
      <kbd>{remoteKey}</kbd>
      {label}
    </button>
  )
}
