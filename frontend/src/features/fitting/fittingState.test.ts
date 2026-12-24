import { expect, test } from 'vitest'
import type { Category, Garment } from '../../api/types'
import { availableFilters, createFittingReducer, createInitialState, type FittingEvent } from './fittingState'

const garment = (id: string, category: Category): Garment => ({
  id, category, name: id, colour: 'White', price_pkr: 1000, image_url: '',
})
const garments = [garment('tee', 'top'), garment('shirt', 'top'), garment('jeans', 'bottom')]
const play = (...events: FittingEvent[]) =>
  events.reduce(createFittingReducer(garments), createInitialState(garments))

test('left and right move along the rail and stop at its ends', () => {
  expect(play({ type: 'move', step: 1 }).focusedId).toBe('shirt')
  expect(play({ type: 'move', step: -1 }).focusedId).toBe('tee')
})

test('changing the filter never leaves a hidden garment in focus', () => {
  const bottoms = play({ type: 'selectFilter', filter: 'bottom' })
  expect(bottoms.focusedId).toBe('jeans')
  expect(play({ type: 'move', step: 1 }, { type: 'selectFilter', filter: 'top' }).focusedId).toBe('shirt')
})

test('categories the shop does not sell are not offered', () => {
  expect(availableFilters(garments)).toEqual(['all', 'top', 'bottom'])
})

test('a finished picture is worn and remembered', () => {
  const picture = new Blob()
  const state = play({ type: 'requested', id: 'tee' }, { type: 'finished', id: 'tee', picture })
  expect(state).toMatchObject({ wornId: 'tee', pendingId: null })
  expect(play({ type: 'finished', id: 'tee', picture }, { type: 'wear', id: null }).results.tee).toBe(picture)
})

test('after a failure the customer keeps the last picture and can go on', () => {
  const state = play(
    { type: 'finished', id: 'tee', picture: new Blob() },
    { type: 'requested', id: 'jeans' },
    { type: 'failed', message: 'Try again' },
  )
  expect(state).toMatchObject({ wornId: 'tee', pendingId: null, error: 'Try again' })
})
