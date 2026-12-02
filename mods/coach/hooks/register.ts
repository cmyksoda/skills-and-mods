import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import { CHECK_PROMPT, REPLY_TOOL, WAKE_PROMPT, noteFor, parseNote, replyPrompt } from './prompts'

const isOn = atom({ plugin: 'coach', key: 'isOn' } as const, false)
const notesSent = atom({ plugin: 'coach', key: 'notesSent' } as const, 0)

// Each quiet look doubles the wait, so a session going well costs fewer forks.
const FIRST_LOOK_AFTER = 8
const LONGEST_WAIT = 64

type Pace = { wait: number; stepsUntilLook: number; looking?: Promise<void> }

const pace: Pace = { wait: FIRST_LOOK_AFTER, stepsUntilLook: FIRST_LOOK_AFTER }

// 'running' until a turn completes, so a reload mid-turn can't wake early.
// 'stopped' (aborted, errored) never wakes: the person is steering.
type Phase = 'running' | 'idle' | 'stopped'

const inbox: { phase: Phase; isUnread: boolean } = { phase: 'running', isUnread: false }

function logFailure($: EngineInterface, what: string, error: unknown): void {
  $.ui.log(`${what} failed: ${String(error)}`, { to: 'debug' })
}

function wakeAgent($: EngineInterface): void {
  $.prompt
    .submit({ text: WAKE_PROMPT })
    .catch(error => logFailure($, 'wake', error))
}

async function look($: EngineInterface): Promise<void> {
  const reply = await $.model.fork({ prompt: CHECK_PROMPT })
  if (!reply.isAnswered) {
    $.ui.log(`look skipped: ${reply.reason}`, { to: 'debug' })
    return
  }

  const note = parseNote(reply.text)
  // Turned off mid-look: the person no longer wants notes in this session.
  if (note === undefined || !(await read($, isOn))) {
    pace.wait = Math.min(pace.wait * 2, LONGEST_WAIT)
    return
  }

  pace.wait = FIRST_LOOK_AFTER
  await $.session.append({
    message: { type: 'user', content: [{ type: 'text', text: noteFor(note) }] },
  })
  // An agent between turns takes no step to read this; unread while idle means a wake is queued.
  const wasUnread = inbox.isUnread
  inbox.isUnread = true
  if (inbox.phase === 'idle' && !wasUnread) wakeAgent($)
  await update($, notesSent, sent => sent + 1)
  $.ui.log(`✦ coach → agent: ${note.replace(/\s+/g, ' ')}`)
}

function startLook($: EngineInterface): void {
  pace.looking = look($)
    .catch(error => logFailure($, 'look', error))
    .finally(() => {
      pace.looking = undefined
      pace.stepsUntilLook = pace.wait
    })
}

async function wake($: EngineInterface): Promise<void> {
  await $.tool.register({
    name: 'reply',
    description:
      'Talk back to the coach: the side agent the person turned on to watch this session and send you <coach-note> advice. Answer a note, push back on it, or ask the coach about your approach. It reads the same conversation you do, answers once, and cannot run tools.',
    inputSchema: {
      type: 'object',
      properties: {
        message: { type: 'string', description: 'What you want to tell or ask the coach' },
      },
      required: ['message'],
    },
  })
  $.ui.status('coach ✦ watching')
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'coach',
      description: 'A side agent that coaches the main agent through long autonomous work',
      argumentHint: '[on|off|now]',
      immediate: true,
    })
    // A hot reload starts the module afresh, but a session's on/off survives it.
    if (await read($, isOn)) await wake($)

    return next(e)
  })

  on('command.run', { command: 'coach' }, async ($, e) => {
    const word = e.args.trim().toLowerCase()
    const isWatching = await read($, isOn)

    if (word === 'on') {
      if (isWatching) return { text: 'The coach is already watching this session ✦' }
      await update($, isOn, () => true)
      await wake($)
      pace.wait = FIRST_LOOK_AFTER
      pace.stepsUntilLook = FIRST_LOOK_AFTER

      return {
        text: `The coach is watching this session ✦ first look in ${FIRST_LOOK_AFTER} model steps.`,
      }
    }

    if (word === 'off') {
      await update($, isOn, () => false)
      $.ui.status(undefined)

      return { text: 'The coach is resting for this session. /coach on wakes it.' }
    }

    if (word === 'now') {
      if (!isWatching) return { text: 'The coach is off here; /coach on first.' }
      if (pace.looking !== undefined) return { text: 'The coach is already looking.' }
      startLook($)

      return { text: 'The coach is looking over the session now…' }
    }

    const sent = await read($, notesSent)
    if (!isWatching) return { text: 'The coach is off for this session. /coach on wakes it.' }

    return {
      text: `The coach is watching ✦ ${sent} note${sent === 1 ? '' : 's'} sent; ${
        pace.looking === undefined
          ? `next look in ${pace.stepsUntilLook} model steps`
          : 'looking now'
      }.`,
    }
  })

  on('turn.start', ($, e, next) => {
    if (e.agentId === undefined) inbox.phase = 'running'

    return next(e)
  })

  on('turn.step', async function* ($, e, next) {
    // Only the main agent's own steps count; subagents run their own errands.
    const isMain = e.agentId === undefined
    if (isMain) inbox.isUnread = false
    if (isMain && pace.looking === undefined && (await read($, isOn))) {
      pace.stepsUntilLook -= 1
      if (pace.stepsUntilLook <= 0) startLook($)
    }

    return yield* next(e)
  })

  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) {
      inbox.phase = e.reason === 'answer' ? 'idle' : 'stopped'
      if (inbox.phase === 'idle' && inbox.isUnread && (await read($, isOn))) wakeAgent($)
    }

    return next(e)
  })

  on('tool.call', { tool: REPLY_TOOL }, async ($, e) => {
    if (!(await read($, isOn))) return { result: 'The coach is off for this session.' }

    const reply = await $.model.fork({ prompt: replyPrompt(e.message) })

    return {
      result: reply.isAnswered
        ? reply.text.trim()
        : `The coach could not answer (${reply.reason}).`,
    }
  })
}
