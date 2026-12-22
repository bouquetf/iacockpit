import { readFileSync, readdirSync } from 'node:fs'
import { posix } from 'node:path'
import { expect, it } from 'vitest'
import { prepareSchema } from '../scripts/normalize-client.mjs'

it('adds the canonical server when the packaged schema omits it', () => {
  expect(JSON.parse(prepareSchema('{"openapi":"3.1.0"}'))).toEqual({
    openapi: '3.1.0',
    servers: [{ url: 'http://localhost:8080' }],
  })
})

it('preserves numeric response order in generated documentation', () => {
  const responses = '"responses":{"409":{},"200":{}}'
  expect(prepareSchema(`{"paths":{"/projects":{"get":{${responses}}}}}`)).toContain(responses)
})

it('keeps an explicit server unchanged', () => {
  const schema = '{"servers":[{"url":"https://example.invalid/v2"}]}'
  expect(prepareSchema(schema)).toBe(schema)
})

it('retains new model properties when adding the server', () => {
  const components = { schemas: { ProjectDTO: { properties: { schemaProbe: { type: 'string' } } } } }
  expect(JSON.parse(prepareSchema(JSON.stringify({ components })))).toMatchObject({ components })
})

const generated = 'src/generated'
const pages = readdirSync(generated + '/docs').filter(file => file.endsWith('.md'))
const readPage = file => readFileSync(generated + '/' + file, 'utf8').replace(/```[\s\S]*?```/g, '')

it('indexes every SDK page and links each footer back to its heading', () => {
  const index = readPage('README.md')
  const expectedPages = ['models', 'apis'].flatMap(directory =>
    readdirSync(generated + '/' + directory)
      .filter(file => file.endsWith('.ts') && file !== 'index.ts' && file !== 'base.ts')
      .map(file => posix.basename(file, '.ts') + '.md'),
  )
  expect(pages.length).toBeGreaterThan(0)
  expect([...pages].sort()).toEqual(expectedPages.sort())
  for (const page of pages) {
    const name = posix.basename(page, '.md')
    expect(index).toContain(`[${name}](docs/${page})`)
    const content = readPage('docs/' + page)
    expect(content).toContain(`[[Back to top]](#${name.toLowerCase()})`)
    expect(content).toContain('(../README.md#api-endpoints)')
    expect(content).toContain('(../README.md#models)')
    expect(content).toContain('(../README.md)')
  }
})

it('resolves local SDK links and heading fragments', () => {
  for (const file of [...pages.map(page => 'docs/' + page), 'README.md']) {
    for (const [, link] of readPage(file).matchAll(/]\(([^)]+)\)/g)) {
      const [target, fragment] = link.split('#')
      const destination = target ? posix.join(posix.dirname(file), target) : file
      const content = readPage(destination)
      if (fragment !== undefined) {
        const headings = [...content.matchAll(/^#+ (.+)$/gm)]
        const anchors = headings.map(match => match[1].toLowerCase().replaceAll(' ', '-'))
        expect(anchors, file + ' -> ' + link).toContain(fragment)
      }
    }
  }
})

it('keeps both borders on every generated table row', () => {
  for (const page of pages) {
    for (const row of readPage('docs/' + page).split(/\r?\n/)) {
      if (row.includes('|')) expect(row, page).toMatch(/^\|.*\|$/)
    }
  }
})
