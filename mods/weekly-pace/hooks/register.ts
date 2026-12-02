import { atom, update } from 'claude-code'
import type { EngineInterface, ModelUsage, Register, SessionRateLimit } from 'claude-code'

import type { Tally, Tokens } from '../types'
import {
  NO_TOKENS,
  addTokens,
  claimTelling,
  forgetOldWeeks,
  markPoint,
  perPoint,
  saveShare,
  weekOf,
} from './ledger'
import { lineFor, noteFor, noteLevel, tellsUser } from './note'

const tally = atom({ plugin: 'weekly-pace', key: 'tally' } as const, {
  instance: '',
  usdAtWeekStart: 0,
  tokens: NO_TOKENS,
} as Tally)

function tokensOf(usage: ModelUsage): Tokens {
  return {
    input: usage.input_tokens,
    output: usage.output_tokens,
    cacheRead: usage.cache_read_input_tokens,
    cacheWrite: usage.cache_creation_input_tokens,
  }
}

async function spentUsd($: EngineInterface): Promise<number> {
  return (await $.session.usage()).cost?.usd ?? 0
}

async function saveOwnShare($: EngineInterface, mine: Tally): Promise<void> {
  if (mine.week === undefined || mine.instance === '') return

  const usd = (await spentUsd($)) - mine.usdAtWeekStart
  await saveShare($, mine.week, mine.instance, { usd, tokens: mine.tokens })
}

async function enterWeek($: EngineInterface, week: string | undefined): Promise<Tally> {
  const usd = await spentUsd($)

  return update($, tally, mine => {
    if (week === undefined || mine.week === week) return mine
    // Tokens counted before the first reading belong to the week it names.
    if (mine.week === undefined) return { ...mine, week }

    return { ...mine, week, usdAtWeekStart: usd, tokens: NO_TOKENS, lastNoted: undefined }
  })
}

async function onWeeklyReading($: EngineInterface, weekly: SessionRateLimit): Promise<void> {
  const week = weekly.resetsAt === undefined ? undefined : weekOf(weekly.resetsAt)
  const mine = await enterWeek($, week)

  if (week !== undefined) {
    await saveOwnShare($, mine)
    await markPoint($, week, Math.floor(weekly.percentUsed))
  }

  const level = noteLevel(weekly.percentUsed)
  if (level === undefined || level <= (mine.lastNoted ?? -1)) return

  await update($, tally, current => ({ ...current, lastNoted: level }))

  const now = await $.clock.now()
  const resetsAt = weekly.resetsAt === undefined ? Number.NaN : Date.parse(weekly.resetsAt)
  const tell = tellsUser(level) && (week === undefined || (await claimTelling($, week, level)))
  const text = noteFor({
    level,
    percent: weekly.percentUsed,
    previous: mine.lastNoted,
    tell,
    resetsInMs: Number.isNaN(resetsAt) ? undefined : resetsAt - now,
    rate: week === undefined ? undefined : await perPoint($, week),
  })

  await $.session.append({ message: { type: 'user', content: [{ type: 'text', text }] } })
  $.ui.log(lineFor(weekly.percentUsed))
}

function logFailure($: EngineInterface, what: string, error: unknown): void {
  $.ui.log(`${what} failed: ${String(error)}`, { to: 'debug' })
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const started = await next(e)

    try {
      const usd = await spentUsd($)
      const id = (await $.session.id()).slice(0, 8)
      const now = await $.clock.now()
      await update($, tally, mine =>
        mine.instance === ''
          ? { ...mine, instance: `${id}-${now.toString(36)}`, usdAtWeekStart: usd }
          : mine,
      )
      await forgetOldWeeks($, now)
    } catch (error) {
      logFailure($, 'start', error)
    }

    return started
  })

  // Every model request counts, a subagent's too: they all draw on the same limit.
  on('turn.step', async function* ($, e, next) {
    const step = yield* next(e)

    if (step.usage) {
      try {
        const usage = step.usage
        const mine = await update($, tally, current => ({
          ...current,
          tokens: addTokens(current.tokens, tokensOf(usage)),
        }))
        await saveOwnShare($, mine)
      } catch (error) {
        logFailure($, 'tally', error)
      }
    }

    return step
  })

  on('session.measure', async ($, e, next) => {
    const measured = await next(e)
    const weekly = e.rateLimits.find(limit => limit.kind === 'seven_day')

    if (weekly && e.changed.includes('rateLimits')) {
      try {
        await onWeeklyReading($, weekly)
      } catch (error) {
        logFailure($, 'weekly note', error)
      }
    }

    return measured
  })
}
