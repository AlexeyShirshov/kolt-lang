// Run with node docs/language/tools/check.mjs from the repository root.
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { deepStrictEqual, ok } from 'node:assert/strict'
import { fileURLToPath } from 'node:url'

const root = new URL('../', import.meta.url)
const read = url => readFileSync(url, 'utf8').replaceAll('\r\n', '\n')
const files = dir => readdirSync(dir).filter(name => name !== "README.md" && /\.(md|yml)$/.test(name)).sort()
const blocks = text => [...text.matchAll(/^```(?:antlr|kotlin)\n[\s\S]*?^```$/gm)].map(m => m[0])
for (const section of ['', 'standard/', 'decisions/', 'proposals/']) {
  const [en, ru] = [root, new URL('ru/', root)].map(base => new URL(section, base))
  deepStrictEqual(files(en), files(ru), section + 'file list')
  for (const file of files(en)) {
    const urls = [en, ru].map(dir => new URL(file, dir))
    const [left, right] = urls.map(read)
    deepStrictEqual(blocks(left), blocks(right), section + file)
    for (const url of urls) {
      const text = read(url)
      ok(!/^```ebnf\b/im.test(text), `Use ANTLR 4 notation in ${fileURLToPath(url)}`)
      for (const match of text.matchAll(/\]\(([^)]+)\)|^\s*href:\s*(\S+)/gm)) {
        const target = new URL(match[1] ?? match[2], url)
        if (target.protocol === 'file:') ok(existsSync(target), fileURLToPath(target))
      }
    }
  }
}
console.log('Language links, file lists and code blocks match.')
