import type { PerPoint } from './ledger'

const FIRST_NOTE = 0
const STEP = 5
const TELL_USER_FROM = 75
const EVERY_POINT_FROM = 90
const LIMIT = 100

const FULL_SPEED =
  "Keep working at full speed and use as many agents as the task needs: don't slow down, cut agents or trim scope because of usage."

export function noteLevel(percent: number): number | undefined {
  if (percent < FIRST_NOTE) return undefined
  if (percent >= EVERY_POINT_FROM) return Math.min(Math.floor(percent), LIMIT)

  return Math.floor(percent / STEP) * STEP
}

function nextLevel(level: number): number | undefined {
  if (level >= LIMIT) return undefined

  return level < EVERY_POINT_FROM ? level + STEP : level + 1
}

function duration(ms: number): string {
  const minutes = Math.max(0, Math.round(ms / 60_000))
  const days = Math.floor(minutes / 1440)
  const hours = Math.floor((minutes % 1440) / 60)

  if (days > 0) return `${days}d ${hours}h`
  if (hours > 0) return `${hours}h ${minutes % 60}m`
  return `${minutes}m`
}

function count(n: number): string {
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)}M`
  if (n >= 1e3) return `${Math.round(n / 1e3)}k`
  return String(Math.round(n))
}

function dollars(usd: number): string {
  return usd >= 10 ? `$${Math.round(usd)}` : `$${usd.toFixed(2)}`
}

export function lineFor(percent: number): string {
  return `You're at ${Math.floor(percent)}% of your weekly usage limit`
}

const ALREADY_TOLD = 'Another session has already told the user, so there is no need to mention it.'

export function tellsUser(level: number): boolean {
  return level >= TELL_USER_FROM
}

function advice(level: number, previous: number | undefined, tell: boolean): string {
  if (!tellsUser(level)) return `${FULL_SPEED} No need to mention it to the user.`
  if (level < EVERY_POINT_FROM) {
    return tell
      ? `${FULL_SPEED} Mention the weekly usage percentage to the user once, in one line of ` +
        'your next reply.'
      : `${FULL_SPEED} ${ALREADY_TOLD}`
  }
  // A session that first hears of the limit at 93% hasn't started pacing yet either.
  if ((previous ?? -1) < EVERY_POINT_FROM) {
    const pace =
      `Usage has reached ${EVERY_POINT_FROM}%, so it's time to pace: weigh cost, with fewer ` +
      'agents and smaller batches where you can.'
    return tell
      ? `${pace} Tell the user once, in your next reply, that you're starting to pace.`
      : `${pace} ${ALREADY_TOLD}`
  }

  return tell
    ? 'Keep pacing, and mention the new percentage to the user once, in one line of your next ' +
      'reply.'
    : `Keep pacing. ${ALREADY_TOLD}`
}

type NoteInput = {
  level: number
  percent: number
  previous?: number
  tell?: boolean
  resetsInMs?: number
  rate?: PerPoint
}

export function noteFor({
  level,
  percent,
  previous,
  tell = true,
  resetsInMs,
  rate,
}: NoteInput): string {
  const resets = resetsInMs === undefined ? '' : `; it resets in ${duration(resetsInMs)}`
  const lines = [`The account's weekly usage, shared by every session, is at ${percent}%${resets}.`]

  if (rate) {
    const { input, output, cacheRead, cacheWrite } = rate.tokens
    lines.push(
      `This week one point has cost about ${dollars(rate.usd)} API-equivalent, or ` +
        `${count(input + output + cacheRead + cacheWrite)} tokens (${count(output)} of them output), ` +
        `measured from ${rate.from}% to ${rate.to}% across Claude Code on this computer.`,
    )
  } else {
    lines.push("What one point costs this week isn't measured yet.")
  }

  const next = nextLevel(level)
  const nextNote = next === undefined ? '' : ` Next note at ${next}%.`
  lines.push(`From the weekly-pace mod. ${advice(level, previous, tell)}${nextNote}`)

  return `<weekly-usage>\n${lines.join('\n')}\n</weekly-usage>`
}
