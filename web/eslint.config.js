import js from '@eslint/js'
import { globalIgnores } from 'eslint/config'
import reactHooks from 'eslint-plugin-react-hooks'
import globals from 'globals'
import tseslint from 'typescript-eslint'

const files = ['**/*.{ts,tsx}']

export default [
  globalIgnores(['dist/', 'playwright-report/', 'test-results/', 'src/generated/']),
  js.configs.recommended,
  {
    files: ['scripts/**/*.mjs', 'eslint.config.js'],
    languageOptions: { globals: globals.nodeBuiltin },
  },
  ...tseslint.configs.recommended.map(config => ({ ...config, files })),
  { ...reactHooks.configs.flat.recommended, files },
]
