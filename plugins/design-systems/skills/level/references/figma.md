# Figma path: gathering the same evidence from a Figma file

Use this when the user gives a Figma design URL, or when the repo's Code Connect files point at a Figma library and the Figma MCP server is connected. It replaces the scanner for the design-side checks (1–4, the design half of 5b and 6, 7 in the file, 8a–b for the library). The rubric and the report are the same.

**Status:** written from the Figma MCP tool definitions; not yet run against a real file. Treat the first runs as a test and note anything the tools returned differently.

## Before you start

- You need the Figma MCP server (the `figma` plugin, or the remote server at `mcp.figma.com`) and a design URL: `figma.com/design/<fileKey>/<name>?node-id=<a-b>`. For a branch URL, the branch key is the file key. Node ids come from the URL with `-` changed to `:`.
- Call `create_session` once with the file key and a one-line description ("score this file's design system on the levels rubric; read only"), then pass the returned `sessionId` to every call below.
- **Read only.** This skill never calls `use_figma`, `add_code_connect_map`, `send_code_connect_mappings` or any tool that writes to the file.
- Each tool reads one node or one search at a time. Sample, don't crawl: the cover page, one screens page, the library page, and three or four components are enough to score. Say in the report what you sampled.

## Which tool answers which check

| Check | Call | What to look for |
|---|---|---|
| 1 Reference | `get_metadata` (no `nodeId`) for the page list, then `get_metadata` on a page named Cover, Foundations, Brand or Guidelines | Logo, color swatches with values, type specimens on a page people would cite |
| 2 Designed | `get_metadata` on the screens page(s) | Top-level frames named as screens (Home, Sign in, Settings…), more than one, in the guide's style. `get_screenshot` of one frame if you need to see it |
| 3a, 3b Defined | `get_variable_defs` on a screen frame and on a component; `search_design_system` with `{"entity":"variable","query":"text"}`, `"surface"`, `"spacing"`, `"radius"`; and `{"entity":"style","query":"body"}` | Variables exist for color, type, spacing, radius. Semantic names (`text/muted`, `surface/raised`) that alias a primitive (`gray/500`) |
| 3c No stray values | `get_variable_defs` on two or three real screens | Values on the screen resolve to variables. A screen whose definitions are mostly raw hex or numbers fails 3c. Screenshots hide this: they resolve variables, so read definitions, not pictures |
| 4a, 4b Componentized | `get_libraries` (subscribed libraries); `search_design_system` with `{"entity":"component","query":"button"}`, `"input"`, `"card"`, `"navigation"` | A library with the core components; component sets with variant properties for state (default, hover, pressed, disabled, loading, error) and size |
| 4c Screens from components | `get_metadata` on a screen | Instance nodes of library components rather than plain frames and detached groups |
| 5b Coded matches designed | `get_code_connect_map` on a component node; compare its variant properties with the coded props from the repo | Mapped components, and variant names that match prop values |
| 6a, 6b Synced | `get_variable_defs` (do variables carry code syntax?); `get_code_connect_map` on the library's main components; `search_design_system` results show Code Connect info unless `disableCodeConnect` is set | Code syntax set on variables; Code Connect on most core components; the code side named as source (or the file says it is) |
| 6c Drift | Compare `get_variable_defs` output with the repo's token file (names and values) | List matches, different values, and names missing on either side. If you ran this comparison, say so: it is evidence that a drift check *can* run, not that one does. 6c needs a check that runs without you |
| 7 Documented | `get_metadata` on a component set, then read its description; look for documentation frames beside components | Usage, when not to use, states, do and don't examples, on each component in use |
| 8a, 8b Governed | `get_libraries` (library name, description, source) | An owner or team named; publish notes. Version history isn't exposed by these tools: mark 8b unknown unless the file or the repo shows release notes |
| 9 Agent-ready | The repo's rules files, plus whether variables have code syntax and components have Code Connect | Agents reach Figma through this same MCP. Code Connect and code syntax are what let them map design to the real components |
| 10 Measured | Not available through the MCP | Library analytics live in Figma's UI. Mark unknown unless the user shares them |

## Codebase and Figma together

When both are available, score once, with both sides as evidence. The strongest combined signals:

- Code Connect files in the repo (`*.figma.tsx`) and `get_code_connect_map` returning the same components: 5b and 6b.
- Variable names in Figma that match token names in code, with code syntax set: 6b; a value-by-value comparison you can repeat: the start of 6c.
- A component in code with no Figma counterpart, or the reverse, is a 5b gap worth naming in the report.

## Choosing this form (why not a plugin)

Three ways to score a Figma file were compared:

1. **A Figma plugin** (runs inside Figma, reads the whole document through the Plugin API). Best coverage: it can count every unbound fill and detached instance. But it is a separate codebase in a different runtime, it needs a store listing to share, and it can't read the repo, so it can't score levels 5–9.
2. **The Figma MCP on its own** (an agent calls the tools ad hoc). No build, but nothing tells the agent what to look for or how to score, so two runs give two answers.
3. **This skill reading the file through the Figma MCP.** One rubric and one report for code and design; works in any client that has the Figma MCP; read only; levels 5–9 come from the repo in the same run.

This skill uses option 3. A Figma plugin is the next step only if sampling proves too coarse for 3c and 4c on large files (it would count unbound values across every page). That would be its own plugin and needs a store-listing decision.
