# GeoVerse × Concat editing integration

## Component
- Project: [jub0t/Concat](https://github.com/jub0t/Concat)
- Local checkout: `tools/Concat`
- Pinned upstream commit: `08b59d72020972f5a4b31b2aa9c2ca268c5fdb25` (Concat v0.2.14-era source)
- License: AGPL-3.0-or-later; review the upstream license and notices before redistributing a modified build or offering it as a network service.
- Official downloads: https://github.com/jub0t/Concat/releases
- Official site: https://concatapp.com/

## Role in GeoVerse
Concat is the editorial finishing stage, not a replacement for GIS or map rendering:
1. QGIS validates and exports source-backed GIS layers.
2. OpenAnimateMyMaps / MapStage produce animated map and terrain scenes.
3. GeoVerse's render workflow produces scene clips and the Dari narration/audio assets.
4. Concat assembles the clips on a multitrack timeline, adds narration, English on-screen titles, captions, sound design and transitions, then exports the final 16:9 master. Shorts are derived from the approved long-form master.

The historical boundary geometry and its dates must remain sourced and uncertainty-labelled. Concat is not a source for historical borders. Do not add flags, political emblems or slogans to GeoVerse visuals.

## Install on the Windows workstation
1. Download the Windows x64 installer from the official [Concat Releases](https://github.com/jub0t/Concat/releases) page. Concat is beta software; verify the release asset and checksum shown by upstream before installing.
2. Open Concat once. In Settings → Automation, enable **Scripts and apps**.
3. The installed binary is normally `%LOCALAPPDATA%\\Programs\\Concat\\concat.exe` (per-user install) or `C:\\Program Files\\Concat\\concat.exe` (machine-wide install).
4. Initialize the GeoVerse source checkout:
   ```powershell
   git submodule update --init --recursive
   ```

## AI-agent / MCP connection
Concat provides a local MCP server. It must run on the workstation where Concat is installed; a GitHub Actions runner cannot reach the user's desktop process.

For a Windows MCP client, configure the local server with the installed executable and `--mcp`:
```json
{
  "mcpServers": {
    "concat": {
      "command": "C:\\\\Program Files\\\\Concat\\\\concat.exe",
      "args": ["--mcp", "auto"]
    }
  }
}
```
For a per-user installation, replace the command with the actual path under `%LOCALAPPDATA%\\Programs\\Concat\\concat.exe`. Use the upstream [MCP guide](https://github.com/jub0t/Concat/blob/main/docs/MCP.md) for the latest setup and security details.

The MCP server can create/open projects, import media, edit tracks and clips, add titles/captions/effects/keyframes, inspect preview frames, and export. Start with a separate GeoVerse project; do not overwrite source scene renders. Concat's agent edits are saved only after an explicit project save/export.

## Current integration boundary
This commit pins the Concat source as a submodule and documents the local MCP handoff. It does **not** install Concat on the user's PC, launch its GUI, authorize a local MCP client, or perform a rendered edit. Those actions require the desktop application on the user's computer. The existing GitHub Actions render remains independent and should not be interrupted by this integration branch.
