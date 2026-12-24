/**
 * The screens and the allowed moves between them:
 *
 *   welcome -> consent -> capture -> fitting
 *      ^__________|__________|_________|   (exit)
 *
 * A move that makes no sense for the current screen is ignored.
 */
export interface Customer {
  sessionId: string
  photo: Blob
}

export type KioskState =
  | { screen: 'welcome' }
  | { screen: 'consent' }
  | { screen: 'capture' }
  | { screen: 'fitting'; customer: Customer }

export type KioskEvent =
  | { type: 'start' }
  | { type: 'agree' }
  | { type: 'photoAccepted'; customer: Customer }
  | { type: 'exit' }

export const initialKioskState: KioskState = { screen: 'welcome' }

export function kioskReducer(state: KioskState, event: KioskEvent): KioskState {
  switch (event.type) {
    case 'start':
      return state.screen === 'welcome' ? { screen: 'consent' } : state
    case 'agree':
      return state.screen === 'consent' ? { screen: 'capture' } : state
    case 'photoAccepted':
      return state.screen === 'capture' ? { screen: 'fitting', customer: event.customer } : state
    case 'exit':
      return initialKioskState
  }
}
