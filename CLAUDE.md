# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

daplug is a Claude Code plugin that provides AI-assisted development workflows with multi-model prompt execution. It enables running prompts across Claude, OpenAI Codex, Google Gemini, Z.AI, Synthetic, and local models (Qwen, Devstral) with optional git worktree isolation and iterative verification loops.

## Architecture

### Plugin Structure

```
daplug/
├── .claude-plugin/plugin.json    # Plugin metadata (name, version)
├── commands/                     # User-invocable slash commands (*.md)
├── agents/                       # Background agent definitions (*.md)
├── skills/                       # Reusable skill modules
│   ├── <skill-name>/SKILL.md    # Skill definition
│   └── <skill-name>/scripts/    # Python helper scripts
├── hooks/                        # Event hooks (*.json)
└── mcp/                          # MCP server configs
```

### Key Components

**Commands** (`commands/*.md`): Markdown files that define slash commands. Each has YAML frontmatter (name, description, argument-hint) followed by execution instructions.

**Skills** (`skills/*/SKILL.md`): Reusable modules with their own tool permissions. Key skills:
- `prompt-executor`: Core execution engine (`scripts/executor.py`) - handles prompt resolution, worktree creation, CLI launching, and verification loops
- `config-reader`: Reads `<daplug_config>` blocks from CLAUDE.md files (`scripts/config.py`)
- `prompt-manager`: CRUD operations for prompt files (`scripts/manager.py`)
- `prompt-finder`: Locates prompts by number or keyword
- `handoff`: Provider-neutral session handoff checkpoints and Git drift validation (`scripts/handoff.py`)
- `worktree`: Git worktree management for isolated development

**Agents** (`agents/*.md`): Background agent definitions for specific tasks (infra-troubleshooter, k8s-cicd-troubleshooter, build optimizers, log watcher).

### Configuration System

Settings are stored in `<daplug_config>` XML blocks within CLAUDE.md files:

```markdown
<daplug_config>
preferred_agent: codex
worktree_dir: .worktrees/
llms_txt_dir: /path/to/llms_txt
ai_usage_awareness: enabled
cli_logs_dir: ~/.claude/cli-logs/
agy_print_timeout: 60m
agy_inactivity_timeout:
</daplug_config>
```

Priority: project `./CLAUDE.md` → user `~/.claude/CLAUDE.md`

### Prompt Execution Flow

1. User runs `/run-prompt 123 --model codex --worktree`
2. `executor.py` resolves prompt from `prompts/` directory
3. If `--worktree`: Creates isolated git worktree at configured location
4. Launches CLI (codex/agy/gemini/zai) with prompt content
5. If `--loop`: Re-runs until completion marker found or max iterations reached
6. Logs output to `~/.claude/cli-logs/`

## Development Commands

### Testing Skills

```bash
# Test prompt-manager
PLUGIN_ROOT=$(pwd)
python3 $PLUGIN_ROOT/skills/prompt-manager/scripts/manager.py info --json
python3 $PLUGIN_ROOT/skills/prompt-manager/scripts/manager.py list

# Test config-reader
python3 $PLUGIN_ROOT/skills/config-reader/scripts/config.py status

# Test executor (info only, no --run)
python3 $PLUGIN_ROOT/skills/prompt-executor/scripts/executor.py 001 --model codex
```

### Running Tests

```bash
# Config reader tests
cd skills/config-reader && python3 -m pytest tests/ -v
```

### Local Development

```bash
# Symlink for local development (from repo root)
ln -s $(pwd) ~/.claude/plugins/daplug

# Or install from marketplace
claude plugin marketplace add cruzanstx/daplug
claude plugin install daplug@cruzanstx
```

## Important Patterns

### Getting Plugin Install Path

Commands that reference internal files must read from Claude's manifest:

```bash
PLUGIN_ROOT=$(jq -r '.plugins."daplug@cruzanstx"[0].installPath' ~/.claude/plugins/installed_plugins.json)
EXECUTOR="$PLUGIN_ROOT/skills/prompt-executor/scripts/executor.py"
```

**Note**: `${CLAUDE_PLUGIN_ROOT}` doesn't work in command markdown files due to [bug #9354](https://github.com/anthropics/claude-code/issues/9354).

### Prompt Input to CLI

For codex-based CLIs, use stdin to avoid shell escaping issues:

```python
# Codex-style: use '-' to read from stdin
process = subprocess.Popen(["codex", "exec", "--approve-for-me", "-"], stdin=subprocess.PIPE, ...)
process.stdin.write(content)

# Antigravity/Gemini-style: pass as argument
subprocess.Popen(["agy", "--model", "Gemini 3.8 Flash (High)", "--dangerously-skip-permissions", "--print", content], ...)
subprocess.Popen(["gemini", "-y", "-p", content], ...)  # legacy fallback
```

### Verification Loop Protocol

When `--loop` is used, prompts are wrapped with completion markers:

```xml
<verification>VERIFICATION_COMPLETE</verification>  <!-- Success -->
<verification>NEEDS_RETRY: [reason]</verification>  <!-- Continue loop -->
```

Loop state persisted in `~/.claude/loop-state/{prompt-number}.json`

### Sandbox Auth & CLI-Scoped Binds

`build_bwrap_args` in `sandbox.py` binds only the minimum host credentials each CLI needs:
- Claude: `~/.claude/.credentials.json` + `~/.claude.json` (read-only); rest of `~/.claude` excluded
- Antigravity (agy): `~/.gemini/antigravity-cli/antigravity-oauth-token` (read-only on a tmpfs so conversations/databases stay outside); `agy models` preflight verifies the token
- Other CLIs: env-keyed credentials via `--setenv`; no host credential files

Writable tool-state binds are CLI-scoped via `_BIND_CLI_OWNERS` in `sandbox.py`: `opencode_state`/`opencode_cache`/`opencode_config` are only bound for `opencode` children. `workspace` and `tool_caches` apply to all CLIs.

### Prompt File Naming

Pattern: `NNN-descriptive-name.md` (e.g., `042-add-user-auth.md`)
- `NNN` = Zero-padded number (001-999)
- `descriptive-name` = Kebab-case, max 5 words

Location: `{git_root}/prompts/` (active) and `{git_root}/prompts/completed/` (archived)

## Model Shorthand Reference

<!-- BEGIN GENERATED: model-shorthand-table -->
| Shorthand | CLI | Actual Model |
|-----------|-----|--------------|
| `claude` | subagent | Claude Code Task subagent (configured in Claude Code) |
| `cc-sonnet` | claude | claude-sonnet-5-6 (Claude Sonnet 5.6) |
| `cc-opus` | claude | opus (currently Claude Opus 5.5; floating Claude Code alias) |
| `opus56` | claude | claude-opus-5-6 (Claude Opus 5.6) |
| `sonnet56` | claude | claude-sonnet-5-6 (Claude Sonnet 5.6) |
| `fable` | claude | fable (currently Claude Fable 5.2; floating Claude Code alias) |
| `fable52` | claude | claude-fable-5-2 (Fable 5.2 explicit pin, 1M context, 128K max output) |
| `fable51` | claude | claude-fable-5-1 (Fable 5.1 explicit pin, 1M context, 128K max output) |
| `codex` | codex | gpt-5.6-terra |
| `codex-spark` | codex | gpt-5.3-codex-spark (low latency) |
| `codex-high` | codex | gpt-5.6-terra (high reasoning) |
| `codex-xhigh` | codex | gpt-5.6-terra (xhigh reasoning) |
| `sol` | codex | gpt-6.2-sol |
| `terra` | codex | gpt-5.6-terra |
| `luna` | codex | gpt-6-luna |
| `astra` | codex | gpt-6.3-astra |
| `gpt54` | codex | gpt-5.4 |
| `gpt54-high` | codex | gpt-5.4 (high reasoning) |
| `gpt54-xhigh` | codex | gpt-5.4 (xhigh reasoning) |
| `gpt55` | codex | gpt-5.5 |
| `gpt55-high` | codex | gpt-5.5 (high reasoning) |
| `gpt55-xhigh` | codex | gpt-5.5 (xhigh reasoning) |
| `gpt52` | codex | gpt-5.2 |
| `gpt52-high` | codex | gpt-5.2 (high reasoning) |
| `gpt52-xhigh` | codex | gpt-5.2 (xhigh reasoning) |
| `gemini` | agy/gemini | gemini-3.8-flash (High reasoning) |
| `gemini-high` | agy/gemini | gemini-2.5-pro |
| `gemini-xhigh` | agy/gemini | gemini-3-pro-preview |
| `gemini25pro` | agy/gemini | gemini-2.5-pro |
| `gemini25flash` | agy/gemini | gemini-2.5-flash |
| `gemini25lite` | agy/gemini | gemini-2.5-flash-lite |
| `gemini3flash` | agy/gemini | gemini-3-flash-preview |
| `gemini3pro` | agy/gemini | gemini-3-pro-preview |
| `gemini31pro` | agy/gemini | gemini-3.1-pro-preview (if available) |
| `gemini37` | agy/gemini | gemini-3.8-flash (High reasoning) |
| `gemini37-high` | agy/gemini | gemini-3.8-flash (High reasoning) |
| `gemini37-medium` | agy/gemini | gemini-3.8-flash (Medium reasoning) |
| `gemini37-low` | agy/gemini | gemini-3.8-flash (Low reasoning) |
| `argon` | agy | gemini-4-argon-high |
| `argon-high` | agy | gemini-4-argon-high |
| `argon-medium` | agy | gemini-4-argon-medium |
| `argon-low` | agy | gemini-4-argon-low |
| `carbon` | agy | gemini-4-carbon-high |
| `carbon-high` | agy | gemini-4-carbon-high |
| `carbon-medium` | agy | gemini-4-carbon-medium |
| `carbon-low` | agy | gemini-4-carbon-low |
| `hydrogen` | agy | gemini-4-hydrogen-high |
| `hydrogen-xhigh` | agy | gemini-4-hydrogen-xhigh |
| `hydrogen-high` | agy | gemini-4-hydrogen-high |
| `hydrogen-medium` | agy | gemini-4-hydrogen-medium |
| `hydrogen-low` | agy | gemini-4-hydrogen-low |
| `neon` | agy | gemini-4-neon-high |
| `neon-xhigh` | agy | gemini-4-neon-xhigh |
| `neon-high` | agy | gemini-4-neon-high |
| `neon-medium` | agy | gemini-4-neon-medium |
| `neon-low` | agy | gemini-4-neon-low |
| `agy` | agy/gemini | gemini-3.8-flash (High reasoning) |
| `zai` | codex | GLM-4.7 via Z.AI (may have issues) |
| `glm5` | opencode | GLM-5.3 via OpenCode (latest GLM 5.x, 1M context) |
| `glm52` | opencode | GLM-5.2 via OpenCode (explicit pin, 1M context) |
| `glm53` | opencode | GLM-5.3 via OpenCode (explicit pin, 1M context) |
| `flash` | opencode | GLM-5.3-Flash via OpenCode (multimodal vision, 1M context, 3x Coding Plan quota vs GLM-5.3) |
| `glm53-flash` | opencode | GLM-5.3-Flash via OpenCode (versioned alias of flash; multimodal vision, 1M context, 3x quota vs GLM-5.3) |
| `kimi` | opencode | Kimi K2.5 via OpenCode |
| `synthetic` | opencode | Synthetic floating alias `syn:large:text` — binding is server-side and can change without a daplug release. Re-verify with the probe in scripts/models.json docs (chat-completion response `model` field).  |
| `syn-flash` | opencode | Synthetic floating alias `syn:small:text` — currently GLM-4.7-Flash (verified 2026-09-29). Synthetic floating alias — binding is server-side and can change without a daplug release. Re-verify with the probe in scripts/models.json docs (chat-completion response `model` field).  |
| `syn-kimi` | opencode | Synthetic floating alias `syn:large:vision` — currently Kimi-K3.1-Pro (premium). Synthetic floating alias — binding is server-side and can change without a daplug release. Re-verify with the probe in scripts/models.json docs (chat-completion response `model` field).  |
| `syn-qwen` | opencode | Synthetic floating alias `syn:small:vision` — currently Inkling-2-Mini (legacy name; use `syn-qwen38` for Qwen). Synthetic floating alias — binding is server-side and can change without a daplug release. Re-verify with the probe in scripts/models.json docs (chat-completion response `model` field).  |
| `syn-qwen38` | opencode | Qwen3.8-27B via Synthetic (`hf:Qwen/Qwen3.8-27B`, vision, 256k context, 64k max output) |
| `syn-inkling` | opencode | Inkling-2-Mini via Synthetic (`hf:thinkingmachines/Inkling-2-Mini`, vision, 1000k context, 64k max output) |
| `synthetic-fast` | opencode | syn:large:text via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-flash-fast` | opencode | syn:small:text via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-kimi-fast` | opencode | syn:large:vision via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-qwen-fast` | opencode | syn:small:vision via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-qwen38-fast` | opencode | hf:Qwen/Qwen3.8-27B via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-inkling-fast` | opencode | hf:thinkingmachines/Inkling-2-Mini via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-large-text` | opencode | Synthetic floating `syn:large:text` |
| `syn-small-text` | opencode | Synthetic floating `syn:small:text` |
| `syn-large-vision` | opencode | Synthetic floating `syn:large:vision` |
| `syn-small-vision` | opencode | Synthetic floating `syn:small:vision` |
| `syn-large-text-fast` | opencode | Synthetic floating `fast:syn:large:text` (2× quota) |
| `syn-small-text-fast` | opencode | Synthetic floating `fast:syn:small:text` (2× quota) |
| `syn-large-vision-fast` | opencode | Synthetic floating `fast:syn:large:vision` (2× quota) |
| `syn-small-vision-fast` | opencode | Synthetic floating `fast:syn:small:vision` (2× quota) |
| `syn-ergo-fast` | opencode | hf:Amazon-FMR/Ergo via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-glm53-fast` | opencode | hf:zai-org/GLM-5.3 via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-glm53-flash-fast` | opencode | hf:zai-org/GLM-5.3-Flash via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-ds41-flash-fast` | opencode | hf:deepseek-ai/DeepSeek-V4.1-Flash-1214 via Synthetic Fast (2× quota, eligible plans only); provider-default reasoning |
| `syn-ergo` | opencode | Amazon Ergo via Synthetic (`hf:Amazon-FMR/Ergo`, beta, text-only, 512k context, 64k max output) |
| `syn-glm53` | opencode | GLM-5.3 via Synthetic (`hf:zai-org/GLM-5.3`, beta, text-only, 512k context, 64k max output) |
| `syn-glm53-flash` | opencode | GLM-5.3-Flash via Synthetic (`hf:zai-org/GLM-5.3-Flash`, beta, vision, low-cost) |
| `syn-ds41-flash` | opencode | DeepSeek V4.1 Flash 1214 via Synthetic (`hf:deepseek-ai/DeepSeek-V4.1-Flash-1214`, vision, 512k context, 64k max output) |
| `deepseek` | opencode | DeepSeek V4.1 Flash 1214 via Synthetic (everyday alias of syn-ds41-flash; `hf:deepseek-ai/DeepSeek-V4.1-Flash-1214`, vision, 512k context, 64k max output) |
| `opencode` | opencode | GLM-4.7 via OpenCode (recommended; JSON output) |
| `local` | opencode | qwen3.6-35b-a3b via LMStudio (opencode default, --cli codex for legacy) |
| `qwen` | opencode | qwen3.6-35b-a3b via LMStudio (opencode default, --cli codex for legacy) |
| `devstral` | opencode | devstral-small-2-2512 via LMStudio (opencode default, --cli codex for legacy) |
| `glm-local` | opencode | glm-4.7-flash via LMStudio (local Z.AI model) |
| `qwen-small` | opencode | qwen3-4b-2507 via LMStudio (small/fast, haiku-tier) |
| `qwen36` | opencode | qwen3.6-35b-a3b via LMStudio |
| `qwen36-27b` | opencode | qwen3.6-27b via LMStudio |

Google shorthands prefer Antigravity CLI (`agy`) when it is installed and healthy. The legacy `gemini` CLI remains supported as fallback and for explicit `--cli gemini` runs.

**GLM 5.x long-context note:** Z.AI Coding Plan uses endpoint `https://api.z.ai/api/coding/paas/v4` with raw model IDs `glm-5.3` (latest; `glm5`/`glm53`) and `glm-5.2` (`glm52` pin), each with a 1M context window. OpenCode model refs use `zai/glm-5.3` / `zai/glm-5.2` — GLM-5.3 is newer than the models.dev catalog, so it must be declared in the `zai` provider block of `~/.config/opencode/opencode.json`. Claude Code env vars use `glm-5.3[1m]` for `ANTHROPIC_DEFAULT_SONNET_MODEL` and `ANTHROPIC_DEFAULT_OPUS_MODEL`, plus `CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000`. daplug does not set context-window flags for OpenCode; the Coding Plan endpoint activates the 1M window.

**Synthetic note:** Synthetic shorthands use OpenCode provider refs such as `synthetic/syn:large:text` and require `SYNTHETIC_API_KEY`. OpenAI-compatible base URL: `https://api.synthetic.new/openai/v1`; Anthropic-compatible base URL: `https://api.synthetic.new/anthropic`; quota endpoint: `GET https://api.synthetic.new/v2/quotas` returns `subscription.requests`, `subscription.limit`, and `subscription.renewsAt` without counting against quota. `syn:*` refs are **floating aliases**: Synthetic re-points them at newer upstream models without renaming, so the served model can change without a daplug release — verify the current binding from the `model` field of a chat-completion response, and prefer the explicit `hf:...` shorthands (e.g. `syn-ds41-flash`, `syn-ergo`, `syn-glm53-flash`) where model identity matters. Minimal `opencode.json` provider example: `{"provider":{"synthetic":{"npm":"@ai-sdk/openai-compatible","options":{"baseURL":"https://api.synthetic.new/openai/v1","apiKey":"{env:SYNTHETIC_API_KEY}"},"models":{"syn:large:text":{"name":"Synthetic (floating alias — currently DeepSeek V4.1 Flash)"}}}}}`.

**OpenCode (opencode) note:** daplug runs OpenCode with `--format json` for clean, parseable logs (no PTY). To avoid interactive permission prompts in headless runs, configure `~/.config/opencode/opencode.json`.
<!-- END GENERATED: model-shorthand-table -->
## Managing Models

Model definitions live in `scripts/models.json`. Adding, removing, or modifying a model should require editing that file, then regenerating derived documentation.

### Using the Management Script

```bash
# List all current models
python3 scripts/manage-models.py list

# Regenerate markdown sections from scripts/models.json
python3 scripts/manage-models.py generate

# CI verifier: exits non-zero if generate would change files
python3 scripts/manage-models.py check

# Add a new model interactively, then regenerate docs
python3 scripts/manage-models.py add
```

### Generated Locations

<!-- BEGIN GENERATED: generated-model-locations -->
| # | File | Generated Region |
|---|------|------------------|
| 1 | `scripts/models.json` | Runtime model registry source of truth |
| 2 | `skills/prompt-executor/scripts/executor.py` | Runtime maps and `--model` argparse choices derived from registry |
| 3 | `skills/prompt-executor/SKILL.md` | `--model` options list |
| 4 | `skills/prompt-executor/references/model-reference.md` | Model Reference table |
| 5 | `commands/run-prompt.md` | `--model` argument description |
| 6 | `references/prompts-preferred-agent-options.md` | preferred_agent options list (for `commands/prompts.md`) |
| 7 | `references/create-prompt-available-models.md` | `<available_models>` section (for `commands/create-prompt.md`) |
| 8 | `commands/create-prompt.md` | Recommendation logic table |
| 9 | `references/create-prompt-next-step-scenarios.md` | Model selection menus (3 generated regions, for `commands/create-prompt.md`) |
| 10 | `references/create-llms-txt-available-models.md` | `<available_models>` section (for `commands/create-llms-txt.md`) |
| 11 | `commands/create-llms-txt.md` | Recommendation logic table |
| 12 | `commands/create-llms-txt.md` | Model selection menu |
| 13 | `README.md` | Model Tiers section |
| 14 | `CLAUDE.md` | Model Shorthand Reference table and generated-location map |
<!-- END GENERATED: generated-model-locations -->

Generated regions are bounded by HTML comments like `<!-- BEGIN GENERATED: model-shorthand-table -->` and `<!-- END GENERATED: model-shorthand-table -->`. Hand-written prose around those markers is preserved.

Large generated regions live in `references/` (and `skills/prompt-executor/references/`) so command and skill bodies stay under Antigravity's 24000-byte skill limit; `scripts/tests/test_agy_compat.py` enforces the limit.

### Verification

After adding a model, verify it works:

```bash
# Check model appears in help
python3 skills/prompt-executor/scripts/executor.py --help | grep model-name

# Test command generation
python3 skills/prompt-executor/scripts/executor.py 009 --model model-name
```

## Releasing

The Claude Code plugin system resolves versions from **git tags**, not from `plugin.json` alone. Every version bump must have a corresponding git tag or `claude plugin update` won't see it.

### Release Checklist

1. Bump version in `.claude-plugin/plugin.json`
2. Commit the change
3. Create a matching git tag: `git tag v<version>`
4. Push both: `git push origin main && git push origin v<version>`
5. Create the GitHub release: `gh release create v<version> --title "v<version>" --notes "..."`

### Quick Release

```bash
# After committing the version bump:
VERSION=$(jq -r .version .claude-plugin/plugin.json)
git tag "v$VERSION"
git push origin main "v$VERSION"
gh release create "v$VERSION" --title "v$VERSION" --generate-notes
```

### Common Mistake

If you bump `plugin.json` and push without tagging, `claude plugin update` will report the **old** version as latest. Fix by tagging the commit retroactively:

```bash
git tag v<version> <commit-sha>
git push origin v<version>
```
