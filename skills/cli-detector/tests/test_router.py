from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import router  # noqa: E402
from providers.base import get_provider_endpoint, load_daplug_config, _parse_block  # noqa: E402
from providers.lmstudio import LMStudioProvider  # noqa: E402
from providers.ollama import OllamaProvider  # noqa: E402
from providers.vllm import VLLMProvider  # noqa: E402


class _FakeCache:
    def __init__(self, data: dict):
        self._data = data

    def to_dict(self) -> dict:
        return dict(self._data)




SYNTHETIC_ROUTER_MODELS = {
    "synthetic": ("synthetic:syn:large:text", "synthetic/syn:large:text"),
    "syn-flash": ("synthetic:syn:small:text", "synthetic/syn:small:text"),
    "syn-kimi": ("synthetic:syn:large:vision", "synthetic/syn:large:vision"),
    "syn-qwen": ("synthetic:syn:small:vision", "synthetic/syn:small:vision"),
    "syn-qwen38": (
        "synthetic:hf:Qwen/Qwen3.8-27B",
        "synthetic/hf:Qwen/Qwen3.8-27B",
    ),
    "syn-inkling": (
        "synthetic:hf:thinkingmachines/Inkling-2-Mini",
        "synthetic/hf:thinkingmachines/Inkling-2-Mini",
    ),
    "synthetic-fast": (
        "synthetic:fast:syn:large:text",
        "synthetic/fast:syn:large:text",
    ),
    "syn-flash-fast": (
        "synthetic:fast:syn:small:text",
        "synthetic/fast:syn:small:text",
    ),
    "syn-kimi-fast": (
        "synthetic:fast:syn:large:vision",
        "synthetic/fast:syn:large:vision",
    ),
    "syn-qwen-fast": (
        "synthetic:fast:syn:small:vision",
        "synthetic/fast:syn:small:vision",
    ),
    "syn-qwen38-fast": (
        "synthetic:fast:hf:Qwen/Qwen3.8-27B",
        "synthetic/fast:hf:Qwen/Qwen3.8-27B",
    ),
    "syn-inkling-fast": (
        "synthetic:fast:hf:thinkingmachines/Inkling-2-Mini",
        "synthetic/fast:hf:thinkingmachines/Inkling-2-Mini",
    ),
    "syn-large-text": (
        "synthetic:syn:large:text",
        "synthetic/syn:large:text",
    ),
    "syn-small-text": (
        "synthetic:syn:small:text",
        "synthetic/syn:small:text",
    ),
    "syn-large-vision": (
        "synthetic:syn:large:vision",
        "synthetic/syn:large:vision",
    ),
    "syn-small-vision": (
        "synthetic:syn:small:vision",
        "synthetic/syn:small:vision",
    ),
    "syn-large-text-fast": (
        "synthetic:fast:syn:large:text",
        "synthetic/fast:syn:large:text",
    ),
    "syn-small-text-fast": (
        "synthetic:fast:syn:small:text",
        "synthetic/fast:syn:small:text",
    ),
    "syn-large-vision-fast": (
        "synthetic:fast:syn:large:vision",
        "synthetic/fast:syn:large:vision",
    ),
    "syn-small-vision-fast": (
        "synthetic:fast:syn:small:vision",
        "synthetic/fast:syn:small:vision",
    ),
    "syn-ergo-fast": (
        "synthetic:fast:hf:Amazon-FMR/Ergo",
        "synthetic/fast:hf:Amazon-FMR/Ergo",
    ),
    "syn-glm53-fast": (
        "synthetic:fast:hf:zai-org/GLM-5.3",
        "synthetic/fast:hf:zai-org/GLM-5.3",
    ),
    "syn-glm53-flash-fast": (
        "synthetic:fast:hf:zai-org/GLM-5.3-Flash",
        "synthetic/fast:hf:zai-org/GLM-5.3-Flash",
    ),
    "syn-ds41-flash-fast": (
        "synthetic:fast:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        "synthetic/fast:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
    ),
    "syn-ergo": (
        "synthetic:hf:Amazon-FMR/Ergo",
        "synthetic/hf:Amazon-FMR/Ergo",
    ),
    "syn-glm53": (
        "synthetic:hf:zai-org/GLM-5.3",
        "synthetic/hf:zai-org/GLM-5.3",
    ),
    "syn-glm53-flash": (
        "synthetic:hf:zai-org/GLM-5.3-Flash",
        "synthetic/hf:zai-org/GLM-5.3-Flash",
    ),
    "syn-ds41-flash": (
        "synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        "synthetic/hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
    ),
    "deepseek": (
        "synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        "synthetic/hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
    ),
}


def test_synthetic_models_force_opencode_provider(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "codex": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    for shorthand, (model_id, opencode_ref) in SYNTHETIC_ROUTER_MODELS.items():
        cli, resolved_model_id, cmd = router.resolve_model(shorthand)
        assert cli == "opencode"
        assert resolved_model_id == model_id
        assert cmd == ["opencode", "run", "--format", "json", "-m", opencode_ref, "--pure", "--agent", "build"]


def test_glm53_flash_models_force_opencode_provider(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "codex": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
            "user_preferences": {"default_cli": "codex", "model_overrides": {}},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    for shorthand in ("flash", "glm53-flash"):
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "opencode"
        assert model_id == "zai:glm-5.3-flash"
        assert cmd == [
            "opencode",
            "run",
            "--format",
            "json",
            "-m",
            "zai/glm-5.3-flash",
            "--pure",
            "--agent",
            "build",
        ]


def test_raw_syn_alias_routes_through_synthetic_provider(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {"opencode": {"installed": True, "issues": []}},
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("syn:large:text")
    assert cli == "opencode"
    assert model_id == "synthetic:syn:large:text"
    assert cmd == ["opencode", "run", "--format", "json", "-m", "synthetic/syn:large:text", "--pure", "--agent", "build"]

def test_resolve_model_returns_installed_cli(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "codex": {"installed": True, "issues": []},
                "opencode": {"installed": False, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("codex")
    assert cli == "codex"
    assert model_id == "openai:gpt-5.6-terra"
    assert cmd[:3] == ["codex", "exec", "--approve-for-me"]


def test_resolve_model_falls_back_when_preferred_missing(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "gemini": {"installed": False, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("gemini-high", preferred_cli="gemini")
    assert cli == "opencode"
    assert model_id.startswith("google:")
    assert cmd[0] == "opencode"


def test_google_models_prefer_agy_when_healthy(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("gemini")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (High)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    cli, model_id, cmd = router.resolve_model("agy")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (High)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    # Legacy explicit shorthand keeps its 3 Flash preview mapping.
    cli, model_id, cmd = router.resolve_model("gemini3flash")
    assert cli == "agy"
    assert model_id == "google:gemini-3-flash-preview"
    assert cmd == ["agy", "--model", "Gemini 3.5 Flash (Medium)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    cli, model_id, cmd = router.resolve_model("gemini-high")
    assert cli == "agy"
    assert model_id == "google:gemini-2.5-pro"
    assert cmd == ["agy", "--model", "Gemini 3.1 Pro (High)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]


def test_agy_permission_flag_is_exclusive_to_antigravity_commands(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    _cli, _model_id, agy_command = router.resolve_model("gemini")
    _cli, _model_id, gemini_command = router.resolve_model("gemini", preferred_cli="gemini")

    assert agy_command[agy_command.index("--print") - 1] == "stream-json"
    assert "--dangerously-skip-permissions" not in gemini_command


def test_gemini_and_agy_fall_back_to_legacy_gemini_cli_when_agy_missing(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    for shorthand in ("gemini", "agy"):
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "gemini", shorthand
        assert model_id == "google:gemini-3.8-flash", shorthand
        assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"], shorthand


@pytest.mark.parametrize("shorthand,tier", [
    ("argon", "High"), ("argon-high", "High"),
    ("argon-medium", "Medium"), ("argon-low", "Low"),
])
def test_argon_routes_only_through_agy(monkeypatch, shorthand, tier):
    fake = _FakeCache({"clis": {
        "agy": {"installed": True, "issues": []},
        "gemini": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    cli, model_id, cmd = router.resolve_model(shorthand, preferred_cli="gemini")
    assert cli == "agy"
    assert model_id == f"google:gemini-4-argon-{tier.lower()}"
    assert cmd == ["agy", "--model", f"Gemini 4 Argon ({tier})",
                   "--dangerously-skip-permissions", "--print-timeout", "60m",
                   "--output-format", "stream-json", "--print"]


@pytest.mark.parametrize("shorthand", ["argon", "argon-high", "argon-medium", "argon-low"])
def test_argon_does_not_fall_back_when_agy_missing(monkeypatch, shorthand):
    fake = _FakeCache({"clis": {
        "gemini": {"installed": True, "issues": []},
        "opencode": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    with pytest.raises(router.ModelNotAvailable, match="agy.*not installed"):
        router.resolve_model(shorthand)


@pytest.mark.parametrize("shorthand,tier", [
    ("carbon", "High"), ("carbon-high", "High"),
    ("carbon-medium", "Medium"), ("carbon-low", "Low"),
])
def test_carbon_routes_only_through_agy(monkeypatch, shorthand, tier):
    fake = _FakeCache({"clis": {
        "agy": {"installed": True, "issues": []},
        "gemini": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    cli, model_id, cmd = router.resolve_model(shorthand, preferred_cli="gemini")
    assert cli == "agy"
    assert model_id == f"google:gemini-4-carbon-{tier.lower()}"
    assert cmd == ["agy", "--model", f"Gemini 4 Carbon ({tier})",
                   "--dangerously-skip-permissions", "--print-timeout", "60m",
                   "--output-format", "stream-json", "--print"]


@pytest.mark.parametrize("shorthand", ["carbon", "carbon-high", "carbon-medium", "carbon-low"])
def test_carbon_does_not_fall_back_when_agy_missing(monkeypatch, shorthand):
    fake = _FakeCache({"clis": {
        "gemini": {"installed": True, "issues": []},
        "opencode": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    with pytest.raises(router.ModelNotAvailable, match="agy.*not installed"):
        router.resolve_model(shorthand)


@pytest.mark.parametrize("shorthand,tier", [
    ("hydrogen", "High"), ("hydrogen-high", "High"), ("hydrogen-xhigh", "XHigh"),
    ("hydrogen-medium", "Medium"), ("hydrogen-low", "Low"),
])
def test_hydrogen_routes_only_through_agy(monkeypatch, shorthand, tier):
    fake = _FakeCache({"clis": {
        "agy": {"installed": True, "issues": []},
        "gemini": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    cli, model_id, cmd = router.resolve_model(shorthand, preferred_cli="gemini")
    assert cli == "agy"
    assert model_id == f"google:gemini-4-hydrogen-{tier.lower()}"
    assert cmd == ["agy", "--model", f"Gemini 4 Hydrogen ({tier})",
                   "--dangerously-skip-permissions", "--print-timeout", "60m",
                   "--output-format", "stream-json", "--print"]


@pytest.mark.parametrize("shorthand", ["hydrogen", "hydrogen-xhigh", "hydrogen-high", "hydrogen-medium", "hydrogen-low"])
def test_hydrogen_does_not_fall_back_when_agy_missing(monkeypatch, shorthand):
    fake = _FakeCache({"clis": {
        "gemini": {"installed": True, "issues": []},
        "opencode": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    with pytest.raises(router.ModelNotAvailable, match="agy.*not installed"):
        router.resolve_model(shorthand)


@pytest.mark.parametrize("shorthand,tier", [
    ("neon", "High"), ("neon-high", "High"), ("neon-xhigh", "XHigh"),
    ("neon-medium", "Medium"), ("neon-low", "Low"),
])
def test_neon_routes_only_through_agy(monkeypatch, shorthand, tier):
    fake = _FakeCache({"clis": {
        "agy": {"installed": True, "issues": []},
        "gemini": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    cli, model_id, cmd = router.resolve_model(shorthand, preferred_cli="gemini")
    assert cli == "agy"
    assert model_id == f"google:gemini-4-neon-{tier.lower()}"
    assert cmd == ["agy", "--model", f"Gemini 4 Neon ({tier})",
                   "--dangerously-skip-permissions", "--print-timeout", "60m",
                   "--output-format", "stream-json", "--print"]


@pytest.mark.parametrize("shorthand", ["neon", "neon-xhigh", "neon-high", "neon-medium", "neon-low"])
def test_neon_does_not_fall_back_when_agy_missing(monkeypatch, shorthand):
    fake = _FakeCache({"clis": {
        "gemini": {"installed": True, "issues": []},
        "opencode": {"installed": True, "issues": []},
    }, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    with pytest.raises(router.ModelNotAvailable, match="agy.*not installed"):
        router.resolve_model(shorthand)


def test_gemini37_routes_through_agy_when_healthy(monkeypatch):
    """gemini37/37-high/37-medium/37-low must route to agy with byte-exact display names."""
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("gemini37")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (High)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    cli, model_id, cmd = router.resolve_model("gemini37-high")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (High)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    cli, model_id, cmd = router.resolve_model("gemini37-medium")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (Medium)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]

    cli, model_id, cmd = router.resolve_model("gemini37-low")
    assert cli == "agy"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["agy", "--model", "Gemini 3.8 Flash (Low)", "--dangerously-skip-permissions", "--print-timeout", "60m", "--output-format", "stream-json", "--print"]


def test_gemini37_falls_back_to_gemini_cli_when_agy_missing(monkeypatch):
    """When agy is not installed, gemini37 shorthands use the legacy gemini CLI."""
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": False, "issues": []},
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("gemini37")
    assert cli == "gemini"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    cli, model_id, cmd = router.resolve_model("gemini37-high")
    assert cli == "gemini"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    cli, model_id, cmd = router.resolve_model("gemini37-medium")
    assert cli == "gemini"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    cli, model_id, cmd = router.resolve_model("gemini37-low")
    assert cli == "gemini"
    assert model_id == "google:gemini-3.8-flash"
    assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]


def test_gemini37_preferred_cli_can_force_legacy_gemini(monkeypatch):
    """preferred_cli=gemini forces legacy gemini CLI even when agy is healthy."""
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    for shorthand in ("gemini37", "gemini37-high", "gemini37-medium", "gemini37-low"):
        cli, _model_id, cmd = router.resolve_model(shorthand, preferred_cli="gemini")
        assert cli == "gemini", shorthand
        assert cmd == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"], shorthand


def test_google_models_fall_back_to_gemini_when_agy_missing(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": False, "issues": []},
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("gemini31pro")
    assert cli == "gemini"
    assert model_id == "google:gemini-3.1-pro-preview"
    assert cmd == ["gemini", "-y", "-m", "gemini-3.1-pro-preview", "-p"]


def test_google_models_skip_agy_with_error_issue(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "agy": {
                    "installed": True,
                    "issues": [{"severity": "error", "type": "invalid_json"}],
                },
                "gemini": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, _model_id, cmd = router.resolve_model("gemini3flash")
    assert cli == "gemini"
    assert cmd[0] == "gemini"


def test_google_preferred_cli_can_force_legacy_gemini(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "agy": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, _model_id, cmd = router.resolve_model("gemini", preferred_cli="gemini")
    assert cli == "gemini"
    assert cmd[0] == "gemini"

def test_resolve_local_model_prefers_lmstudio(monkeypatch):
    fake = _FakeCache(
        {
            "clis": {
                "codex": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {
                "lmstudio": {
                    "running": True,
                    "endpoint": "http://192.168.1.50:1234/v1",
                    "loaded_models": ["qwen2.5-coder:32b"],
                    "compatible_clis": ["codex", "opencode"],
                },
                "ollama": {
                    "running": True,
                    "endpoint": "http://localhost:11434/v1",
                    "loaded_models": ["qwen2.5-coder:32b"],
                    "compatible_clis": ["opencode"],
                },
            },
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("local")
    assert cli == "opencode"
    assert model_id.startswith("local:lmstudio")
    assert cmd[0:4] == ["opencode", "run", "--format", "json"]
    assert "-m" in cmd
    idx_m = cmd.index("-m")
    assert cmd[idx_m + 1].startswith("lmstudio/")


def test_resolve_local_model_uses_configured_endpoint(monkeypatch):
    # Provider endpoint should prefer daplug_config over defaults.
    monkeypatch.setattr(
        "providers.base.load_daplug_config",
        lambda: {"local_providers": {"lmstudio": "http://gpu-server.local:1234/v1"}},
    )

    provider = LMStudioProvider()
    monkeypatch.setattr("providers.lmstudio.http_get_json", lambda *_a, **_k: {})

    running, endpoint = provider.detect_running(timeout_s=0.01)
    assert running is True
    assert endpoint == "http://gpu-server.local:1234/v1"


def test_resolve_model_raises_when_nothing_available(monkeypatch):
    fake = _FakeCache({"clis": {}, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    with pytest.raises(router.ModelNotAvailable):
        router.resolve_model("codex")


def test_get_routing_table_shows_all_options(monkeypatch):
    fake = _FakeCache({"clis": {"codex": {"installed": True, "issues": []}}, "providers": {}})
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    table = router.get_routing_table()
    for key in ["codex", "gemini", "gemini31pro", "local", "opencode", "claude"]:
        assert key in table


def test_backward_compat_when_cache_missing(monkeypatch):
    # Executor should fall back to hardcoded models when cache is missing.
    repo_root = Path(__file__).resolve().parents[3]
    executor_dir = repo_root / "skills" / "prompt-executor" / "scripts"
    sys.path.insert(0, str(executor_dir))
    import executor  # noqa: E402

    router_dir = repo_root / "skills" / "cli-detector" / "scripts"
    sys.path.insert(0, str(router_dir))
    import router as imported_router  # noqa: E402

    monkeypatch.setattr(imported_router, "load_cache_file", lambda: None)

    info = executor.get_cli_info("opencode", repo_root=repo_root)
    assert info["command"] == ["opencode", "run", "--format", "json", "-m", "zai/glm-4.7", "--pure", "--agent", "build"]


def test_get_provider_endpoint_priority(monkeypatch):
    monkeypatch.delenv("LMSTUDIO_ENDPOINT", raising=False)
    monkeypatch.delenv("OLLAMA_HOST", raising=False)

    monkeypatch.setattr(
        "providers.base.load_daplug_config",
        lambda: {"local_providers": {"lmstudio": "http://cfg:1234/v1"}},
    )
    monkeypatch.setenv("LMSTUDIO_ENDPOINT", "http://env:1234/v1")
    assert get_provider_endpoint("lmstudio") == "http://cfg:1234/v1"

    monkeypatch.setattr("providers.base.load_daplug_config", lambda: {"local_providers": {}})
    assert get_provider_endpoint("lmstudio") == "http://env:1234/v1"

    monkeypatch.delenv("LMSTUDIO_ENDPOINT", raising=False)
    assert get_provider_endpoint("lmstudio") == "http://localhost:1234/v1"


# --- Additional tests for edge cases ---


def test_resolve_model_with_alias(monkeypatch):
    """Verify aliases like gpt-5.2 -> gpt52 work correctly."""
    fake = _FakeCache(
        {
            "clis": {"codex": {"installed": True, "issues": []}},
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    # Test various aliases
    for alias, expected_shorthand in [
        ("gpt-5.5", "gpt55"),
        ("gpt5.5", "gpt55"),
        ("gpt-5.5-high", "gpt55-high"),
        ("gpt-5.5-xhigh", "gpt55-xhigh"),
        ("gpt-5.2", "gpt52"),
        ("gpt5.2", "gpt52"),
        ("gpt-5.2-high", "gpt52-high"),
        ("gpt-5.2-xhigh", "gpt52-xhigh"),
    ]:
        cli, model_id, cmd = router.resolve_model(alias)
        assert cli == "codex", f"Alias {alias} should resolve to codex CLI"
        if expected_shorthand.startswith("gpt55"):
            assert "gpt-5.5" in model_id, f"Alias {alias} should resolve to gpt-5.5 model"
        else:
            assert "gpt-5.2" in model_id, f"Alias {alias} should resolve to gpt-5.2 model"


def test_resolve_model_with_raw_model_id(monkeypatch):
    """Direct model IDs like openai:gpt-5.2 should work."""
    fake = _FakeCache(
        {
            "clis": {
                "codex": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    # Raw OpenAI model ID
    cli, model_id, cmd = router.resolve_model("openai:gpt-5.2")
    assert cli == "codex"
    assert model_id == "openai:gpt-5.2"

    # Raw Google model ID
    cli, model_id, cmd = router.resolve_model("google:gemini-2.5-pro")
    assert cli in ["gemini", "opencode"]  # Falls back if gemini not installed
    assert model_id == "google:gemini-2.5-pro"


def test_cli_with_error_issues_skipped(monkeypatch):
    """CLIs with severity=error issues should be skipped in fallback chain."""
    fake = _FakeCache(
        {
            "clis": {
                "codex": {
                    "installed": True,
                    "issues": [{"type": "auth", "severity": "error", "message": "Not authenticated"}],
                },
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    # Should skip codex (has error) and fall back to opencode
    cli, model_id, cmd = router.resolve_model("codex")
    assert cli == "opencode", "Should skip CLI with error-severity issues"


def test_cli_with_warning_issues_not_skipped(monkeypatch):
    """CLIs with warning-level issues should still be used."""
    fake = _FakeCache(
        {
            "clis": {
                "codex": {
                    "installed": True,
                    "issues": [{"type": "config", "severity": "warning", "message": "Minor issue"}],
                },
                "opencode": {"installed": True, "issues": []},
            },
            "providers": {},
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)

    cli, model_id, cmd = router.resolve_model("codex")
    assert cli == "codex", "Warning-level issues should not cause fallback"


def test_vllm_provider_detect_running(monkeypatch):
    """vLLM provider detection should work with configured endpoint."""
    monkeypatch.setattr(
        "providers.base.load_daplug_config",
        lambda: {"local_providers": {"vllm": "http://inference.local:8000/v1"}},
    )

    provider = VLLMProvider()
    # Mock successful API response
    monkeypatch.setattr(
        "providers.vllm.http_get_json",
        lambda url, **kw: {"data": [{"id": "meta-llama/Llama-3-70b"}]} if "models" in url else None,
    )

    running, endpoint = provider.detect_running(timeout_s=0.01)
    assert running is True
    assert endpoint == "http://inference.local:8000/v1"

    # Test list_models
    models = provider.list_models(endpoint, timeout_s=0.01)
    assert "meta-llama/Llama-3-70b" in models


def test_vllm_provider_not_running(monkeypatch):
    """vLLM provider should report not running when API fails."""
    monkeypatch.setattr(
        "providers.base.load_daplug_config",
        lambda: {"local_providers": {}},
    )
    monkeypatch.delenv("VLLM_ENDPOINT", raising=False)

    provider = VLLMProvider()
    monkeypatch.setattr("providers.vllm.http_get_json", lambda *a, **kw: None)

    running, endpoint = provider.detect_running(timeout_s=0.01)
    assert running is False
    assert endpoint == "http://localhost:8000/v1"


def test_ollama_remote_endpoint(monkeypatch):
    """Ollama provider should use configured remote endpoint."""
    monkeypatch.setattr(
        "providers.base.load_daplug_config",
        lambda: {"local_providers": {"ollama": "http://gpu-server.local:11434/v1"}},
    )

    provider = OllamaProvider()
    # Ollama uses api/version for detect_running, api/tags for list_models
    monkeypatch.setattr(
        "providers.ollama.http_get_json",
        lambda url, **kw: {"version": "0.1.0"} if "version" in url else (
            {"models": [{"name": "qwen2.5-coder:32b"}]} if "tags" in url else None
        ),
    )

    running, endpoint = provider.detect_running(timeout_s=0.01)
    assert running is True
    assert endpoint == "http://gpu-server.local:11434/v1"

    # Also test list_models
    models = provider.list_models(endpoint, timeout_s=0.01)
    assert "qwen2.5-coder:32b" in models


def test_executor_router_import_failure_fallback(monkeypatch):
    """Executor should gracefully handle router import/runtime errors."""
    repo_root = Path(__file__).resolve().parents[3]
    executor_dir = repo_root / "skills" / "prompt-executor" / "scripts"
    if str(executor_dir) not in sys.path:
        sys.path.insert(0, str(executor_dir))

    # Need to reload executor to get fresh import
    import importlib
    import executor  # noqa: E402
    importlib.reload(executor)

    router_dir = repo_root / "skills" / "cli-detector" / "scripts"
    if str(router_dir) not in sys.path:
        sys.path.insert(0, str(router_dir))
    import router as imported_router  # noqa: E402

    # Simulate router raising an exception
    def raise_error(*args, **kwargs):
        raise RuntimeError("Simulated router failure")

    monkeypatch.setattr(imported_router, "resolve_model", raise_error)

    # Executor should fall back to hardcoded models
    info = executor.get_cli_info("codex", repo_root=repo_root)
    assert info is not None
    assert "command" in info
    # Should get the hardcoded codex config
    assert info["command"][0] == "codex"


def test_local_providers_yaml_parsing():
    """Multi-line YAML-ish format in <daplug_config> should parse correctly."""
    block_content = """
preferred_agent: codex
worktree_dir: .worktrees/
local_providers:
  lmstudio: http://192.168.1.50:1234/v1
  ollama: http://gpu-server.local:11434/v1
  vllm: http://inference.local:8000/v1
ai_usage_awareness: enabled
"""
    result = _parse_block(block_content)

    assert result.get("preferred_agent") == "codex"
    assert result.get("worktree_dir") == ".worktrees/"
    assert result.get("ai_usage_awareness") == "enabled"

    local_providers = result.get("local_providers", {})
    assert local_providers.get("lmstudio") == "http://192.168.1.50:1234/v1"
    assert local_providers.get("ollama") == "http://gpu-server.local:11434/v1"
    assert local_providers.get("vllm") == "http://inference.local:8000/v1"


def test_local_providers_json_inline_parsing():
    """Inline JSON format for local_providers should also work."""
    block_content = """
preferred_agent: gemini
local_providers: {"lmstudio": "http://host:1234/v1", "ollama": "http://host:11434/v1"}
"""
    result = _parse_block(block_content)

    assert result.get("preferred_agent") == "gemini"
    local_providers = result.get("local_providers", {})
    assert local_providers.get("lmstudio") == "http://host:1234/v1"
    assert local_providers.get("ollama") == "http://host:11434/v1"


# --- Comprehensive model coverage tests ---


@pytest.fixture
def full_cache(monkeypatch):
    """Cache with all CLIs installed and no errors."""
    fake = _FakeCache(
        {
            "clis": {
                "claude": {"installed": True, "issues": []},
                "codex": {"installed": True, "issues": []},
                "gemini": {"installed": True, "issues": []},
                "opencode": {"installed": True, "issues": []},
                "aider": {"installed": True, "issues": []},
            },
            "providers": {
                "lmstudio": {
                    "running": True,
                    "endpoint": "http://localhost:1234/v1",
                    "loaded_models": ["qwen3-coder-next", "devstral-small-2-2512", "glm-4.7-flash", "qwen3-4b-2507"],
                },
            },
        }
    )
    monkeypatch.setattr(router, "load_cache_file", lambda: fake)
    return fake


class TestOpenAIModels:
    """Test all OpenAI/Codex model shorthands."""

    @pytest.mark.parametrize(
        "shorthand,expected_model,expected_reasoning",
        [
            ("codex", "gpt-5.6-terra", None),
            ("codex-high", "gpt-5.6-terra", "high"),
            ("codex-xhigh", "gpt-5.6-terra", "xhigh"),
            ("sol", "gpt-6.2-sol", None),
            ("terra", "gpt-5.6-terra", None),
            ("luna", "gpt-6-luna", None),
            ("astra", "gpt-6.3-astra", None),
            ("gpt54", "gpt-5.4", None),
            ("gpt54-high", "gpt-5.4", "high"),
            ("gpt54-xhigh", "gpt-5.4", "xhigh"),
            ("gpt55", "gpt-5.5", None),
            ("gpt55-high", "gpt-5.5", "high"),
            ("gpt55-xhigh", "gpt-5.5", "xhigh"),
            ("gpt52", "gpt-5.2", None),
            ("gpt52-high", "gpt-5.2", "high"),
            ("gpt52-xhigh", "gpt-5.2", "xhigh"),
        ],
    )
    def test_codex_models(self, full_cache, shorthand, expected_model, expected_reasoning):
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "codex"
        assert expected_model in model_id
        assert cmd[0] == "codex"
        assert "exec" in cmd
        assert "--approve-for-me" in cmd
        if expected_reasoning:
            assert any(expected_reasoning in str(c) for c in cmd)

    @pytest.mark.parametrize("alias,model_id", [
        ("gpt-6.2-sol", "openai:gpt-6.2-sol"),
        ("gpt-6.3-astra", "openai:gpt-6.3-astra"),
        ("gpt-6.2-astra", "openai:gpt-6.3-astra"),
        # Older tier slugs alias to the current tier shorthand.
        ("gpt-6-sol", "openai:gpt-6.2-sol"),
        ("gpt-6-luna", "openai:gpt-6-luna"),
        ("gpt-6-astra", "openai:gpt-6.3-astra"),
    ])
    def test_gpt6_slugs_route_to_matching_model(self, full_cache, alias, model_id):
        cli, resolved, command = router.resolve_model(alias)
        assert cli == "codex"
        assert resolved == model_id
        slug = model_id.removeprefix("openai:")
        assert command[command.index("-m") + 1] == slug
        # gpt-6.2/6.3 tiers reject Daybreak; older tiers must not get the override.
        assert (command[-2:] == ["-c", "daybreak=false"]) == slug.startswith(("gpt-6.2-", "gpt-6.3-"))

    @pytest.mark.parametrize(
        "alias,expected_shorthand",
        [
            ("gpt-5.2", "gpt52"),
            ("gpt5.2", "gpt52"),
            ("gpt-5.2-high", "gpt52-high"),
            ("gpt-5.2-xhigh", "gpt52-xhigh"),
        ],
    )
    def test_codex_aliases(self, full_cache, alias, expected_shorthand):
        cli, model_id, cmd = router.resolve_model(alias)
        assert cli == "codex"
        assert "gpt-5.2" in model_id


class TestGeminiModels:
    """Test all Google/Gemini model shorthands."""

    @pytest.mark.parametrize(
        "shorthand,expected_model",
        [
            ("gemini", "gemini-3.8-flash"),
            ("agy", "gemini-3.8-flash"),
            ("gemini-high", "gemini-2.5-pro"),
            ("gemini-xhigh", "gemini-3-pro-preview"),
            ("gemini25pro", "gemini-2.5-pro"),
            ("gemini25flash", "gemini-2.5-flash"),
            ("gemini25lite", "gemini-2.5-flash-lite"),
            ("gemini3flash", "gemini-3-flash-preview"),
            ("gemini3pro", "gemini-3-pro-preview"),
            ("gemini31pro", "gemini-3.1-pro-preview"),
            ("gemini37", "gemini-3.8-flash"),
            ("gemini37-high", "gemini-3.8-flash"),
            ("gemini37-medium", "gemini-3.8-flash"),
            ("gemini37-low", "gemini-3.8-flash"),
        ],
    )
    def test_gemini_models(self, full_cache, shorthand, expected_model):
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "gemini"
        assert expected_model in model_id
        assert cmd[0] == "gemini"
        assert "-y" in cmd
        assert "-m" in cmd
        assert "-p" in cmd


class TestZAIModels:
    """Test Z.AI model shorthands."""

    def test_zai_prefers_opencode(self, full_cache):
        """zai shorthand prefers opencode CLI (first in zai fallback chain)."""
        cli, model_id, cmd = router.resolve_model("zai")
        # zai family fallback chain: ["opencode", "codex"]
        # When opencode is installed, it's preferred
        assert cli == "opencode"
        assert "glm-4.7" in model_id
        assert cmd[0] == "opencode"

    def test_zai_falls_back_to_codex_profile(self, monkeypatch):
        """When opencode not installed, zai falls back to codex with zai profile."""
        fake = _FakeCache(
            {
                "clis": {
                    "codex": {"installed": True, "issues": []},
                    "opencode": {"installed": False, "issues": []},
                },
                "providers": {},
            }
        )
        monkeypatch.setattr(router, "load_cache_file", lambda: fake)

        cli, model_id, cmd = router.resolve_model("zai")
        assert cli == "codex"
        assert "glm-4.7" in model_id
        assert "--profile" in cmd
        assert "zai" in cmd

    def test_opencode_uses_opencode_cli(self, full_cache):
        """opencode shorthand forces opencode CLI (strict_cli=True)."""
        cli, model_id, cmd = router.resolve_model("opencode")
        assert cli == "opencode"
        assert "glm-4.7" in model_id
        assert cmd[0] == "opencode"
        assert "run" in cmd
        assert "--format" in cmd
        assert "json" in cmd

    @pytest.mark.parametrize(
        ("shorthand", "raw_model"),
        [
            ("glm5", "glm-5.3"),
            ("glm52", "glm-5.2"),
            ("glm53", "glm-5.3"),
            ("flash", "glm-5.3-flash"),
            ("glm53-flash", "glm-5.3-flash"),
        ],
    )
    def test_glm5x_shorthands_route_to_opencode(self, full_cache, shorthand, raw_model):
        """glm5/glm53 target GLM-5.3, glm52 pins GLM-5.2, flash/glm53-flash pin GLM-5.3-Flash, all through OpenCode."""
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "opencode"
        assert model_id == f"zai:{raw_model}"
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1] == f"zai/{raw_model}"
        assert "--pure" in cmd
        assert cmd[cmd.index("--agent") + 1] == "build"


class TestLocalModels:
    """Test local model shorthands (qwen, devstral, local)."""

    def test_local_routes_to_lmstudio(self, full_cache):
        cli, model_id, cmd = router.resolve_model("local")
        assert cli == "opencode"
        assert "local:lmstudio" in model_id
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        assert "-m" in cmd
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1].startswith("lmstudio/")

    def test_qwen_routes_to_local_profile(self, full_cache):
        cli, model_id, cmd = router.resolve_model("qwen")
        assert cli == "opencode"
        assert "qwen3.6-35b-a3b" in model_id
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1] == "lmstudio/qwen3.6-35b-a3b"

    def test_devstral_routes_to_local_devstral_profile(self, full_cache):
        cli, model_id, cmd = router.resolve_model("devstral")
        assert cli == "opencode"
        assert "devstral-small-2-2512" in model_id
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1] == "lmstudio/devstral-small-2-2512"

    def test_glm_local_routes_to_opencode(self, full_cache):
        cli, model_id, cmd = router.resolve_model("glm-local")
        assert cli == "opencode"
        assert "glm-4.7-flash" in model_id
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1] == "lmstudio/glm-4.7-flash"

    def test_qwen_small_routes_to_opencode(self, full_cache):
        cli, model_id, cmd = router.resolve_model("qwen-small")
        assert cli == "opencode"
        assert "qwen3-4b-2507" in model_id
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1] == "lmstudio/qwen3-4b-2507"

    def test_local_falls_back_to_codex_when_opencode_missing(self, monkeypatch):
        fake = _FakeCache(
            {
                "clis": {
                    "codex": {"installed": True, "issues": []},
                    "opencode": {"installed": False, "issues": []},
                },
                "providers": {
                    "lmstudio": {
                        "running": True,
                        "endpoint": "http://localhost:1234/v1",
                        "loaded_models": ["qwen3-coder-next"],
                    },
                },
            }
        )
        monkeypatch.setattr(router, "load_cache_file", lambda: fake)

        cli, model_id, cmd = router.resolve_model("local")
        assert cli == "codex"
        assert "local:lmstudio" in model_id
        assert cmd[:3] == ["codex", "exec", "--approve-for-me"]
        assert "--profile" in cmd
        assert "local" in cmd


class TestClaudeModel:
    """Test Claude Code CLI command generation."""

    def test_claude_returns_headless_command(self, full_cache):
        cli, model_id, cmd = router.resolve_model("claude")
        assert cli == "claude"
        assert "claude" in model_id
        assert cmd[0] == "claude"
        assert "--print" in cmd or "-p" in cmd
        assert "--input-format" in cmd
        assert "--permission-mode" in cmd
        # Base shorthand should not force a specific model (uses Claude Code config defaults).
        assert "--model" not in cmd

    @pytest.mark.parametrize(
        "shorthand,expected_model",
        [
            ("cc-sonnet", "claude-sonnet-5-6"),
            ("cc-opus", "opus"),
            ("opus56", "claude-opus-5-6"),
            ("sonnet56", "claude-sonnet-5-6"),
        ],
    )
    def test_cc_models_force_model_selection(self, full_cache, shorthand, expected_model):
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "claude"
        assert model_id.endswith(f":{expected_model}")
        assert cmd[0] == "claude"
        assert "--model" in cmd
        idx = cmd.index("--model")
        assert cmd[idx + 1] == expected_model

    @pytest.mark.parametrize(
        "shorthand,expected_model",
        [
            ("fable", "fable"),
            ("fable51", "claude-fable-5-1"),
            ("fable52", "claude-fable-5-2"),
        ],
    )
    def test_fable_models_force_model_selection(self, full_cache, shorthand, expected_model):
        """fable floats via the Claude alias; fable51 pins the canonical claude-fable-5-1 ID."""
        cli, model_id, cmd = router.resolve_model(shorthand)
        assert cli == "claude"
        assert model_id.endswith(f":{expected_model}")
        assert cmd[0] == "claude"
        assert "--model" in cmd
        idx = cmd.index("--model")
        assert cmd[idx + 1] == expected_model


class TestAllModelsHaveValidCommands:
    """Ensure all defined shorthands produce valid output."""

    def test_all_shorthands_resolve(self, full_cache):
        """Every shorthand in _SHORTHAND should resolve without error."""
        full_cache._data["clis"]["agy"] = {"installed": True, "issues": []}
        for shorthand in router._SHORTHAND.keys():
            cli, model_id, cmd = router.resolve_model(shorthand)
            assert cli is not None, f"{shorthand} returned None cli"
            assert model_id is not None, f"{shorthand} returned None model_id"
            # cmd should be a list (may be empty in exceptional cases, but should not be None)
            assert isinstance(cmd, list), f"{shorthand} cmd is not a list"

    def test_all_aliases_resolve(self, full_cache):
        """Every alias in _ALIASES should resolve without error."""
        for alias in router._ALIASES.keys():
            cli, model_id, cmd = router.resolve_model(alias)
            assert cli is not None, f"Alias {alias} returned None cli"


class TestCommandStructure:
    """Test that generated commands match expected CLI patterns."""

    def test_codex_command_structure(self, full_cache):
        """Codex commands should follow: codex exec --approve-for-me [-m model] [-c config]"""
        cli, model_id, cmd = router.resolve_model("codex")
        assert cmd[0:3] == ["codex", "exec", "--approve-for-me"]

    def test_gemini_command_structure(self, full_cache):
        """Gemini commands should follow: gemini -y -m model -p"""
        cli, model_id, cmd = router.resolve_model("gemini")
        assert cmd[0] == "gemini"
        assert "-y" in cmd
        idx_m = cmd.index("-m")
        assert cmd[idx_m + 1].startswith("gemini-")
        assert cmd[-1] == "-p"

    def test_opencode_command_structure(self, full_cache):
        """OpenCode commands should follow: opencode run --format json -m provider/model"""
        cli, model_id, cmd = router.resolve_model("opencode")
        assert cmd[0:4] == ["opencode", "run", "--format", "json"]
        assert "-m" in cmd
        idx_m = cmd.index("-m")
        assert "/" in cmd[idx_m + 1]  # e.g., "zai/glm-4.7"
