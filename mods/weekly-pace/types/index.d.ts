export type Tokens = {
  input: number
  output: number
  cacheRead: number
  cacheWrite: number
}

export type Tally = {
  // Names this process's share file, so a resumed session never overwrites an older count.
  instance: string
  week?: string
  usdAtWeekStart: number
  tokens: Tokens
  lastNoted?: number
}

declare module 'claude-code' {
  interface PluginState {
    'weekly-pace': { tally: Tally }
  }
}
