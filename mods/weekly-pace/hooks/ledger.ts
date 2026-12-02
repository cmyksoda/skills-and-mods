import type { EngineInterface } from 'claude-code'

import type { Tokens } from '../types'

type Totals = { usd: number; tokens: Tokens }

export type PerPoint = Totals & { from: number; to: number }

type Point = Totals & { percent: number }

const HOUR_MS = 3_600_000
const KEEP_AFTER_RESET_MS = 28 * 24 * HOUR_MS

export const NO_TOKENS: Tokens = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 }

export function addTokens(a: Tokens, b: Tokens): Tokens {
  return {
    input: a.input + b.input,
    output: a.output + b.output,
    cacheRead: a.cacheRead + b.cacheRead,
    cacheWrite: a.cacheWrite + b.cacheWrite,
  }
}

function subtract(a: Totals, b: Totals, divisor: number): Totals {
  const per = (x: number, y: number) => (x - y) / divisor

  return {
    usd: per(a.usd, b.usd),
    tokens: {
      input: per(a.tokens.input, b.tokens.input),
      output: per(a.tokens.output, b.tokens.output),
      cacheRead: per(a.tokens.cacheRead, b.tokens.cacheRead),
      cacheWrite: per(a.tokens.cacheWrite, b.tokens.cacheWrite),
    },
  }
}

// Rounded to the hour because readings of the same reset can differ by seconds.
export function weekOf(resetsAt: string): string | undefined {
  const time = Date.parse(resetsAt)
  if (Number.isNaN(time)) return undefined

  return new Date(Math.round(time / HOUR_MS) * HOUR_MS).toISOString().slice(0, 13)
}

async function root($: EngineInterface): Promise<string | undefined> {
  const config = await $.env.get('CLAUDE_CONFIG_DIR')
  if (config) return `${config}/plugins/data/weekly-pace`

  const home = await $.env.get('HOME')
  return home ? `${home}/.claude/plugins/data/weekly-pace` : undefined
}

async function readAll<T>($: EngineInterface, dir: string): Promise<T[]> {
  if (!(await $.fs.exists(dir))) return []

  const files = (await $.fs.list(dir)).filter(entry => entry.name.endsWith('.json'))
  const values = await Promise.all(
    files.map(file =>
      $.fs
        .read(`${dir}/${file.name}`)
        .then(text => JSON.parse(text) as T)
        .catch(() => undefined),
    ),
  )

  return values.filter(value => value !== undefined)
}

export async function saveShare(
  $: EngineInterface,
  week: string,
  instance: string,
  share: Totals,
): Promise<void> {
  const base = await root($)
  if (base) await $.fs.write(`${base}/${week}/sessions/${instance}.json`, JSON.stringify(share))
}

// Only the first session to see a point records it; the others would write the same sum.
export async function markPoint($: EngineInterface, week: string, percent: number): Promise<void> {
  const base = await root($)
  const path = `${base}/${week}/points/${percent}.json`
  if (!base || (await $.fs.exists(path))) return

  const shares = await readAll<Totals>($, `${base}/${week}/sessions`)
  const total = shares.reduce<Totals>(
    (sum, share) => ({ usd: sum.usd + share.usd, tokens: addTokens(sum.tokens, share.tokens) }),
    { usd: 0, tokens: NO_TOKENS },
  )
  await $.fs.write(path, JSON.stringify({ percent, ...total }))
}

// One session tells the user about each level; the rest would only repeat it.
export async function claimTelling(
  $: EngineInterface,
  week: string,
  level: number,
): Promise<boolean> {
  const base = await root($)
  if (!base) return true

  const path = `${base}/${week}/told/${level}.json`
  if (await $.fs.exists(path)) return false

  await $.fs.write(path, '{}')
  return true
}

export async function perPoint($: EngineInterface, week: string): Promise<PerPoint | undefined> {
  const base = await root($)
  if (!base) return undefined

  const points = (await readAll<Point>($, `${base}/${week}/points`)).sort(
    (a, b) => a.percent - b.percent,
  )
  const first = points[0]
  const last = points.at(-1)
  if (!first || !last || last.percent <= first.percent) return undefined

  return {
    from: first.percent,
    to: last.percent,
    ...subtract(last, first, last.percent - first.percent),
  }
}

export async function forgetOldWeeks($: EngineInterface, now: number): Promise<void> {
  const base = await root($)
  if (!base || !(await $.fs.exists(base))) return

  for (const entry of await $.fs.list(base)) {
    const resetAt = Date.parse(`${entry.name}:00:00Z`)
    if (entry.kind === 'dir' && now - resetAt > KEEP_AFTER_RESET_MS) {
      await $.process.run(['rm', '-r', '--', `${base}/${entry.name}`])
    }
  }
}
