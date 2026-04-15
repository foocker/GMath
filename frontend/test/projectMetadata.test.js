import test from 'node:test'
import assert from 'node:assert/strict'

import {
  buildProjectName,
  buildProjectRecord,
  buildGgbFilename,
  normalizeCategory,
} from '../src/lib/projectMetadata.js'

test('normalizeCategory falls back to other for unknown categories', () => {
  assert.equal(normalizeCategory('不存在的分类'), '其他')
  assert.equal(normalizeCategory('函数'), '函数')
  assert.equal(normalizeCategory('椭圆'), '椭圆')
  assert.equal(normalizeCategory('抛物线'), '抛物线')
  assert.equal(normalizeCategory('双曲线'), '双曲线')
  assert.equal(normalizeCategory('数列'), '数列')
})

test('buildProjectName uses category and timestamp', () => {
  const result = buildProjectName('平面几何', '2026-04-15 18:20')
  assert.equal(result, '平面几何_2026-04-15 18:20')
})

test('buildGgbFilename prefers the source image basename', () => {
  assert.equal(buildGgbFilename('题目-01.jpeg', '默认项目名'), '题目-01.ggb')
  assert.equal(buildGgbFilename('', '函数_2026-04-15 18:20'), '函数_2026-04-15 18:20.ggb')
})

test('buildProjectRecord keeps source image and generation for local persistence', () => {
  const record = buildProjectRecord({
    id: 'p-1',
    category: '椭圆',
    timestamp: '2026-04-15 18:20',
    imageDataUrl: 'data:image/png;base64,abc',
    imageName: 'case1.png',
    generation: { title: '示例', category: '椭圆' },
  })

  assert.equal(record.name, '椭圆_2026-04-15 18:20')
  assert.equal(record.sourceImageName, 'case1.png')
  assert.equal(record.sourceImageDataUrl, 'data:image/png;base64,abc')
  assert.equal(record.generation.title, '示例')
})
