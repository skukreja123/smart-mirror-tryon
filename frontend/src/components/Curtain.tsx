import type { ReactNode } from 'react'

interface Props {
  closed: boolean
  children?: ReactNode
}

/** The fitting-room curtain. It fills its parent and hides what is behind it. */
export function Curtain({ closed, children }: Props) {
  return (
    <div className="curtain" data-closed={closed}>
      <div className="curtain-half" />
      <div className="curtain-half" />
      {closed && <div className="curtain-label">{children}</div>}
    </div>
  )
}
