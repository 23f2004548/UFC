import test from 'node:test'
import assert from 'node:assert/strict'
import { fighter } from '../app/fighter.js'

test('each record count is a nonnegative integer', () => {
  for (const key of ['wins', 'losses', 'draws', 'noContests']) {
    assert.ok(Number.isInteger(fighter[key]) && fighter[key] >= 0, key)
  }
})
