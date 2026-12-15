# SAI Painting Skill (`sai-painting`)

**English** · [简体中文](README.zh-CN.md)

An agent skill for PaintTool SAI / SAI 2 style digital painting workflows powered by the local [`sumi`](https://github.com/congyuemao/sumi) MCP server (`sumi-mcp.exe`).

## What This Skill Teaches an AI Agent

- **Inspect-first, region-by-region painting**: Inspect `document_info` / `window_state`, paint one focused region at a time, and visually audit via `preview: "auto"` or `get_canvas(region=..., grid=...)` between passes.
- **Authentic SAI / SAI 2 layer craft**: Bottom-to-top layer stacks, folders (`pass_through`), clipping groups, `locks.alpha` (Preserve Opacity), layer masks, selection-source `bucket_fill`, vector pen linework (`add_pen_layer` / `pen_path` / `edit_pen_paths`), symmetry/perspective rulers, and all 34 SAI blend modes.
- **Accurate `sumi` brush engine control**: All 13 `ToolKind`s, exact `0–1` vs percentage unit rules, mixing-brush behavior on toned grounds (`blending`, `dilution`, `persistence`, `blur_pressure`), reusable `brushes` maps in `apply_commands`, built-in presets, bundled assets, `preview_brush`, and `scratch_paint` / `scratch_pick` color mixing.
- **Safe `.sai2` file workflows**: Non-undoable operation guards, `checkpoint` snapshots, `dry_run` previews, crash recovery (`recover_session`), `.sai2` round-trip verification (`save_file(..., verify=true)`), and live co-painting via `--attach`.

## Repository Layout

```text
SAI-Painting-Skill/
├── SKILL.md                           # Main skill instructions (progressive disclosure)
├── README.md                          # Setup and usage guide
├── LICENSE                            # MIT License
├── references/
│   ├── mcp-tools-reference.md         # Complete catalog of all 77 standalone + 3 attach tools & 34 blend modes
│   ├── brushes-and-materials.md       # Brush tools, parameters, presets, bristles/textures/paper & scratch pad
│   ├── sai-workflows.md               # Step-by-step anime cel-shading, painterly, vector inking & .sai2 editing recipes
│   ├── anatomy-and-poses.md           # Distilled figure anatomy, line-weight ladder, 38-angle perspective & action poses
│   ├── hands-and-grips.md             # Distilled hand geometry, 5 grip archetypes & SAI hand-inking checklist
│   └── lineart-atlas-index.json       # Compact category metadata & 38-angle camera decoder (no raw images bundled)
└── scripts/
    ├── pose_blueprint.py              # Zero-dependency parametric figure/hand scaffold generator for sumi apply_commands
    └── lineart_ref.py                 # Optional local reference search + single-centerline OpenCV vectorizer for sumi
```

## Prerequisites: Install `sumi`

1. Download the latest `sumi-<version>-windows-x64.zip` from [congyuemao/sumi Releases](https://github.com/congyuemao/sumi/releases) (requires 64-bit Windows 10 or 11).
2. Unzip it to a permanent folder, e.g. `C:\Users\<You>\AppData\Local\Programs\sumi\`.
3. Register `sumi-mcp.exe` in your MCP client config:

### Antigravity (`~/.gemini/config/mcp_config.json`) / Claude Desktop / `.mcp.json`

**Standalone mode** (headless canvas, always ready without opening `sumi.exe`):

```json
{
  "mcpServers": {
    "sumi": {
      "command": "C:\\Users\\<You>\\AppData\\Local\\Programs\\sumi\\sumi-mcp.exe",
      "args": []
    }
  }
}
```

**Live attach mode** (paints live inside an open `sumi.exe` window while you watch):

1. Open `sumi.exe` and enable **Others → Allow AI Connections (MCP)**.
2. Set `"args": ["--attach"]` (note: `--attach` exits with an error if no `sumi.exe` window is listening).

### Codex (`~/.codex/config.toml`)

```toml
[mcp_servers.sumi]
command = 'C:\Users\<You>\AppData\Local\Programs\sumi\sumi-mcp.exe'
args = [] # or ["--attach"]
```

## Installing This Skill

Copy or clone this repository into your agent's skills directory as `sai-painting`:

- **Antigravity (global)**: `~/.gemini/config/skills/sai-painting/`
- **Antigravity (workspace)**: `<project>/.agents/skills/sai-painting/`
- **Claude Code / Codex**: `~/.claude/skills/sai-painting/` or `~/.codex/skills/sai-painting/`

## License

MIT — see [LICENSE](LICENSE).
