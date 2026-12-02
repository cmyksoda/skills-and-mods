# Credits

The approach this script is modeled on comes from
[claude_code_computer_use_mcp](https://github.com/SebastianBaltes/claude_code_computer_use_mcp)
by Sebastian Baltes. That project is an MCP server that gives Claude Code computer use on a Linux
desktop: it takes a screenshot, scales it to fit the API's image limits, then clicks, types and
scrolls on request. Its README lists the license as MIT.

That project is built on the X11 tools `xdotool` and `scrot`. `desktop-control` is a separate script
for KDE Plasma on Wayland, so its screenshots, input devices and window queries use Spectacle,
`/dev/uinput` and KWin scripts instead. The per-monitor screenshots, the gliding pointer and the
pointer ring are additions of this version.
