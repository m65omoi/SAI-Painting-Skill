# SAI 绘画技能包（`sai-painting`）

[English](README.md) · **简体中文**

一个面向 AI Agent 的 PaintTool SAI / SAI 2 风格分图层绘画 Skill，基于本地开源绘画软件 [`sumi`](https://github.com/congyuemao/sumi) 内置的 MCP 服务器（`sumi-mcp.exe`）驱动，不依赖云端生图 API，让 AI 真正按画师流程起稿、勾线、铺色、叠光影并保存可编辑的 `.sai2` 工程。

## 核心能力

- **先看再画的分区域作画闭环**：每次改动前先读取 `document_info` / `window_state`，按部位拆分批次绘制，并用 `preview: "auto"` 或 `get_canvas(region=..., grid=...)` 逐段视觉自检与纠偏。
- **正统 SAI / SAI 2 分层工作流**：自底向上图层树、文件夹（含 `pass_through` 穿透）、剪贴蒙版、保护不透明度（`locks.alpha`）、图层蒙版、选区来源油漆桶铺底、可编辑矢量钢笔层（`add_pen_layer` / `pen_path` / `edit_pen_paths`）、对称/透视尺以及全部 34 种混合模式。
- **精准的 `sumi` 笔刷引擎控制**：覆盖全部 13 种笔刷工具、严格的 `0–1` 与百分比/整数单位避坑（含 `PenStyle.hardness` `0–4` 整数规则）、有色底混色规律、批量复用 `brushes` 字典、内置预设、自带素材、`preview_brush` 试笔与 `scratch_paint` / `scratch_pick` 调色盘混色。
- **蒸馏后的人体、手部与透视规范**：从 3,086 张人体/手部/38 视角线稿中定量提取的线宽标尺、头身比与重心法则、手部拱形指节与 5 大持物范式、38 视角俯仰/方位透视模型，并附带零依赖参数化骨架脚本与单中心线矢量化工具。
- **安全可靠的 `.sai2` 工程读写**：不可撤销操作保护、`checkpoint` 快照回滚、`dry_run` 预演、崩溃恢复（`recover_session`）、`.sai2` 回读校验（`save_file(..., verify=true)`）以及 `--attach` 实时同屏协同作画。

## 仓库结构

```text
SAI-Painting-Skill/
├── SKILL.md                           # 主技能指令（渐进式披露入口）
├── README.md                          # 英文说明文档
├── README.zh-CN.md                    # 中文说明文档
├── LICENSE                            # MIT 开源协议
├── references/
│   ├── mcp-tools-reference.md         # 77 个独立 + 3 个附着模式 MCP 工具与 34 种混合模式速查
│   ├── brushes-and-materials.md       # 13 种笔刷工具、参数表、内置预设、材质纸纹与调色盘混色指南
│   ├── sai-workflows.md               # 日系赛璐璐、厚涂风景、矢量勾线/线稿提取与 .sai2 精修流程
│   ├── anatomy-and-poses.md           # 蒸馏后的人体解剖、线宽标尺、38 视角透视、动态动作与衣褶规范
│   ├── hands-and-grips.md             # 蒸馏后的手部结构、拱形指节、5 类持物范式与勾手避坑清单
│   └── lineart-atlas-index.json       # 紧凑分类元数据与 38 视角编号映射（不含任何原始图库）
└── scripts/
    ├── pose_blueprint.py              # 零外部依赖的参数化人体/手部辅助线生成器（直出 sumi apply_commands）
    └── lineart_ref.py                 # 可选本地参考图检索与 Zhang-Suen 单中心线 OpenCV 矢量化脚本
```

## 前置条件：安装 `sumi`

1. 前往 [congyuemao/sumi Releases](https://github.com/congyuemao/sumi/releases) 下载最新版 `sumi-<version>-windows-x64.zip`（需 64 位 Windows 10 或 11）。
2. 解压到固定目录，例如 `C:\Users\<你的用户名>\AppData\Local\Programs\sumi\`。
3. 在你的 MCP 客户端中注册 `sumi-mcp.exe`：

### Antigravity（`~/.gemini/config/mcp_config.json`）/ Claude Desktop / `.mcp.json`

**独立模式（推荐默认，无需打开 `sumi.exe` 窗口即可随时连接）：**

```json
{
  "mcpServers": {
    "sumi": {
      "command": "C:\\Users\\<你的用户名>\\AppData\\Local\\Programs\\sumi\\sumi-mcp.exe",
      "args": []
    }
  }
}
```

**实时附着模式（可在 `sumi.exe` 窗口里实时观看 AI 逐笔作画）：**

1. 启动 `sumi.exe`，勾选菜单栏 **其他 → 允许 AI 连接（MCP）**（`Others → Allow AI Connections (MCP)`）。
2. 将上方 `args` 改为 `["--attach"]`（注意：若无监听窗口，`--attach` 会直接报错退出，不会回退到独立模式）。

### Codex（`~/.codex/config.toml`）

```toml
[mcp_servers.sumi]
command = 'C:\Users\<你的用户名>\AppData\Local\Programs\sumi\sumi-mcp.exe'
args = [] # 如需实时附着改为 ["--attach"]
```

## 安装本 Skill

将本仓库克隆或复制到对应客户端的 skills 目录并命名为 `sai-painting`：

- **Antigravity（全局）**：`~/.gemini/config/skills/sai-painting/`
- **Antigravity（项目级）**：`<你的项目>/.agents/skills/sai-painting/`
- **Claude Code / Codex**：`~/.claude/skills/sai-painting/` 或 `~/.codex/skills/sai-painting/`

## 辅助脚本用法

```bash
# 查看内置的 8 种全身动作与 4 种手势骨架
python scripts/pose_blueprint.py --list

# 生成俯视/仰视/平视人体草稿（直接输出可传给 sumi apply_commands 的 JSON）
python scripts/pose_blueprint.py --pose punch_foreshortened --width 1200 --height 1600 --camera low --layer 2

# 在指定区域生成手部辅助线（支持 --flip 左右手镜像）
python scripts/pose_blueprint.py --pose hand_open --width 1200 --height 1200 --box 700,600,1050,950 --layer 2

# 将任意干净线稿提取为带压感的单中心线矢量 pen_path（需 opencv-python 与 numpy）
python scripts/lineart_ref.py vectorize path/to/lineart.jpg --width 1200 --height 1600 --layer 3 --mode pen
```

## 致谢与协议

- 绘画引擎与 MCP 服务器由开源项目 [`congyuemao/sumi`](https://github.com/congyuemao/sumi) 提供。
- 本仓库仅包含文本规范、结构化元数据与脚本代码，不含任何原始参考图片。
- 采用 MIT 协议开源，详见 [LICENSE](LICENSE)。
