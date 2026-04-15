import test from 'node:test'
import assert from 'node:assert/strict'

import {
  exampleCases,
  getDefaultExampleCase,
  resolveExampleCase,
} from '../src/data/exampleShowcase.js'

test('example cases expose the three homepage demos in order', () => {
  assert.equal(exampleCases.length, 3)
  assert.deepEqual(
    exampleCases.map((item) => item.id),
    ['case1', 'case2', 'case3'],
  )
})

test('getDefaultExampleCase returns the first configured case', () => {
  assert.equal(getDefaultExampleCase().id, 'case1')
})

test('resolveExampleCase returns the requested case when id exists', () => {
  assert.equal(resolveExampleCase('case2').id, 'case2')
})

test('resolveExampleCase falls back to the default case for unknown ids', () => {
  assert.equal(resolveExampleCase('missing-case').id, 'case1')
})
