declare module 'claude-code' {
  interface PluginState {
    coach: { isOn: boolean; notesSent: number }
  }

  interface McpToolInputs {
    mcp__coach__reply: { message: string }
  }
}
