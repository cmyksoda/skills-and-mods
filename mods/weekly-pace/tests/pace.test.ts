import { expect, mock, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'
import type { FsEntry, On, TurnUsage } from 'claude-code'

const NOW = Date.parse('2026-11-02T12:00:00Z')
const RESET = '2026-11-06T02:00:00Z'
const DATA = '/home/test/.claude/plugins/data/weekly-pace'

type Usage = Omit<TurnUsage, 'model'>

type World = { files: Map<string, string>; usd: number; ran: string[][]; usage?: Usage }

function children(world: World, dir: string): FsEntry[] {
  const names = new Map<string, FsEntry['kind']>()
  for (const path of world.files.keys()) {
    if (!path.startsWith(`${dir}/`)) continue
    const [name = '', ...rest] = path.slice(dir.length + 1).split('/')
    names.set(name, rest.length > 0 ? 'dir' : 'file')
  }

  return [...names].map(([name, kind]) => ({ name, kind, size: 0, mtimeMs: 0, isLink: false }))
}

// Everything beneath the mod: an in-memory disk, a clock, and the session's figures.
function world(on: On): World {
  const state: World = { files: new Map(), usd: 0, ran: [] }
  const exists = (path: string) =>
    state.files.has(path) || [...state.files.keys()].some(file => file.startsWith(`${path}/`))

  mock.env(on, { HOME: '/home/test' })
  mock.clock(on, { now: NOW })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.measure', (_, e) => ({ changed: e.changed }))
  on('session.id', () => ({ value: 'abcdef12-0000' }))
  on('session.usage', () => ({
    value: {
      startedAt: NOW,
      context: { window: 200_000 },
      rateLimits: [],
      cost: { usd: state.usd },
    },
  }))
  on('fs.exists', (_, e) => ({ value: exists(e.path) }))
  on('fs.list', (_, e) => ({ value: children(state, e.path) }))
  on('fs.read', (_, e) => {
    const text = state.files.get(e.path)
    if (text === undefined) throw new Error(`ENOENT ${e.path}`)
    return { value: text }
  })
  on('fs.write', (_, e) => {
    state.files.set(e.path, e.text)
    return { value: undefined }
  })
  on('turn.step', async function* (_, e) {
    const usage = state.usage === undefined ? null : { ...state.usage, model: 'claude-opus-5-5' }
    return {
      turnId: e.turnId,
      index: e.index,
      answer: '',
      toolUses: [],
      stopReason: 'end_turn',
      usage,
    } as const
  })
  on('process.run', (_, e) => {
    state.ran.push([...e.argv])
    return {
      value: {
        exitCode: 0,
        stdout: '',
        stderr: '',
        isStdoutTruncated: false,
        isStderrTruncated: false,
      },
    }
  })

  return state
}

function start($: Engine) {
  return $.session.start({ cwd: '/', surface: null, isInteractive: false })
}

function measure($: Engine, percentUsed: number, resetsAt = RESET) {
  return $.session.measure({
    context: { window: 200_000 },
    rateLimits: [
      { kind: 'five_hour', percentUsed: 40 },
      { kind: 'seven_day', percentUsed, resetsAt },
    ],
    changed: ['rateLimits'],
  })
}

async function step($: Engine, disk: World, usage: Usage) {
  disk.usage = usage
  const stream = $.turn.step({ turnId: 't', index: 0, model: 'claude-opus-5-5', messageCount: 1 })
  for await (const _ of stream);
  await stream.result
}

function notes(session: ReturnType<typeof mock.session>): string[] {
  return session.appended().map(row => {
    const block = row.message.content[0]
    return block && typeof block === 'object' && 'text' in block ? String(block.text) : ''
  })
}

test('notes every 5 points from 0%', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  for (const percent of [0, 3, 5.2, 9.9, 40, 74.9]) await measure($, percent)

  const sent = notes(session)
  expect(sent.map(text => /usage, shared by every session, is at ([\d.]+)%/.exec(text)?.[1])).toEqual([
    '0', '5.2', '40', '74.9',
  ])
  expect(sent[0]).toContain('Next note at 5%.')
  expect(sent[3]).toContain('Next note at 75%.')
})

test('notes every 5 points up to 90% and every point from there', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  for (const percent of [75.2, 77, 80.4, 86, 89.9, 90, 90.5, 91.3, 100]) await measure($, percent)

  const sent = notes(session)
  expect(sent.map(text => /usage, shared by every session, is at ([\d.]+)%/.exec(text)?.[1])).toEqual([
    '75.2', '80.4', '86', '90', '91.3', '100',
  ])
  expect(sent[0]).toContain('Next note at 80%.')
  expect(sent[3]).toContain('Next note at 91%.')
  expect(sent[5]).not.toContain('Next note')
  expect(sent[0]).toContain('it resets in 3d 14h')
})

test('a session that starts late gets one note for where usage stands', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  await measure($, 87)

  const sent = notes(session)
  expect(sent.length).toBe(1)
  expect(sent[0]).toContain('is at 87%')
  expect(sent[0]).toContain('Next note at 90%.')
})

test('below 90% the note says to keep full speed, and to tell the user from 75%', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  for (const percent of [40, 80]) await measure($, percent)

  const [quiet, told] = notes(session)
  expect(quiet).toContain('Keep working at full speed and use as many agents as the task needs')
  expect(quiet).toContain('No need to mention it to the user.')
  expect(told).toContain('Keep working at full speed')
  expect(told).toContain('Mention the weekly usage percentage to the user')
  expect(told).not.toContain('time to pace')
})

test('from 90% the first note says pacing starts and later ones keep it going', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  for (const percent of [86, 90, 91]) await measure($, percent)

  const [, first, later] = notes(session)
  expect(first).toContain("Tell the user once, in your next reply, that you're starting to pace")
  expect(first).not.toContain('full speed')
  expect(later).toContain('Keep pacing, and mention the new percentage to the user')
  expect(later).not.toContain('starting to pace')
})

test('only the first session to reach a level tells the user', async ($, on) => {
  const disk = world(on)
  const session = mock.session(on)
  await start($)
  // Another session already reached 80% and told the user.
  disk.files.set(`${DATA}/2026-11-06T02/told/80.json`, '{}')

  for (const percent of [80, 86]) await measure($, percent)

  const [repeat, first] = notes(session)
  expect(repeat).toContain('Another session has already told the user')
  expect(repeat).not.toContain('Mention the weekly usage percentage')
  expect(first).toContain('Mention the weekly usage percentage to the user once')
  expect(disk.files.has(`${DATA}/2026-11-06T02/told/85.json`)).toBe(true)
})

test('a session that starts past 90% is told to start pacing', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  await measure($, 93)

  expect(notes(session)[0]).toContain('starting to pace')
})

test("measures one point's cost from every session's share", async ($, on) => {
  const disk = world(on)
  const session = mock.session(on)
  await start($)
  // Another session on this computer already spent this week.
  disk.files.set(
    `${DATA}/2026-11-06T02/sessions/other.json`,
    JSON.stringify({
      usd: 4,
      tokens: { input: 0, output: 500, cacheRead: 4500, cacheWrite: 0 },
    }),
  )

  disk.usd = 1
  await step($, disk, {
    input_tokens: 0,
    output_tokens: 1000,
    cache_read_input_tokens: 9000,
    cache_creation_input_tokens: 0,
  })
  await measure($, 80)
  expect(notes(session)[0]).toContain("What one point costs this week isn't measured yet.")
  expect(JSON.parse(disk.files.get(`${DATA}/2026-11-06T02/points/80.json`) ?? '{}').usd).toBe(5)

  disk.usd = 11
  await step($, disk, {
    input_tokens: 500,
    output_tokens: 2000,
    cache_read_input_tokens: 15000,
    cache_creation_input_tokens: 2500,
  })
  await measure($, 85)

  expect(notes(session)[1]).toContain(
    'one point has cost about $2.00 API-equivalent, or 4k tokens (400 of them output), measured from 80% to 85%',
  )
})

test('a new week starts the notes over', async ($, on) => {
  world(on)
  const session = mock.session(on)
  await start($)

  await measure($, 92)
  await measure($, 2, '2026-11-13T02:00:00Z')
  await measure($, 76, '2026-11-13T02:00:00Z')

  const sent = notes(session)
  expect(sent.length).toBe(3)
  expect(sent[1]).toContain('is at 2%')
  expect(sent[2]).toContain('is at 76%')
})

test('forgets weeks that reset more than four weeks ago', async ($, on) => {
  const disk = world(on)
  disk.files.set(`${DATA}/2026-09-20T02/points/80.json`, '{}')
  disk.files.set(`${DATA}/2026-10-30T02/points/80.json`, '{}')

  await start($)

  expect(disk.ran).toEqual([['rm', '-r', '--', `${DATA}/2026-09-20T02`]])
})

test('shows the user a dim line with each note', async ($, on) => {
  world(on)
  mock.session(on)
  const shown: string[] = []
  on('ui.log', (_, e) => {
    shown.push(`${e.to}: ${e.text}`)
    return { value: undefined }
  })
  await start($)

  for (const percent of [3, 5.2, 9.9]) await measure($, percent)

  expect(shown).toEqual([
    "transcript: You're at 3% of your weekly usage limit",
    "transcript: You're at 5% of your weekly usage limit",
  ])
})
