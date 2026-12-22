// @vitest-environment node
import { expect, test } from 'vitest'
import { build } from 'vite'
import manifest from '../package.json'

test('the browser build includes React and Query without routing or test tools', async () => {
  const direct = { ...manifest.dependencies, ...manifest.devDependencies }
  expect(direct).not.toHaveProperty('react-router-dom')
  expect(direct).not.toHaveProperty('react-router')

  const result = await build({ build: { write: false }, logLevel: 'silent' })
  if ('on' in result) throw new Error('Expected a one-shot build, received a watcher')
  const modules = [result].flat().flatMap(({ output }) =>
    output.flatMap(file => file.type === 'chunk' ? file.moduleIds : []),
  ).map(id => id.replace(/\\/g, '/'))

  expect(modules).toContainEqual(expect.stringContaining('/node_modules/react-dom/'))
  expect(modules).toContainEqual(expect.stringContaining('/node_modules/@tanstack/react-query/'))
  expect(modules.filter(id => /\/node_modules\/(react-router(-dom)?|vite|vitest|tinypool|esbuild)\//.test(id))).toEqual([])
})
