import { expect, test } from 'vitest'
import { initialKioskState, kioskReducer, type KioskEvent } from './kioskMachine'

const customer = { sessionId: 'abc', photo: new Blob() }
const play = (...events: KioskEvent[]) => events.reduce(kioskReducer, initialKioskState)

test('a customer goes through every screen in order', () => {
  expect(play({ type: 'start' }).screen).toBe('consent')
  expect(play({ type: 'start' }, { type: 'agree' }).screen).toBe('capture')
  expect(
    play({ type: 'start' }, { type: 'agree' }, { type: 'photoAccepted', customer }),
  ).toEqual({ screen: 'fitting', customer })
})

test('the camera screen cannot be reached without consent', () => {
  expect(play({ type: 'agree' }).screen).toBe('welcome')
  expect(play({ type: 'start' }, { type: 'photoAccepted', customer }).screen).toBe('consent')
})

test('exit forgets the customer', () => {
  const end = play({ type: 'start' }, { type: 'agree' }, { type: 'photoAccepted', customer }, { type: 'exit' })
  expect(end).toEqual({ screen: 'welcome' })
})
