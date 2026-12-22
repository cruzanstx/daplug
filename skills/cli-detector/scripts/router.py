"""
Model routing based on CLI detection cache.

Responsibilities:
- Load and validate the CLI cache
- Resolve model shorthand to actual CLI + model
- Provide fallback chain when preferred CLI unavailable
- Handle local model routing (LM Studio / Ollama / vLLM)
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, cast

from cache import default_cache_path, load_cache_file


class ModelNotAvailable(RuntimeError):
    """Raised when no installed CLI can satisfy a model request."""


@dataclass(frozen=True)
class _ModelRequest:
    shorthand: str
    family: str  # "openai" | "anthropic" | "google" | "zai" | "local"
    model_id: Optional[str] = None
    reasoning_effort: Optional[str] = None  # "high" | "xhigh"
    capabilities: Optional[list[str]] = None
    force_cli: Optional[str] = None
    strict_cli: bool = False
    local_hint: Optional[str] = None
    codex_profile: Optional[str] = None


_SHORTHAND: dict[str, _ModelRequest] = {
    # OpenAI (Codex CLI)
    "codex": _ModelRequest("codex", family="openai", model_id="openai:gpt-5.6-terra"),
    "codex-spark": _ModelRequest(
        "codex-spark",
        family="openai",
        model_id="openai:gpt-5.3-codex-spark",
    ),
    "codex-high": _ModelRequest(
        "codex-high",
        family="openai",
        model_id="openai:gpt-5.6-terra",
        reasoning_effort="high",
    ),
    "codex-xhigh": _ModelRequest(
        "codex-xhigh",
        family="openai",
        model_id="openai:gpt-5.6-terra",
        reasoning_effort="xhigh",
    ),
    "sol": _ModelRequest("sol", family="openai", model_id="openai:gpt-6.2-sol"),
    "terra": _ModelRequest("terra", family="openai", model_id="openai:gpt-5.6-terra"),
    "luna": _ModelRequest("luna", family="openai", model_id="openai:gpt-6-luna"),
    "astra": _ModelRequest("astra", family="openai", model_id="openai:gpt-6.3-astra"),
    "gpt54": _ModelRequest("gpt54", family="openai", model_id="openai:gpt-5.4"),
    "gpt54-high": _ModelRequest(
        "gpt54-high",
        family="openai",
        model_id="openai:gpt-5.4",
        reasoning_effort="high",
    ),
    "gpt54-xhigh": _ModelRequest(
        "gpt54-xhigh",
        family="openai",
        model_id="openai:gpt-5.4",
        reasoning_effort="xhigh",
    ),
    "gpt55": _ModelRequest("gpt55", family="openai", model_id="openai:gpt-5.5"),
    "gpt55-high": _ModelRequest(
        "gpt55-high",
        family="openai",
        model_id="openai:gpt-5.5",
        reasoning_effort="high",
    ),
    "gpt55-xhigh": _ModelRequest(
        "gpt55-xhigh",
        family="openai",
        model_id="openai:gpt-5.5",
        reasoning_effort="xhigh",
    ),
    "gpt52": _ModelRequest("gpt52", family="openai", model_id="openai:gpt-5.2"),
    "gpt52-high": _ModelRequest(
        "gpt52-high",
        family="openai",
        model_id="openai:gpt-5.2",
        reasoning_effort="high",
    ),
    "gpt52-xhigh": _ModelRequest(
        "gpt52-xhigh",
        family="openai",
        model_id="openai:gpt-5.2",
        reasoning_effort="xhigh",
    ),
    # Google (Antigravity CLI preferred; Gemini CLI retained as legacy fallback)
    # Keep preview shorthands for backwards compatibility; availability depends on user auth/plan.
    # Bare `gemini` defaults to Gemini 3.8 Flash (High) through Antigravity.
    "gemini": _ModelRequest("gemini", family="google", model_id="google:gemini-3.8-flash"),
    "gemini-high": _ModelRequest("gemini-high", family="google", model_id="google:gemini-2.5-pro"),
    "gemini-xhigh": _ModelRequest("gemini-xhigh", family="google", model_id="google:gemini-3-pro-preview"),
    "gemini25pro": _ModelRequest("gemini25pro", family="google", model_id="google:gemini-2.5-pro"),
    "gemini25flash": _ModelRequest("gemini25flash", family="google", model_id="google:gemini-2.5-flash"),
    "gemini25lite": _ModelRequest("gemini25lite", family="google", model_id="google:gemini-2.5-flash-lite"),
    "gemini3flash": _ModelRequest("gemini3flash", family="google", model_id="google:gemini-3-flash-preview"),
    "gemini3pro": _ModelRequest("gemini3pro", family="google", model_id="google:gemini-3-pro-preview"),
    # Gemini 3.1 Pro Preview is account-gated; keep it as an explicit opt-in shorthand.
    "gemini31pro": _ModelRequest("gemini31pro", family="google", model_id="google:gemini-3.1-pro-preview"),
    # Gemini 3.8 Flash — newest Flash tier with reasoning tiers in the agy display name.
    "gemini37": _ModelRequest("gemini37", family="google", model_id="google:gemini-3.8-flash"),
    "gemini37-high": _ModelRequest("gemini37-high", family="google", model_id="google:gemini-3.8-flash"),
    "gemini37-medium": _ModelRequest("gemini37-medium", family="google", model_id="google:gemini-3.8-flash"),
    "gemini37-low": _ModelRequest("gemini37-low", family="google", model_id="google:gemini-3.8-flash"),
    # Bare `agy` shorthand: identical to `gemini`/`gemini37` (Antigravity default).
    "agy": _ModelRequest("agy", family="google", model_id="google:gemini-3.8-flash"),
    # Argon is verified only on Antigravity; do not invent legacy CLI fallbacks.
    "argon": _ModelRequest("argon", family="google", model_id="google:gemini-4-argon-high", force_cli="agy", strict_cli=True),
    "argon-high": _ModelRequest("argon-high", family="google", model_id="google:gemini-4-argon-high", force_cli="agy", strict_cli=True),
    "argon-medium": _ModelRequest("argon-medium", family="google", model_id="google:gemini-4-argon-medium", force_cli="agy", strict_cli=True),
    "argon-low": _ModelRequest("argon-low", family="google", model_id="google:gemini-4-argon-low", force_cli="agy", strict_cli=True),
    # Carbon is verified only on Antigravity; do not invent legacy CLI fallbacks.
    "carbon": _ModelRequest("carbon", family="google", model_id="google:gemini-4-carbon-high", force_cli="agy", strict_cli=True),
    "carbon-high": _ModelRequest("carbon-high", family="google", model_id="google:gemini-4-carbon-high", force_cli="agy", strict_cli=True),
    "carbon-medium": _ModelRequest("carbon-medium", family="google", model_id="google:gemini-4-carbon-medium", force_cli="agy", strict_cli=True),
    "carbon-low": _ModelRequest("carbon-low", family="google", model_id="google:gemini-4-carbon-low", force_cli="agy", strict_cli=True),
    # Hydrogen is verified only on Antigravity; do not invent legacy CLI fallbacks.
    "hydrogen": _ModelRequest("hydrogen", family="google", model_id="google:gemini-4-hydrogen-high", force_cli="agy", strict_cli=True),
    "hydrogen-xhigh": _ModelRequest("hydrogen-xhigh", family="google", model_id="google:gemini-4-hydrogen-xhigh", force_cli="agy", strict_cli=True),
    "hydrogen-high": _ModelRequest("hydrogen-high", family="google", model_id="google:gemini-4-hydrogen-high", force_cli="agy", strict_cli=True),
    "hydrogen-medium": _ModelRequest("hydrogen-medium", family="google", model_id="google:gemini-4-hydrogen-medium", force_cli="agy", strict_cli=True),
    "hydrogen-low": _ModelRequest("hydrogen-low", family="google", model_id="google:gemini-4-hydrogen-low", force_cli="agy", strict_cli=True),
    # Neon is verified only on Antigravity; do not invent legacy CLI fallbacks.
    "neon": _ModelRequest("neon", family="google", model_id="google:gemini-4-neon-high", force_cli="agy", strict_cli=True),
    "neon-xhigh": _ModelRequest("neon-xhigh", family="google", model_id="google:gemini-4-neon-xhigh", force_cli="agy", strict_cli=True),
    "neon-high": _ModelRequest("neon-high", family="google", model_id="google:gemini-4-neon-high", force_cli="agy", strict_cli=True),
    "neon-medium": _ModelRequest("neon-medium", family="google", model_id="google:gemini-4-neon-medium", force_cli="agy", strict_cli=True),
    "neon-low": _ModelRequest("neon-low", family="google", model_id="google:gemini-4-neon-low", force_cli="agy", strict_cli=True),
    # Z.AI
    "zai": _ModelRequest("zai", family="zai", model_id="zai:glm-4.7"),
    "glm5": _ModelRequest("glm5", family="zai", model_id="zai:glm-5.3", codex_profile="glm5"),
    "glm52": _ModelRequest("glm52", family="zai", model_id="zai:glm-5.2"),
    "glm53": _ModelRequest("glm53", family="zai", model_id="zai:glm-5.3"),
    # GLM-5.3-Flash: cheap, fast, natively multimodal sibling of GLM-5.3 on
    # the Z.AI Coding Plan (3x quota, 1M context). `glm53-flash` is the
    # versioned alias of `flash`.
    "flash": _ModelRequest(
        "flash",
        family="zai",
        model_id="zai:glm-5.3-flash",
        force_cli="opencode",
        strict_cli=True,
    ),
    "glm53-flash": _ModelRequest(
        "glm53-flash",
        family="zai",
        model_id="zai:glm-5.3-flash",
        force_cli="opencode",
        strict_cli=True,
    ),
    "kimi": _ModelRequest(
        "kimi",
        family="zai",
        model_id="opencode:kimi-k2.5",
        force_cli="opencode",
        strict_cli=True,
    ),
    # Synthetic (native OpenCode provider; models use Synthetic's syn: aliases)
    "synthetic": _ModelRequest(
        "synthetic",
        family="synthetic",
        model_id="synthetic:syn:large:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-flash": _ModelRequest(
        "syn-flash",
        family="synthetic",
        model_id="synthetic:syn:small:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-kimi": _ModelRequest(
        "syn-kimi",
        family="synthetic",
        model_id="synthetic:syn:large:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-qwen": _ModelRequest(
        "syn-qwen",
        family="synthetic",
        model_id="synthetic:syn:small:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-qwen38": _ModelRequest(
        "syn-qwen38",
        family="synthetic",
        model_id="synthetic:hf:Qwen/Qwen3.8-27B",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-inkling": _ModelRequest(
        "syn-inkling",
        family="synthetic",
        model_id="synthetic:hf:thinkingmachines/Inkling-2-Mini",
        force_cli="opencode",
        strict_cli=True,
    ),
    "synthetic-fast": _ModelRequest(
        "synthetic-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:large:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-flash-fast": _ModelRequest(
        "syn-flash-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:small:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-kimi-fast": _ModelRequest(
        "syn-kimi-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:large:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-qwen-fast": _ModelRequest(
        "syn-qwen-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:small:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-qwen38-fast": _ModelRequest(
        "syn-qwen38-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:Qwen/Qwen3.8-27B",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-inkling-fast": _ModelRequest(
        "syn-inkling-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:thinkingmachines/Inkling-2-Mini",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-large-text": _ModelRequest(
        "syn-large-text",
        family="synthetic",
        model_id="synthetic:syn:large:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-small-text": _ModelRequest(
        "syn-small-text",
        family="synthetic",
        model_id="synthetic:syn:small:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-large-vision": _ModelRequest(
        "syn-large-vision",
        family="synthetic",
        model_id="synthetic:syn:large:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-small-vision": _ModelRequest(
        "syn-small-vision",
        family="synthetic",
        model_id="synthetic:syn:small:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-large-text-fast": _ModelRequest(
        "syn-large-text-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:large:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-small-text-fast": _ModelRequest(
        "syn-small-text-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:small:text",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-large-vision-fast": _ModelRequest(
        "syn-large-vision-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:large:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-small-vision-fast": _ModelRequest(
        "syn-small-vision-fast",
        family="synthetic",
        model_id="synthetic:fast:syn:small:vision",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-ergo-fast": _ModelRequest(
        "syn-ergo-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:Amazon-FMR/Ergo",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-glm53-fast": _ModelRequest(
        "syn-glm53-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:zai-org/GLM-5.3",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-glm53-flash-fast": _ModelRequest(
        "syn-glm53-flash-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:zai-org/GLM-5.3-Flash",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-ds41-flash-fast": _ModelRequest(
        "syn-ds41-flash-fast",
        family="synthetic",
        model_id="synthetic:fast:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        force_cli="opencode",
        strict_cli=True,
    ),
    "syn-ergo": _ModelRequest(
        "syn-ergo",
        family="synthetic",
        model_id="synthetic:hf:Amazon-FMR/Ergo",
        force_cli="opencode",
        strict_cli=True,
    ),
    # Synthetic-hosted GLM-5.3 (beta, text-only, 512k context). Distinct from the
    # Z.AI Coding Plan `glm5`/`glm53` shorthands, which route to zai/glm-5.3.
    "syn-glm53": _ModelRequest(
        "syn-glm53",
        family="synthetic",
        model_id="synthetic:hf:zai-org/GLM-5.3",
        force_cli="opencode",
        strict_cli=True,
    ),
    # Synthetic-hosted GLM-5.3-Flash (beta, vision). Distinct from the Z.AI
    # Coding Plan shorthands `flash`/`glm53-flash`, which route to zai/glm-5.3-flash.
    "syn-glm53-flash": _ModelRequest(
        "syn-glm53-flash",
        family="synthetic",
        model_id="synthetic:hf:zai-org/GLM-5.3-Flash",
        force_cli="opencode",
        strict_cli=True,
    ),
    # Synthetic-hosted DeepSeek V4.1 Flash (vision, 512k context, 64k max output).
    # `deepseek` is the everyday alias of `syn-ds41-flash` (identical route).
    "syn-ds41-flash": _ModelRequest(
        "syn-ds41-flash",
        family="synthetic",
        model_id="synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        force_cli="opencode",
        strict_cli=True,
    ),
    "deepseek": _ModelRequest(
        "deepseek",
        family="synthetic",
        model_id="synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        force_cli="opencode",
        strict_cli=True,
    ),
    "opencode": _ModelRequest(
        "opencode",
        family="zai",
        model_id="zai:glm-4.7",
        force_cli="opencode",
        strict_cli=True,
    ),
    # Local models (provider is detected at runtime)
    "local": _ModelRequest(
        "local",
        family="local",
        model_id="lmstudio:qwen3.6-35b-a3b",
        force_cli="opencode",
    ),
    "qwen": _ModelRequest(
        "qwen",
        family="local",
        model_id="lmstudio:qwen3.6-35b-a3b",
        local_hint="qwen",
        force_cli="opencode",
        codex_profile="local",
    ),
    "devstral": _ModelRequest(
        "devstral",
        family="local",
        model_id="lmstudio:devstral-small-2-2512",
        capabilities=["vision"],
        local_hint="devstral",
        force_cli="opencode",
        codex_profile="local-devstral",
    ),
    "glm-local": _ModelRequest(
        "glm-local",
        family="local",
        model_id="lmstudio:glm-4.7-flash",
        force_cli="opencode",
    ),
    "qwen-small": _ModelRequest(
        "qwen-small",
        family="local",
        model_id="lmstudio:qwen3-4b-2507",
        force_cli="opencode",
    ),
    "qwen36": _ModelRequest(
        "qwen36",
        family="local",
        model_id="lmstudio:qwen3.6-35b-a3b",
        force_cli="opencode",
    ),
    "qwen36-27b": _ModelRequest(
        "qwen36-27b",
        family="local",
        model_id="lmstudio:qwen3.6-27b",
        force_cli="opencode",
    ),
    # Claude Code (claude CLI)
    #
    # Notes:
    # - "claude" remains the generic Anthropic family shorthand used by daplug. The executor may still
    #   treat it specially (e.g., subagent path inside Claude Code), but routing should be able to
    #   produce a runnable command when the claude CLI is installed.
    # - "cc-*" shorthands are intended to force Claude Code execution with explicit model selection.
    "claude": _ModelRequest("claude", family="anthropic", model_id="anthropic:claude", force_cli="claude"),
    "cc-sonnet": _ModelRequest(
        "cc-sonnet",
        family="anthropic",
        # Pin the published ID so this shorthand does not depend on the CLI's floating alias.
        model_id="anthropic:claude-sonnet-5-5",
        force_cli="claude",
        strict_cli=True,
    ),
    "cc-opus": _ModelRequest(
        "cc-opus",
        family="anthropic",
        model_id="anthropic:opus",
        force_cli="claude",
        strict_cli=True,
    ),
    "opus56": _ModelRequest(
        "opus56", family="anthropic", model_id="anthropic:claude-opus-5-6",
        force_cli="claude", strict_cli=True,
    ),
    "sonnet56": _ModelRequest(
        "sonnet56", family="anthropic", model_id="anthropic:claude-sonnet-5-6",
        force_cli="claude", strict_cli=True,
    ),
    "fable": _ModelRequest(
        "fable",
        family="anthropic",
        model_id="anthropic:fable",
        force_cli="claude",
        strict_cli=True,
    ),
    # "fable51" is the explicit Fable 5.1 pin (canonical Claude API ID
    # claude-fable-5-1); the floating "fable" alias tracks whatever Claude
    # Code resolves the `fable` alias to.
    "fable51": _ModelRequest(
        "fable51",
        family="anthropic",
        model_id="anthropic:claude-fable-5-1",
        force_cli="claude",
        strict_cli=True,
    ),
    # "fable52" is the explicit Fable 5.2 pin (canonical Claude API ID
    # claude-fable-5-2).
    "fable52": _ModelRequest(
        "fable52",
        family="anthropic",
        model_id="anthropic:claude-fable-5-2",
        force_cli="claude",
        strict_cli=True,
    ),
}

_ALIASES: dict[str, str] = {
    "spark": "codex-spark",
    "gpt-5.6-terra": "terra",
    "gpt5.6-terra": "terra",
    "gpt-6.2-sol": "sol",
    "gpt-6.3-astra": "astra",
    "gpt-6.2-astra": "astra",
    "gpt6.2-sol": "sol",
    "gpt6.3-astra": "astra",
    "gpt6.2-astra": "astra",
    "gpt-6-sol": "sol",
    "gpt-6-luna": "luna",
    "gpt-6-astra": "astra",
    "gpt6-sol": "sol",
    "gpt6-luna": "luna",
    "gpt6-astra": "astra",
    "gpt-5.5": "gpt55",
    "gpt5.5": "gpt55",
    "gpt-5.5-high": "gpt55-high",
    "gpt-5.5-xhigh": "gpt55-xhigh",
    "gpt-5.4": "gpt54",
    "gpt5.4": "gpt54",
    "gpt-5.4-high": "gpt54-high",
    "gpt-5.4-xhigh": "gpt54-xhigh",
    "gpt-5.2": "gpt52",
    "gpt5.2": "gpt52",
    "gpt-5.2-high": "gpt52-high",
    "gpt-5.2-xhigh": "gpt52-xhigh",
    "kimi-k2.5": "kimi",
}

_FALLBACK_CHAINS: dict[str, list[str]] = {
    "anthropic": ["claude", "opencode", "aider"],
    "openai": ["codex", "opencode", "aider"],
    "google": ["agy", "gemini", "opencode", "aider"],
    "zai": ["opencode", "codex"],
    "synthetic": ["opencode"],
    "local": ["opencode", "codex"],
}

_AGY_MODEL_ARGS: dict[str, str] = {
    "google:gemini-3-flash-preview": "Gemini 3.5 Flash (Medium)",
    "google:gemini-3.5-flash": "Gemini 3.5 Flash (Medium)",
    "google:gemini-2.5-flash": "Gemini 3.5 Flash (Medium)",
    "google:gemini-2.5-flash-lite": "Gemini 3.5 Flash (Low)",
    "google:gemini-2.5-pro": "Gemini 3.1 Pro (High)",
    "google:gemini-3-pro-preview": "Gemini 3.1 Pro (High)",
    "google:gemini-3.1-pro-preview": "Gemini 3.1 Pro (High)",
    "google:gemini-3.8-flash": "Gemini 3.8 Flash (High)",
    "gemini": "Gemini 3.8 Flash (High)",
    "agy": "Gemini 3.8 Flash (High)",
    "gemini37": "Gemini 3.8 Flash (High)",
    "gemini37-high": "Gemini 3.8 Flash (High)",
    "gemini37-medium": "Gemini 3.8 Flash (Medium)",
    "gemini37-low": "Gemini 3.8 Flash (Low)",
    "google:gemini-4-argon-high": "Gemini 4 Argon (High)",
    "google:gemini-4-argon-medium": "Gemini 4 Argon (Medium)",
    "google:gemini-4-argon-low": "Gemini 4 Argon (Low)",
    "argon": "Gemini 4 Argon (High)",
    "argon-high": "Gemini 4 Argon (High)",
    "argon-medium": "Gemini 4 Argon (Medium)",
    "argon-low": "Gemini 4 Argon (Low)",
    "google:gemini-4-carbon-high": "Gemini 4 Carbon (High)",
    "google:gemini-4-carbon-medium": "Gemini 4 Carbon (Medium)",
    "google:gemini-4-carbon-low": "Gemini 4 Carbon (Low)",
    "carbon": "Gemini 4 Carbon (High)",
    "carbon-high": "Gemini 4 Carbon (High)",
    "carbon-medium": "Gemini 4 Carbon (Medium)",
    "carbon-low": "Gemini 4 Carbon (Low)",
    "google:gemini-4-hydrogen-xhigh": "Gemini 4 Hydrogen (XHigh)",
    "google:gemini-4-hydrogen-high": "Gemini 4 Hydrogen (High)",
    "google:gemini-4-hydrogen-medium": "Gemini 4 Hydrogen (Medium)",
    "google:gemini-4-hydrogen-low": "Gemini 4 Hydrogen (Low)",
    "hydrogen": "Gemini 4 Hydrogen (High)",
    "hydrogen-xhigh": "Gemini 4 Hydrogen (XHigh)",
    "hydrogen-high": "Gemini 4 Hydrogen (High)",
    "hydrogen-medium": "Gemini 4 Hydrogen (Medium)",
    "hydrogen-low": "Gemini 4 Hydrogen (Low)",
    "google:gemini-4-neon-xhigh": "Gemini 4 Neon (XHigh)",
    "google:gemini-4-neon-high": "Gemini 4 Neon (High)",
    "google:gemini-4-neon-medium": "Gemini 4 Neon (Medium)",
    "google:gemini-4-neon-low": "Gemini 4 Neon (Low)",
    "neon": "Gemini 4 Neon (High)",
    "neon-xhigh": "Gemini 4 Neon (XHigh)",
    "neon-high": "Gemini 4 Neon (High)",
    "neon-medium": "Gemini 4 Neon (Medium)",
    "neon-low": "Gemini 4 Neon (Low)",
}


def _normalize_shorthand(value: str) -> str:
    s = (value or "").strip().lower()
    return _ALIASES.get(s, s)


def _model_provider(model_id: Optional[str]) -> str:
    if not model_id:
        return ""
    if ":" not in model_id:
        return ""
    return model_id.split(":", 1)[0].strip().lower()


def _strip_provider_prefix(model_id: str) -> str:
    return model_id.split(":", 1)[1] if ":" in model_id else model_id


def _agy_model_arg(model_id: str, shorthand: str | None = None) -> str:
    return _AGY_MODEL_ARGS.get(shorthand or "", _AGY_MODEL_ARGS.get(model_id, model_id))


def _opencode_model_spec(model_id: str) -> str:
    if model_id.startswith("local:"):
        rest = model_id.split(":", 1)[1]
        if ":" in rest:
            provider, model = rest.split(":", 1)
            return f"{provider}/{model}"
        return rest
    if ":" not in model_id:
        return model_id
    provider, rest = model_id.split(":", 1)
    return f"{provider}/{rest}"


def _is_embedding_model(name: str) -> bool:
    """Check if model name suggests it's an embedding model (not for chat/instruct)."""
    lower = name.lower()
    # Common embedding model indicators
    embedding_keywords = ["embed", "embedding", "arctic-embed", "nomic-embed", "bge-", "e5-"]
    # Other non-instruct model types
    other_keywords = ["whisper", "tts", "speech", "vision-only", "rerank"]
    for kw in embedding_keywords + other_keywords:
        if kw in lower:
            return True
    return False


def _pick_best_default_model(models: list[str]) -> Optional[str]:
    """Pick the best default model, preferring instruct/chat models over embeddings."""
    if not models:
        return None

    # Filter out embedding and other non-chat models
    chat_models = [m for m in models if not _is_embedding_model(m)]

    if chat_models:
        # Prefer larger models first, then instruct/chat/coder variants
        for keyword in ["120b", "80b", "70b", "32b", "30b", "20b", "8b", "coder", "instruct", "chat"]:
            for m in chat_models:
                if keyword in m.lower():
                    return m
        return chat_models[0]

    # Fallback to first model if all are embeddings
    return models[0]


def _match_model_hint(hint: Optional[str], models: list[str]) -> Optional[str]:
    if not models:
        return None
    if not hint:
        return _pick_best_default_model(models)
    target = hint.strip().lower()
    for m in models:
        if target in str(m).lower():
            return str(m)
    return _pick_best_default_model(models)


def _cli_has_error_issues(cli_info: dict[str, Any]) -> bool:
    issues = cli_info.get("issues") or []
    if not isinstance(issues, list):
        return False
    for issue in issues:
        if not isinstance(issue, dict):
            continue
        if str(issue.get("severity") or "").lower() == "error":
            return True
    return False


def _choose_cli(
    cache: dict[str, Any],
    family: str,
    preferred_cli: Optional[str],
    forced_cli: Optional[str] = None,
) -> str:
    clis = cache.get("clis") or {}
    if not isinstance(clis, dict):
        clis = {}

    chain = list(_FALLBACK_CHAINS.get(family, []))
    if forced_cli:
        chain = [forced_cli] + [c for c in chain if c != forced_cli]

    pref = (preferred_cli or "").strip().lower() if preferred_cli else ""
    if pref:
        if pref in chain:
            chain = [pref] + [c for c in chain if c != pref]
        else:
            # If preferred is installed, try it first (best-effort).
            pref_info = clis.get(pref) if isinstance(clis, dict) else None
            if isinstance(pref_info, dict) and pref_info.get("installed"):
                chain = [pref] + chain

    # Prefer installed + no error issues.
    for name in chain:
        info = clis.get(name)
        if not isinstance(info, dict) or not info.get("installed"):
            continue
        if _cli_has_error_issues(info):
            continue
        return name

    # Fall back to installed even if issues exist.
    for name in chain:
        info = clis.get(name)
        if isinstance(info, dict) and info.get("installed"):
            return name

    raise ModelNotAvailable(
        "No installed CLI can satisfy this request.\n"
        "Run `/detect-clis` to refresh the cache, or install a supported CLI.\n"
        f"Expected one of: {', '.join(chain) if chain else '(none)'}."
    )


def get_available_models() -> list[dict]:
    """Return all models available across installed CLIs."""
    cache_obj = load_cache_file()
    if cache_obj is None:
        return []
    cache = cache_obj.to_dict()
    clis = cache.get("clis") or {}
    if not isinstance(clis, dict):
        return []

    models: list[dict] = []
    for cli_name, info in clis.items():
        if not isinstance(info, dict) or not info.get("installed"):
            continue
        for model in info.get("models") or []:
            if not isinstance(model, dict):
                continue
            item = dict(model)
            item.setdefault("cli", cli_name)
            models.append(item)
    return models


def _resolve_local_model(
    cache: dict[str, Any],
    model_hint: Optional[str],
    preferred_cli: Optional[str],
    request: _ModelRequest,
) -> tuple[str, str, list[str]]:
    def _requested_model(provider: str) -> Optional[str]:
        if not request.model_id:
            return None
        if ":" not in request.model_id:
            return None
        req_provider = _model_provider(request.model_id)
        if req_provider != provider:
            return None
        return _strip_provider_prefix(request.model_id)

    providers = cache.get("providers") or {}
    if not isinstance(providers, dict):
        providers = {}

    lmstudio = providers.get("lmstudio") if isinstance(providers.get("lmstudio"), dict) else {}
    ollama = providers.get("ollama") if isinstance(providers.get("ollama"), dict) else {}
    vllm = providers.get("vllm") if isinstance(providers.get("vllm"), dict) else {}

    if isinstance(lmstudio, dict) and lmstudio.get("running"):
        loaded_raw = lmstudio.get("loaded_models")
        loaded = cast(list[Any], loaded_raw) if isinstance(loaded_raw, list) else []
        requested = _requested_model("lmstudio")
        selected = requested or _match_model_hint(model_hint, [str(x) for x in loaded if x])
        model_id = f"local:lmstudio:{selected}" if selected else "local:lmstudio"
        cli = _choose_cli(
            cache,
            family="local",
            preferred_cli=preferred_cli,
            forced_cli=request.force_cli,
        )
        cmd = _build_command(cli, model_id, request)
        return cli, model_id, cmd

    if isinstance(vllm, dict) and vllm.get("running"):
        loaded_raw = vllm.get("loaded_models")
        loaded = cast(list[Any], loaded_raw) if isinstance(loaded_raw, list) else []
        requested = _requested_model("vllm")
        selected = requested or _match_model_hint(model_hint, [str(x) for x in loaded if x])
        model_id = f"local:vllm:{selected}" if selected else "local:vllm"
        cli = _choose_cli(
            cache,
            family="local",
            preferred_cli=preferred_cli,
            forced_cli=request.force_cli,
        )
        cmd = _build_command(cli, model_id, request)
        return cli, model_id, cmd

    if isinstance(ollama, dict) and ollama.get("running"):
        loaded_raw = ollama.get("loaded_models")
        loaded = cast(list[Any], loaded_raw) if isinstance(loaded_raw, list) else []
        requested = _requested_model("ollama")
        selected = requested or _match_model_hint(model_hint, [str(x) for x in loaded if x])
        model_id = f"local:ollama:{selected}" if selected else "local:ollama"
        cli = _choose_cli(
            cache,
            family="local",
            preferred_cli=preferred_cli,
            forced_cli=request.force_cli,
        )
        cmd = _build_command(cli, model_id, request)
        return cli, model_id, cmd

    raise ModelNotAvailable(
        "No local model provider detected.\n"
        "Start LM Studio / Ollama / vLLM locally, or configure remote endpoints in <daplug_config>:\n"
        "  <daplug_config>\n"
        "  local_providers:\n"
        "    lmstudio: http://your-server:1234/v1\n"
        "    ollama: http://your-server:11434/v1\n"
        "    vllm: http://your-server:8000/v1\n"
        "  </daplug_config>"
    )


def _build_command(cli: str, model_id: str, request: _ModelRequest) -> list[str]:
    cli = cli.strip().lower()

    if cli == "claude":
        # Claude Code supports one-shot execution with `--print` and stdin input.
        #
        # We intentionally avoid passing the prompt as an argv argument to reduce the risk of
        # argv-length limits and shell escaping issues for large prompts.
        cmd: list[str] = [
            "claude",
            "--print",
            "--no-session-persistence",
            "--output-format",
            "text",
            "--input-format",
            "text",
            # Ensure headless operation never blocks on permission prompts.
            "--permission-mode",
            "dontAsk",
        ]

        # "anthropic:claude" is a daplug internal placeholder meaning "use whatever Claude Code is
        # configured to use". Do not pass "--model claude" because the claude CLI expects aliases
        # like "sonnet"/"opus" or a full model name.
        model = _strip_provider_prefix(model_id)
        if model and model != "claude":
            cmd.extend(["--model", model])

        return cmd

    if cli == "codex":
        cmd: list[str] = ["codex", "exec", "--approve-for-me"]

        if request.family == "zai":
            # Existing daplug convention: codex profile "zai" points at Z.AI.
            profile = request.codex_profile or "zai"
            cmd.extend(["--profile", profile])
        elif request.family == "local":
            profile = request.codex_profile or "local"
            cmd.extend(["--profile", profile])
        else:
            cmd.extend(["-m", _strip_provider_prefix(model_id)])
            # gpt-6.2/6.3 tiers reject Codex's Daybreak mode ("Daybreak is unavailable for model").
            if _strip_provider_prefix(model_id).startswith(("gpt-6.2-", "gpt-6.3-")):
                cmd.extend(["-c", "daybreak=false"])

        if request.reasoning_effort:
            cmd.extend(["-c", f'model_reasoning_effort="{request.reasoning_effort}"'])

        return cmd

    if cli == "agy":
        # agy --print requires the prompt as the flag value; the executor appends it in argv mode.
        # --print-timeout and --output-format must precede --print so agy doesn't swallow them
        # as the prompt value.
        cmd = [
            "agy",
            "--model",
            _agy_model_arg(model_id, request.shorthand),
            "--dangerously-skip-permissions",
            "--print-timeout",
            "60m",
            "--output-format",
            "stream-json",
            "--print",
        ]
        return cmd

    if cli == "gemini":
        cmd = ["gemini", "-y", "-m", _strip_provider_prefix(model_id), "-p"]
        return cmd

    if cli == "opencode":
        cmd = ["opencode", "run", "--format", "json", "-m", _opencode_model_spec(model_id)]
        # Always run lean: the plugin default agent (Sisyphus) delegates work to
        # background subagents that die when a one-shot `opencode run` exits
        # (rc=0 with no changes), and the oh-my-openagent tool schemas cost
        # ~63k input tokens per turn, which local context windows can't afford.
        cmd += ["--pure", "--agent", "build"]
        return cmd

    if cli == "aider":
        model = _strip_provider_prefix(model_id)
        # For ollama, aider prefers the explicit "ollama/<model>" format.
        if _model_provider(model_id) in {"ollama"}:
            model = _opencode_model_spec(model_id)
        cmd = ["aider", "--yes", "--model", model, "--message"]
        return cmd

    # Unknown CLI name; treat as not routable.
    raise ModelNotAvailable(f"Unknown CLI runner: {cli}")


def resolve_model(shorthand: str, preferred_cli: str | None = None) -> tuple[str, str, list[str]]:
    """
    Resolve model shorthand to (cli_name, model_id, command_args).

    Args:
        shorthand: User input like "codex", "gemini-high", "local", "gpt52"
        preferred_cli: From daplug_config preferred_agent

    Returns:
        (cli_name, model_id, command_args)

    Raises:
        ModelNotAvailable: If no installed CLI can run the requested model
    """
    norm = _normalize_shorthand(shorthand)
    request = _SHORTHAND.get(norm)

    if request is None:
        # Accept normalized model IDs directly (e.g., "openai:gpt-5.2").
        if ":" in norm:
            provider = _model_provider(norm)
            model_id = f"synthetic:{norm}" if provider == "syn" else norm
            family = (
                "openai"
                if provider == "openai"
                else "anthropic"
                if provider == "anthropic"
                else "google"
                if provider == "google"
                else "zai"
                if provider == "zai"
                else "synthetic"
                if provider in {"synthetic", "syn"}
                else "local"
                if provider in {"local", "ollama", "lmstudio"}
                else provider or "openai"
            )
            request = _ModelRequest(
                shorthand=norm,
                family=family,
                model_id=model_id,
                force_cli="opencode" if family == "synthetic" else None,
                strict_cli=True if family == "synthetic" else False,
            )
        else:
            raise ModelNotAvailable(f"Unknown model shorthand: {shorthand}")

    cache_obj = load_cache_file()
    if cache_obj is None:
        raise ModelNotAvailable(
            "CLI detection cache not found.\n"
            f"Expected at {default_cache_path()}.\n"
            "Run `/detect-clis` to generate the cache."
        )
    cache = cache_obj.to_dict()

    if request.family == "local":
        hint = request.local_hint or (norm if norm not in {"local"} else None)
        return _resolve_local_model(cache, hint, preferred_cli, request)

    model_id = request.model_id or norm
    if request.force_cli and request.strict_cli:
        clis = cache.get("clis") or {}
        info = clis.get(request.force_cli) if isinstance(clis, dict) else None
        if not isinstance(info, dict) or not info.get("installed"):
            raise ModelNotAvailable(
                f"Requested CLI '{request.force_cli}' is not installed.\n"
                "Install it, or use a family shorthand (e.g., 'zai') to allow fallbacks."
            )
        cli = request.force_cli
    else:
        cli = _choose_cli(cache, family=request.family, preferred_cli=preferred_cli, forced_cli=request.force_cli)
    cmd = _build_command(cli, model_id, request)
    return cli, model_id, cmd


def get_routing_table() -> dict[str, dict]:
    """
    Return the full routing table showing shorthand -> CLI mappings.

    Used by /create-prompt to show what's available.
    """
    table: dict[str, dict] = {}
    cache_obj = load_cache_file()
    cache = cache_obj.to_dict() if cache_obj is not None else None

    for shorthand, req in sorted(_SHORTHAND.items(), key=lambda kv: kv[0]):
        desired_model = req.model_id
        if req.family == "local" and desired_model is None:
            desired_model = "local:*"
        try:
            cli, model_id, cmd = resolve_model(shorthand, preferred_cli=None)
            table[shorthand] = {
                "model_id": model_id,
                "cli": cli,
                "command": cmd,
                "status": "ready",
                "capabilities": req.capabilities or [],
            }
        except ModelNotAvailable as exc:
            table[shorthand] = {
                "model_id": desired_model,
                "cli": None,
                "command": None,
                "status": "unavailable",
                "error": str(exc),
                "capabilities": req.capabilities or [],
            }

    # Add raw installed model inventory (useful for UI/debug).
    if cache is not None:
        table["_inventory"] = {"models": get_available_models()}

    return table


def _render_markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    safe_rows = [[(cell or "").replace("\n", " ") for cell in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in safe_rows:
        for i, cell in enumerate(row):
            if i < len(widths):
                widths[i] = max(widths[i], len(cell))

    def fmt_row(cols: list[str]) -> str:
        padded = [cols[i].ljust(widths[i]) for i in range(len(headers))]
        return "| " + " | ".join(padded) + " |"

    sep = "| " + " | ".join("-" * w for w in widths) + " |"
    lines = [fmt_row(headers), sep]
    for row in safe_rows:
        row = (row + [""] * len(headers))[: len(headers)]
        lines.append(fmt_row(row))
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="daplug model router (uses /detect-clis cache)")
    p.add_argument("--resolve", metavar="SHORTHAND", help="Resolve a model shorthand")
    p.add_argument("--table", action="store_true", help="Print routing table")
    p.add_argument("--json", action="store_true", help="Emit JSON (for --resolve/--table)")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)

    if args.resolve:
        try:
            cli, model_id, cmd = resolve_model(args.resolve, preferred_cli=None)
            payload = {"cli": cli, "model_id": model_id, "command": cmd}
            rc = 0
        except ModelNotAvailable as exc:
            payload = {"error": str(exc), "shorthand": args.resolve}
            rc = 2
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(json.dumps(payload, indent=2))
        return rc

    if args.table:
        table = get_routing_table()
        if args.json:
            print(json.dumps(table, indent=2, sort_keys=True))
            return 0

        rows: list[list[str]] = []
        for shorthand in sorted(k for k in table.keys() if not k.startswith("_")):
            entry = table[shorthand]
            status = "✅ Ready" if entry.get("status") == "ready" else "❌ Unavailable"
            rows.append(
                [
                    shorthand,
                    str(entry.get("model_id") or "-"),
                    str(entry.get("cli") or "-"),
                    status,
                ]
            )
        print(_render_markdown_table(["Shorthand", "Model", "CLI", "Status"], rows))
        return 0

    _build_parser().print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
