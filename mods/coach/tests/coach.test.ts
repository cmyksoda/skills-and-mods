import { expect, mock, test } from 'claude-code/testing'
import type { Engine, MockClock } from 'claude-code/testing'
import type { On } from 'claude-code'

import { WAKE_PROMPT, noteFor, parseNote } from '../hooks/prompts'

const USAGE = {
  input_tokens: 10,
  output_tokens: 20,
  cache_creation_input_tokens: 0,
  cache_read_input_tokens: 5000,
}

const PRESENTATION = { isFullscreen: false, columns: 100 }

function session(on: On, answers: string[], late?: { clock: MockClock; ms: number }) {
  const seen = {
    forks: [] as string[],
    tools: [] as string[],
    logs: [] as string[],
    wakes: [] as string[],
  }
  const rows = mock.session(on)

  on('ui.log', ($, e) => {
    seen.logs.push(e.text)

    return { value: undefined }
  })
  on('ui.status', () => ({ value: undefined }))

  on('model.fork', async ($, e) => {
    seen.forks.push(e.prompt)
    if (late !== undefined) await late.clock.sleep(late.ms)

    return { value: { isAnswered: true, text: answers.shift() ?? 'note: none', usage: USAGE } }
  })
  on('tool.register', ($, e) => {
    seen.tools.push(e.name)

    return { value: { tool: `mcp__coach__${e.name}` } }
  })
  on('turn.step', async function* ($, e) {
    return {
      turnId: e.turnId,
      index: e.index,
      answer: '',
      toolUses: [],
      stopReason: 'end_turn',
      usage: null,
    }
  })
  on('turn.start', ($, e) => ({ turnId: e.turnId }))
  on('turn.complete', ($, e) => ({ text: e.answer }))
  on('prompt.submit', ($, e) => {
    seen.wakes.push(e.text)

    return { text: e.text }
  })

  return { ...seen, appended: () => rows.appended() }
}

async function coach($: Engine, args: string) {
  const { text } = await $.command.run({
    command: 'coach',
    args,
    origin: { kind: 'composer' },
    presentation: PRESENTATION,
  })

  return text ?? ''
}

async function steps($: Engine, count: number, agentId?: string) {
  for (let index = 0; index < count; index++) {
    const step = $.turn.step({ turnId: 'turn', index, model: 'opus', messageCount: 4, agentId })
    for await (const _chunk of step);
  }
}

async function turnStarts($: Engine) {
  await $.turn.start({ text: 'carry on', turnId: 'turn' })
}

async function turnEnds(
  $: Engine,
  reason: 'answer' | 'aborted' | 'error' = 'answer',
  agentId?: string,
) {
  await $.turn.complete({
    answer: '',
    durationMs: 1000,
    isAborted: reason === 'aborted',
    turnId: 'turn',
    reason,
    agentId,
  })
}

test('the coach stays asleep until /coach on', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, [])

  await steps($, 40)
  await clock.settle()

  expect(seen.forks.length).toBe(0)
  expect(await coach($, '')).toMatch(/off for this session/)
})

test('/coach on takes its first look after eight steps', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, [
    'note: The build reruns everything each loop; `make -j8 kernel` alone covers this change.',
  ])

  expect(await coach($, 'on')).toMatch(/watching/)
  expect(seen.tools).toEqual(['reply'])

  await steps($, 7)
  await clock.settle()
  expect(seen.forks.length).toBe(0)

  await steps($, 1)
  await clock.settle()
  expect(seen.forks.length).toBe(1)
  expect(seen.forks[0]).toMatch(/You are the coach/)
})

// The test kit can't answer a mod's own session.append yet, so the note's wording is checked on its own.
test("a note reaches the main agent framed as a peer's advice", () => {
  const note = noteFor('`make -j8 kernel` alone covers this change.')

  expect(note).toMatch(/^<coach-note>/)
  expect(note).toMatch(/make -j8 kernel/)
  expect(note).toMatch(/not the person's instruction/)
  expect(note).toMatch(/mcp__coach__reply/)
})

test('a quiet look doubles the wait before the next one', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: none', 'note: None.'])

  await coach($, 'on')
  await steps($, 8)
  await clock.settle()
  expect(seen.forks.length).toBe(1)

  await steps($, 15)
  await clock.settle()
  expect(seen.forks.length).toBe(1)

  await steps($, 1)
  await clock.settle()
  expect(seen.forks.length).toBe(2)
})

test("a subagent's steps never count toward a look", async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, [])

  await coach($, 'on')
  await steps($, 40, 'agent-1')
  await clock.settle()

  expect(seen.forks.length).toBe(0)
})

test('/coach off rests it, and a note that lands after is dropped', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: something worth knowing.'], { clock, ms: 5000 })

  await coach($, 'on')
  await steps($, 8)
  await clock.settle()
  expect(seen.forks.length).toBe(1)

  await coach($, 'off')
  await clock.advance(5000)

  expect(seen.logs).toEqual([])
  expect(await coach($, '')).toMatch(/off for this session/)
})

test('the main agent can talk back through the reply tool', async ($, on) => {
  session(on, ['Fair: the incremental build already ran, so drop my point.'])

  await coach($, 'on')
  const answer = await $.tool.call({
    tool: 'mcp__coach__reply',
    message: 'I already rebuilt only the kernel.',
  })

  expect(answer.deny).toBeUndefined()
  expect(answer.result).toBe('Fair: the incremental build already ran, so drop my point.')
})

test('the reply tool says so when the coach is off', async ($, on) => {
  const seen = session(on, [])

  const answer = await $.tool.call({ tool: 'mcp__coach__reply', message: 'hello?' })

  expect(answer.result).toBe('The coach is off for this session.')
  expect(seen.forks.length).toBe(0)
})

test('notes parse out of the forms a model writes them in', () => {
  expect(parseNote('note: none')).toBeUndefined()
  expect(parseNote('Note: None — all good.')).toBeUndefined()
  expect(parseNote('nothing to say')).toBeUndefined()
  expect(parseNote('note: Poll less.\nUse Monitor instead.')).toBe(
    'Poll less.\nUse Monitor instead.',
  )
  expect(parseNote('Thinking it over.\n**note:** Use Monitor.')).toBe('Use Monitor.')
})

test('a note that lands after the turn ended wakes the main agent', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: `make -j8 kernel` alone covers this change.'], {
    clock,
    ms: 5000,
  })

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await turnEnds($)
  await clock.advance(4999)
  expect(seen.wakes).toEqual([])

  await clock.advance(1)
  expect(seen.appended().length).toBe(1)
  expect(seen.wakes).toEqual([WAKE_PROMPT])
})

test('a note still unread when the turn ends wakes the main agent', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: `make -j8 kernel` alone covers this change.'])

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await clock.settle()
  expect(seen.appended().length).toBe(1)
  expect(seen.wakes).toEqual([])

  await turnEnds($)
  await clock.settle()
  expect(seen.wakes).toEqual([WAKE_PROMPT])
})

test('a mid-turn note is read at the next step and does not also wake the main agent', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: `make -j8 kernel` alone covers this change.'])

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await clock.settle()
  await steps($, 1)
  await turnEnds($)
  await clock.settle()

  expect(seen.appended().length).toBe(1)
  expect(seen.wakes).toEqual([])
})

test('no wake while the coach is off', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: never asked for.'])

  await turnStarts($)
  await steps($, 40)
  await turnEnds($)
  await clock.settle()

  expect(seen.forks.length).toBe(0)
  expect(seen.wakes).toEqual([])
})

test('/coach off before the turn ends cancels the wake', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: something worth knowing.'])

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await clock.settle()
  expect(seen.appended().length).toBe(1)

  await coach($, 'off')
  await turnEnds($)
  await clock.settle()

  expect(seen.wakes).toEqual([])
})

test('/coach off while the session is idle drops a late note without waking the main agent', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: something worth knowing.'], { clock, ms: 5000 })

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await turnEnds($)
  await coach($, 'off')
  await clock.advance(5000)

  expect(seen.appended()).toEqual([])
  expect(seen.wakes).toEqual([])
})

test('an interrupted turn does not wake the main agent for a note it never read', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: something worth knowing.'])

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await clock.settle()
  await turnEnds($, 'aborted')
  await clock.settle()

  expect(seen.appended().length).toBe(1)
  expect(seen.wakes).toEqual([])
})

test('a note that lands after an interrupt does not wake the main agent', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: something worth knowing.'], { clock, ms: 5000 })

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await turnEnds($, 'error')
  await clock.advance(5000)

  expect(seen.appended().length).toBe(1)
  expect(seen.wakes).toEqual([])
})

test("a subagent's steps and turns neither read nor wake for the main agent", async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: `make -j8 kernel` alone covers this change.'])

  await coach($, 'on')
  await turnStarts($)
  await steps($, 8)
  await clock.settle()
  await steps($, 3, 'agent-1')
  await turnEnds($, 'answer', 'agent-1')
  await clock.settle()
  expect(seen.wakes).toEqual([])

  await turnEnds($)
  await clock.settle()
  expect(seen.wakes).toEqual([WAKE_PROMPT])
})

test('a second note before the main agent wakes does not wake it twice', async ($, on) => {
  const clock = mock.clock(on)
  const seen = session(on, ['note: one.', 'note: two.'])

  await coach($, 'on')
  await turnStarts($)
  await turnEnds($)
  await coach($, 'now')
  await clock.settle()
  await coach($, 'now')
  await clock.settle()

  expect(seen.appended().length).toBe(2)
  expect(seen.wakes).toEqual([WAKE_PROMPT])
})
