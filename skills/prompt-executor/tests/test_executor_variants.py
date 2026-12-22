import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
EXECUTOR_PATH = SCRIPT_DIR / "executor.py"
EXECUTOR_SPEC = importlib.util.spec_from_file_location("executor", EXECUTOR_PATH)
if EXECUTOR_SPEC is None or EXECUTOR_SPEC.loader is None:
    raise RuntimeError(f"Unable to load executor from {EXECUTOR_PATH}")
executor = importlib.util.module_from_spec(EXECUTOR_SPEC)
sys.modules["executor"] = executor
EXECUTOR_SPEC.loader.exec_module(executor)

import models  # noqa: E402  -- needed so monkeypatch can target models' namespace
import loop  # noqa: E402


@pytest.fixture()
def no_router(monkeypatch):
    monkeypatch.setattr(models, "_resolve_router_command", lambda *_args, **_kwargs: None)


@pytest.fixture()
def prompt_repo(tmp_path, monkeypatch):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    prompt_file = prompts_dir / "001-test-prompt.md"
    prompt_file.write_text("# Test Prompt\n\nDo the thing.\n")

    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()

    monkeypatch.setattr(executor, "get_repo_root", lambda: tmp_path)
    monkeypatch.setattr(executor, "get_cli_logs_dir", lambda _repo_root: logs_dir)
    monkeypatch.setattr(models, "_resolve_router_command", lambda *_args, **_kwargs: None)

    return tmp_path, logs_dir, prompt_file


@pytest.fixture()
def loop_state_dir(tmp_path, monkeypatch):
    state_dir = tmp_path / "loop-state"
    state_dir.mkdir()
    monkeypatch.setattr(executor, "get_loop_state_dir", lambda: state_dir)
    monkeypatch.setattr(loop, "get_loop_state_dir", lambda: state_dir)
    return state_dir


def _reasoning_value(command: list[str]) -> str:
    joined = " ".join(command)
    if 'model_reasoning_effort="high"' in joined:
        return "high"
    if 'model_reasoning_effort="xhigh"' in joined:
        return "xhigh"
    return ""




SYNTHETIC_MODELS = {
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


def test_synthetic_model_specs_are_opencode_provider_refs():
    for shorthand, (model_id, _opencode_ref) in SYNTHETIC_MODELS.items():
        # MODEL_SPECS only holds canonical entries; aliases (deepseek) resolve
        # to their base spec exactly as get_cli_info does at runtime.
        base = executor._canonical_model(shorthand)
        assert executor.MODEL_SPECS[base]["model_id"] == model_id
        assert executor.MODEL_SPECS[base]["default_cli"] == "opencode"
        assert executor.MODEL_SPECS[base]["supports_codex_reasoning"] is False


def test_synthetic_models_build_opencode_commands(no_router, tmp_path, monkeypatch):
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")

    for shorthand, (model_id, opencode_ref) in SYNTHETIC_MODELS.items():
        info = executor.get_cli_info(shorthand, repo_root=tmp_path)
        assert info["selected_cli"] == "opencode"
        assert info["model_id"] == model_id
        assert info["command"] == ["opencode", "run", "--format", "json", "-m", opencode_ref, "--pure", "--agent", "build"]
        assert info["env"] == {}


def test_synthetic_models_require_api_key(no_router, tmp_path, monkeypatch):
    monkeypatch.delenv("SYNTHETIC_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="SYNTHETIC_API_KEY is required"):
        executor.get_cli_info("synthetic", repo_root=tmp_path)


def test_deepseek_shorthands_build_opencode_commands(no_router, tmp_path, monkeypatch):
    """syn-ds41-flash and deepseek both build byte-identical DeepSeek V4.1 Flash commands."""
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    expected_command = [
        "opencode",
        "run",
        "--format",
        "json",
        "-m",
        "synthetic/hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
        "--pure",
        "--agent",
        "build",
    ]
    for shorthand in ("syn-ds41-flash", "deepseek"):
        info = executor.get_cli_info(shorthand, repo_root=tmp_path)
        assert info["selected_cli"] == "opencode", shorthand
        assert info["model_id"] == "synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214", shorthand
        assert info["command"] == expected_command, shorthand
        assert info["stdin_mode"] == "arg", shorthand


def test_deepseek_shorthands_insert_variant_before_pure(no_router, tmp_path, monkeypatch):
    """--variant low/high/xhigh is inserted before --pure for both DeepSeek shorthands."""
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    for shorthand in ("syn-ds41-flash", "deepseek"):
        for variant in ("low", "high", "xhigh"):
            info = executor.get_cli_info(shorthand, repo_root=tmp_path, variant=variant)
            assert info["command"] == [
                "opencode",
                "run",
                "--format",
                "json",
                "-m",
                "synthetic/hf:deepseek-ai/DeepSeek-V4.1-Flash-1214",
                "--variant",
                variant,
                "--pure",
                "--agent",
                "build",
            ], (shorthand, variant)
            assert info["variant"] == variant, (shorthand, variant)


def test_main_argparse_accepts_synthetic_shorthands(prompt_repo, monkeypatch, capsys):
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    repo_root, _logs_dir, _prompt_file = prompt_repo

    for shorthand, (_model_id, opencode_ref) in SYNTHETIC_MODELS.items():
        monkeypatch.setattr(sys, "argv", ["executor.py", "001", "--model", shorthand])
        executor.main()
        output = json.loads(capsys.readouterr().out)
        assert output["prompts"][0]["cli_command"][5] == opencode_ref

def test_variant_parsing_precedence_over_alias_defaults(no_router, tmp_path):
    info_default = executor.get_cli_info("codex-high", repo_root=tmp_path)
    assert _reasoning_value(info_default["command"]) == "high"

    info_override = executor.get_cli_info("codex-high", repo_root=tmp_path, variant="xhigh")
    assert _reasoning_value(info_override["command"]) == "xhigh"

    info_none = executor.get_cli_info("codex-high", repo_root=tmp_path, variant="none")
    assert _reasoning_value(info_none["command"]) == ""


def test_codex_variant_mapping_high_and_xhigh(no_router, tmp_path):
    high_info = executor.get_cli_info("codex", repo_root=tmp_path, variant="high")
    xhigh_info = executor.get_cli_info("codex", repo_root=tmp_path, variant="xhigh")

    assert _reasoning_value(high_info["command"]) == "high"
    assert _reasoning_value(xhigh_info["command"]) == "xhigh"

@pytest.mark.parametrize("alias,slug", [
    ("sol", "gpt-6.2-sol"),
    ("luna", "gpt-6-luna"),
    ("astra", "gpt-6.3-astra"),
])
def test_gpt6_registry_routes(no_router, tmp_path, alias, slug):
    info = executor.get_cli_info(alias, repo_root=tmp_path)
    assert info["selected_cli"] == "codex"
    assert info["model_id"] == f"openai:{slug}"
    cmd = info["command"]
    assert cmd[cmd.index("-m") + 1] == slug
    # gpt-6.2/6.3 tiers reject Daybreak; older tiers must not get the override.
    assert (cmd[-2:] == ["-c", "daybreak=false"]) == slug.startswith(("gpt-6.2-", "gpt-6.3-"))


def test_opus_alias_uses_claude_codes_current_model(no_router, tmp_path, monkeypatch):
    monkeypatch.setattr(models, "_require_claude_cli", lambda: None)
    info = executor.get_cli_info("cc-opus", repo_root=tmp_path)
    assert info["model_id"] == "anthropic:opus"
    assert info["command"][-2:] == ["--model", "opus"]


def test_opencode_command_includes_variant_when_requested(no_router, tmp_path):
    info = executor.get_cli_info("codex", repo_root=tmp_path, cli_override="opencode", variant="high")

    assert info["selected_cli"] == "opencode"
    assert info["command"][:4] == ["opencode", "run", "--format", "json"]
    assert "--variant" in info["command"]
    assert info["command"][info["command"].index("--variant") + 1] == "high"


def test_explicit_cli_opencode_respected_for_supported_model(no_router, tmp_path):
    info = executor.get_cli_info("gpt52-high", repo_root=tmp_path, cli_override="opencode")

    assert info["selected_cli"] == "opencode"
    assert info["command"][0] == "opencode"


def _agy_expected(display_name):
    """Return the expected agy argv for a given display name."""
    return [
        "agy", "--model", display_name,
        "--dangerously-skip-permissions",
        "--print-timeout", "60m",
        "--output-format", "stream-json",
        "--print",
    ]


def test_agy_cli_override_for_google_models(no_router, tmp_path):
    info = executor.get_cli_info("gemini", repo_root=tmp_path, cli_override="agy")

    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["command"] == _agy_expected("Gemini 3.8 Flash (High)")

    flash_info = executor.get_cli_info("gemini3flash", repo_root=tmp_path, cli_override="agy")
    assert flash_info["selected_cli"] == "agy"
    assert flash_info["command"] == _agy_expected("Gemini 3.5 Flash (Medium)")

    pro_info = executor.get_cli_info("gemini31pro", repo_root=tmp_path, cli_override="antigravity")
    assert pro_info["selected_cli"] == "agy"
    assert pro_info["command"] == _agy_expected("Gemini 3.1 Pro (High)")


@pytest.mark.parametrize("shorthand,tier", [
    ("argon", "High"), ("argon-high", "High"),
    ("argon-medium", "Medium"), ("argon-low", "Low"),
])
@pytest.mark.parametrize("cli_override", [None, "agy"])
def test_argon_exact_argv_without_router(no_router, tmp_path, shorthand, tier, cli_override):
    info = executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["model_id"] == f"google:gemini-4-argon-{tier.lower()}"
    assert info["command"] == ["agy", "--model", f"Gemini 4 Argon ({tier})",
                               "--dangerously-skip-permissions", "--print-timeout", "60m",
                               "--output-format", "stream-json", "--print"]
    timed = executor.get_cli_info(shorthand, repo_root=tmp_path, agy_print_timeout="15m")
    assert timed["command"][5] == "15m"
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, variant="medium")


@pytest.mark.parametrize("shorthand", ["argon", "argon-high", "argon-medium", "argon-low"])
@pytest.mark.parametrize("cli_override", ["gemini", "opencode", "codex"])
def test_argon_rejects_unverified_cli_overrides(no_router, tmp_path, shorthand, cli_override):
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)


@pytest.mark.parametrize("shorthand,tier", [
    ("carbon", "High"), ("carbon-high", "High"),
    ("carbon-medium", "Medium"), ("carbon-low", "Low"),
])
@pytest.mark.parametrize("cli_override", [None, "agy"])
def test_carbon_exact_argv_without_router(no_router, tmp_path, shorthand, tier, cli_override):
    info = executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["model_id"] == f"google:gemini-4-carbon-{tier.lower()}"
    assert info["command"] == ["agy", "--model", f"Gemini 4 Carbon ({tier})",
                               "--dangerously-skip-permissions", "--print-timeout", "60m",
                               "--output-format", "stream-json", "--print"]
    timed = executor.get_cli_info(shorthand, repo_root=tmp_path, agy_print_timeout="15m")
    assert timed["command"][5] == "15m"
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, variant="medium")


@pytest.mark.parametrize("shorthand", ["carbon", "carbon-high", "carbon-medium", "carbon-low"])
@pytest.mark.parametrize("cli_override", ["gemini", "opencode", "codex"])
def test_carbon_rejects_unverified_cli_overrides(no_router, tmp_path, shorthand, cli_override):
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)


@pytest.mark.parametrize("shorthand,tier", [
    ("hydrogen", "High"), ("hydrogen-high", "High"), ("hydrogen-xhigh", "XHigh"),
    ("hydrogen-medium", "Medium"), ("hydrogen-low", "Low"),
])
@pytest.mark.parametrize("cli_override", [None, "agy"])
def test_hydrogen_exact_argv_without_router(no_router, tmp_path, shorthand, tier, cli_override):
    info = executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["model_id"] == f"google:gemini-4-hydrogen-{tier.lower()}"
    assert info["command"] == ["agy", "--model", f"Gemini 4 Hydrogen ({tier})",
                               "--dangerously-skip-permissions", "--print-timeout", "60m",
                               "--output-format", "stream-json", "--print"]
    timed = executor.get_cli_info(shorthand, repo_root=tmp_path, agy_print_timeout="15m")
    assert timed["command"][5] == "15m"
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, variant="medium")


@pytest.mark.parametrize("shorthand", ["hydrogen", "hydrogen-xhigh", "hydrogen-high", "hydrogen-medium", "hydrogen-low"])
@pytest.mark.parametrize("cli_override", ["gemini", "opencode", "codex"])
def test_hydrogen_rejects_unverified_cli_overrides(no_router, tmp_path, shorthand, cli_override):
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)


@pytest.mark.parametrize("shorthand,tier", [
    ("neon", "High"), ("neon-high", "High"), ("neon-xhigh", "XHigh"),
    ("neon-medium", "Medium"), ("neon-low", "Low"),
])
@pytest.mark.parametrize("cli_override", [None, "agy"])
def test_neon_exact_argv_without_router(no_router, tmp_path, shorthand, tier, cli_override):
    info = executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["model_id"] == f"google:gemini-4-neon-{tier.lower()}"
    assert info["command"] == ["agy", "--model", f"Gemini 4 Neon ({tier})",
                               "--dangerously-skip-permissions", "--print-timeout", "60m",
                               "--output-format", "stream-json", "--print"]
    timed = executor.get_cli_info(shorthand, repo_root=tmp_path, agy_print_timeout="15m")
    assert timed["command"][5] == "15m"
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, variant="medium")


@pytest.mark.parametrize("shorthand", ["neon", "neon-xhigh", "neon-high", "neon-medium", "neon-low"])
@pytest.mark.parametrize("cli_override", ["gemini", "opencode", "codex"])
def test_neon_rejects_unverified_cli_overrides(no_router, tmp_path, shorthand, cli_override):
    with pytest.raises(ValueError, match="not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override=cli_override)


def test_agy_cli_override_for_gemini37_models(no_router, tmp_path):
    """--cli agy on gemini37 shorthands produces byte-exact agy commands."""
    info = executor.get_cli_info("gemini37", repo_root=tmp_path, cli_override="agy")
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["command"] == _agy_expected("Gemini 3.8 Flash (High)")

    info_high = executor.get_cli_info("gemini37-high", repo_root=tmp_path, cli_override="agy")
    assert info_high["selected_cli"] == "agy"
    assert info_high["command"] == _agy_expected("Gemini 3.8 Flash (High)")

    info_medium = executor.get_cli_info("gemini37-medium", repo_root=tmp_path, cli_override="agy")
    assert info_medium["selected_cli"] == "agy"
    assert info_medium["command"] == _agy_expected("Gemini 3.8 Flash (Medium)")

    info_low = executor.get_cli_info("gemini37-low", repo_root=tmp_path, cli_override="agy")
    assert info_low["selected_cli"] == "agy"
    assert info_low["command"] == _agy_expected("Gemini 3.8 Flash (Low)")


def test_gemini_cli_override_for_gemini37_models(no_router, tmp_path):
    """--cli gemini on gemini37 shorthands produces legacy gemini commands."""
    info = executor.get_cli_info("gemini37", repo_root=tmp_path, cli_override="gemini")
    assert info["selected_cli"] == "gemini"
    assert info["stdin_mode"] == "arg"
    assert info["command"] == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    info_high = executor.get_cli_info("gemini37-high", repo_root=tmp_path, cli_override="gemini")
    assert info_high["selected_cli"] == "gemini"
    assert info_high["command"] == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    info_medium = executor.get_cli_info("gemini37-medium", repo_root=tmp_path, cli_override="gemini")
    assert info_medium["selected_cli"] == "gemini"
    assert info_medium["command"] == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]

    info_low = executor.get_cli_info("gemini37-low", repo_root=tmp_path, cli_override="gemini")
    assert info_low["selected_cli"] == "gemini"
    assert info_low["command"] == ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]


def test_legacy_gemini_cli_override_still_works(no_router, tmp_path):
    info = executor.get_cli_info("gemini31pro", repo_root=tmp_path, cli_override="gemini")

    assert info["selected_cli"] == "gemini"
    assert info["stdin_mode"] == "arg"
    assert info["command"] == ["gemini", "-y", "-m", "gemini-3.1-pro-preview", "-p"]


def test_router_selected_agy_uses_executor_mapping(tmp_path, monkeypatch):
    monkeypatch.setattr(
        models,
        "_resolve_router_command",
        lambda *_args, **_kwargs: ("agy", "google:gemini-2.5-pro", ["agy", "--model", "Gemini 3.1 Pro (High)", "--dangerously-skip-permissions", "--print"]),
    )

    info = executor.get_cli_info("gemini-high", repo_root=tmp_path)
    assert info["selected_cli"] == "agy"
    assert info["stdin_mode"] == "arg"
    assert info["command"] == _agy_expected("Gemini 3.1 Pro (High)")

def test_explicit_cli_opencode_errors_for_unsupported_model(no_router, tmp_path):
    with pytest.raises(ValueError, match="--cli opencode is not supported with --model gemini"):
        executor.get_cli_info("gemini", repo_root=tmp_path, cli_override="opencode")


def test_gemini_and_agy_default_to_antigravity_38_high(no_router, tmp_path):
    """Bare `gemini` and `agy` run Gemini 3.8 Flash (High) through agy by default."""
    expected = _agy_expected("Gemini 3.8 Flash (High)")
    for shorthand in ("gemini", "agy", "gemini37"):
        info = executor.get_cli_info(shorthand, repo_root=tmp_path)
        assert info["selected_cli"] == "agy", shorthand
        assert info["stdin_mode"] == "arg", shorthand
        assert info["command"] == expected, shorthand
        assert info["model_id"] == "google:gemini-3.8-flash", shorthand


def test_gemini_and_agy_cli_gemini_override_use_38_flash(no_router, tmp_path):
    """--cli gemini on bare `gemini`/`agy` yields the legacy command with gemini-3.8-flash."""
    expected = ["gemini", "-y", "-m", "gemini-3.8-flash", "-p"]
    for shorthand in ("gemini", "agy"):
        info = executor.get_cli_info(shorthand, repo_root=tmp_path, cli_override="gemini")
        assert info["selected_cli"] == "gemini", shorthand
        assert info["stdin_mode"] == "arg", shorthand
        assert info["command"] == expected, shorthand


def test_agy_shorthand_cli_overrides_match_gemini(no_router, tmp_path):
    expected = _agy_expected("Gemini 3.8 Flash (High)")
    for override in ("agy", "antigravity"):
        info = executor.get_cli_info("agy", repo_root=tmp_path, cli_override=override)
        assert info["selected_cli"] == "agy", override
        assert info["command"] == expected, override

    with pytest.raises(ValueError, match="--cli opencode is not supported with --model agy"):
        executor.get_cli_info("agy", repo_root=tmp_path, cli_override="opencode")


def test_gemini3flash_still_targets_3_flash_preview(no_router, tmp_path):
    """Regression guard: retargeting bare `gemini` must not touch gemini3flash."""
    info = executor.get_cli_info("gemini3flash", repo_root=tmp_path, cli_override="gemini")
    assert info["command"] == ["gemini", "-y", "-m", "gemini-3-flash-preview", "-p"]
    assert info["model_id"] == "google:gemini-3-flash-preview"


def test_explicit_cli_override_takes_precedence_over_router_default(tmp_path, monkeypatch):
    monkeypatch.setattr(
        models,
        "_resolve_router_command",
        lambda *_args, **_kwargs: ("codex", "openai:gpt-5.3-codex", ["codex", "exec", "--approve-for-me"]),
    )

    info = executor.get_cli_info("codex", repo_root=tmp_path, cli_override="opencode", variant="high")
    assert info["selected_cli"] == "opencode"
    assert info["model_id"] == "openai:gpt-5.3-codex"
    assert info["command"][:4] == ["opencode", "run", "--format", "json"]
    assert "--variant" in info["command"]
    assert info["command"][info["command"].index("--variant") + 1] == "high"
    assert "via OpenCode" in info["display"]


def test_default_router_selection_unchanged_without_cli_override(tmp_path, monkeypatch):
    monkeypatch.setattr(
        models,
        "_resolve_router_command",
        lambda *_args, **_kwargs: ("opencode", "openai:gpt-5.3-codex", ["opencode", "run", "--format", "json"]),
    )

    info = executor.get_cli_info("codex", repo_root=tmp_path)
    assert info["selected_cli"] == "opencode"
    assert info["command"][:4] == ["opencode", "run", "--format", "json"]


def test_legacy_aliases_remain_backward_compatible(no_router, tmp_path):
    codex_alias = executor.get_cli_info("codex-xhigh", repo_root=tmp_path)
    gpt_alias = executor.get_cli_info("gpt52-high", repo_root=tmp_path)

    assert codex_alias["command"][0:3] == ["codex", "exec", "--approve-for-me"]
    assert _reasoning_value(codex_alias["command"]) == "xhigh"

    assert gpt_alias["command"][0:5] == ["codex", "exec", "--approve-for-me", "-m", "gpt-5.2"]
    assert _reasoning_value(gpt_alias["command"]) == "high"


def test_invalid_variant_combinations_error_actionably(no_router, tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="Codex supports high/xhigh only"):
        executor.get_cli_info("codex", repo_root=tmp_path, variant="medium")

    monkeypatch.setattr(executor.shutil, "which", lambda name: "/usr/bin/claude" if name == "claude" else None)
    with pytest.raises(ValueError, match="is not supported with --model cc-sonnet"):
        executor.get_cli_info("cc-sonnet", repo_root=tmp_path, variant="high")


def test_main_info_only_honors_explicit_variant_precedence(prompt_repo, monkeypatch, capsys):
    argv = [
        "executor.py",
        "001",
        "--model",
        "codex-high",
        "--variant",
        "none",
    ]
    monkeypatch.setattr(sys, "argv", argv)

    executor.main()
    parsed = json.loads(capsys.readouterr().out)

    assert parsed["model"] == "codex-high"
    assert parsed["selected_cli"] == "codex"
    assert parsed["variant"] is None
    assert _reasoning_value(parsed["cli_command"]) == ""


def test_main_run_smoke_renders_codex_variant_command(prompt_repo, monkeypatch, capsys):
    _repo_root, _logs_dir, _prompt_file = prompt_repo
    captured = {}

    def fake_run_cli(cli_info, content, cwd, log_file):
        captured["command"] = list(cli_info["command"])
        Path(log_file).write_text("ok\n")
        return {"status": "completed", "exit_code": 0, "log": str(log_file)}

    monkeypatch.setattr(executor, "run_cli", fake_run_cli)
    argv = [
        "executor.py",
        "001",
        "--model",
        "codex",
        "--variant",
        "high",
        "--run",
    ]
    monkeypatch.setattr(sys, "argv", argv)

    executor.main()
    parsed = json.loads(capsys.readouterr().out)

    assert parsed["selected_cli"] == "codex"
    assert _reasoning_value(captured["command"]) == "high"
    assert parsed["prompts"][0]["execution"]["status"] == "completed"


def test_main_run_smoke_renders_opencode_variant_command(prompt_repo, monkeypatch, capsys):
    _repo_root, _logs_dir, _prompt_file = prompt_repo
    captured = {}

    def fake_run_cli(cli_info, content, cwd, log_file):
        captured["command"] = list(cli_info["command"])
        Path(log_file).write_text("ok\n")
        return {"status": "completed", "exit_code": 0, "log": str(log_file)}

    monkeypatch.setattr(executor, "run_cli", fake_run_cli)
    argv = [
        "executor.py",
        "001",
        "--model",
        "codex",
        "--cli",
        "opencode",
        "--variant",
        "medium",
        "--run",
    ]
    monkeypatch.setattr(sys, "argv", argv)

    executor.main()
    parsed = json.loads(capsys.readouterr().out)

    assert parsed["selected_cli"] == "opencode"
    assert captured["command"][0:4] == ["opencode", "run", "--format", "json"]
    assert "--variant" in captured["command"]
    assert captured["command"][captured["command"].index("--variant") + 1] == "medium"
    assert parsed["prompts"][0]["execution"]["status"] == "completed"


def test_loop_background_propagates_cli_and_variant_flags(tmp_path, loop_state_dir, monkeypatch):
    log_dir = tmp_path / "logs"
    log_dir.mkdir()

    captured = {}

    class DummyProc:
        pid = 4242

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = cmd
        stdout_handle = kwargs.get("stdout")
        if stdout_handle:
            stdout_handle.write("fake popen output\n")
            stdout_handle.close()
        return DummyProc()

    monkeypatch.setattr(executor.subprocess, "Popen", fake_popen)

    executor.run_verification_loop_background(
        cli_info={"command": ["codex"], "env": {}, "stdin_mode": "dash"},
        original_content="# Test\n\nDo the thing.\n",
        cwd=str(tmp_path),
        log_dir=log_dir,
        prompt_number="001",
        model="codex",
        max_iterations=3,
        completion_marker="VERIFICATION_COMPLETE",
        execution_timestamp="20260119-150550",
        worktree_path=None,
        branch_name=None,
        cli_override="opencode",
        variant="none",
    )

    cmd = captured["cmd"]
    assert "--cli" in cmd
    assert cmd[cmd.index("--cli") + 1] == "opencode"
    assert "--variant" in cmd
    assert cmd[cmd.index("--variant") + 1] == "none"

EXPECTED_MODEL_KEYS = [
    "claude",
    "cc-sonnet",
    "cc-opus",
    "opus56",
    "sonnet56",
    "fable",
    "fable52",
    "fable51",
    "codex",
    "codex-spark",
    "codex-high",
    "codex-xhigh",
    "sol",
    "terra",
    "luna",
    "astra",
    "gpt54",
    "gpt54-high",
    "gpt54-xhigh",
    "gpt55",
    "gpt55-high",
    "gpt55-xhigh",
    "gpt52",
    "gpt52-high",
    "gpt52-xhigh",
    "gemini",
    "gemini-high",
    "gemini-xhigh",
    "gemini25pro",
    "gemini25flash",
    "gemini25lite",
    "gemini3flash",
    "gemini3pro",
    "gemini31pro",
    "gemini37",
    "gemini37-high",
    "gemini37-medium",
    "gemini37-low",
    "argon",
    "argon-high",
    "argon-medium",
    "argon-low",
    "carbon",
    "carbon-high",
    "carbon-medium",
    "carbon-low",
    "hydrogen",
    "hydrogen-xhigh",
    "hydrogen-high",
    "hydrogen-medium",
    "hydrogen-low",
    "neon",
    "neon-xhigh",
    "neon-high",
    "neon-medium",
    "neon-low",
    "agy",
    "zai",
    "glm5",
    "glm52",
    "glm53",
    "flash",
    "glm53-flash",
    "kimi",
    "synthetic",
    "syn-flash",
    "syn-kimi",
    "syn-qwen",
    "syn-qwen38",
    "syn-inkling",
    "synthetic-fast",
    "syn-flash-fast",
    "syn-kimi-fast",
    "syn-qwen-fast",
    "syn-qwen38-fast",
    "syn-inkling-fast",
    "syn-large-text",
    "syn-small-text",
    "syn-large-vision",
    "syn-small-vision",
    "syn-large-text-fast",
    "syn-small-text-fast",
    "syn-large-vision-fast",
    "syn-small-vision-fast",
    "syn-ergo-fast",
    "syn-glm53-fast",
    "syn-glm53-flash-fast",
    "syn-ds41-flash-fast",
    "syn-ergo",
    "syn-glm53",
    "syn-glm53-flash",
    "syn-ds41-flash",
    "deepseek",
    "opencode",
    "local",
    "qwen",
    "devstral",
    "glm-local",
    "qwen-small",
    "qwen36",
    "qwen36-27b",
]


def test_registry_contains_exact_model_key_list():
    assert list(executor.MODEL_CHOICES) == EXPECTED_MODEL_KEYS
    assert list(executor.LEGACY_MODEL_DISPLAY) == EXPECTED_MODEL_KEYS


def test_registry_models_have_required_fields():
    required = executor._REQUIRED_MODEL_FIELDS
    for key in EXPECTED_MODEL_KEYS:
        model = executor.MODEL_REGISTRY_BY_NAME[key]
        assert required <= set(model), key
        assert isinstance(model["routing"], dict)
        assert isinstance(model["docs"], dict)
        assert isinstance(model["command"], list)
        assert all(isinstance(item, str) for item in model["command"])
        assert isinstance(model["env"], dict)
        assert model["stdin_mode"] in executor._ALLOWED_STDIN_MODES


def test_default_runtime_uses_registry_command_env_and_stdin(no_router, tmp_path, monkeypatch):
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    monkeypatch.setattr(models, "_require_claude_cli", lambda: None)

    for key in executor.MODEL_CHOICES:
        info = executor.get_cli_info(key, repo_root=tmp_path)
        model = executor.MODEL_REGISTRY_BY_NAME[key]
        assert info["command"] == model["command"], key
        assert info["env"] == model["env"], key
        assert info["stdin_mode"] == model["stdin_mode"], key


def test_main_argparse_accepts_every_registry_key(monkeypatch):
    import argparse as _argparse

    real_parse = _argparse.ArgumentParser.parse_args

    def capture(self, *args, **kwargs):
        namespace = real_parse(self, *args, **kwargs)
        raise SystemExit((0, namespace.model))

    monkeypatch.setattr(_argparse.ArgumentParser, "parse_args", capture)

    for key in executor.MODEL_CHOICES:
        monkeypatch.setattr(sys, "argv", ["executor.py", "--model", key])
        with pytest.raises(SystemExit) as exc:
            executor.main()
        assert exc.value.code == (0, key)


def test_main_argparse_rejects_unknown_model(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["executor.py", "--model", "not-a-model"])
    with pytest.raises(SystemExit) as exc:
        executor.main()
    assert exc.value.code == 2


def test_model_registry_loads_when_cwd_is_not_repo_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _registry, by_name = executor._load_model_registry()
    assert list(by_name) == EXPECTED_MODEL_KEYS
    assert by_name["glm5"]["model_id"] == "zai:glm-5.3"
    assert by_name["glm52"]["model_id"] == "zai:glm-5.2"
    assert by_name["glm53"]["model_id"] == "zai:glm-5.3"
    assert by_name["flash"]["model_id"] == "zai:glm-5.3-flash"
    assert by_name["glm53-flash"]["model_id"] == "zai:glm-5.3-flash"


def test_flash_shorthands_generate_opencode_glm53_flash_command(no_router, tmp_path):
    """flash and glm53-flash both run GLM-5.3-Flash via OpenCode with the lean build agent."""
    expected_command = [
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
    for shorthand in ("flash", "glm53-flash"):
        info = executor.get_cli_info(shorthand, repo_root=tmp_path)
        assert info["selected_cli"] == "opencode", shorthand
        assert info["model_id"] == "zai:glm-5.3-flash", shorthand
        assert info["command"] == expected_command, shorthand
        assert info["stdin_mode"] == "arg", shorthand


def test_syn_glm53_generates_synthetic_opencode_command(no_router, tmp_path, monkeypatch):
    """syn-glm53 runs Synthetic GLM-5.3 via OpenCode, by default and with explicit --cli opencode."""
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    expected_command = [
        "opencode",
        "run",
        "--format",
        "json",
        "-m",
        "synthetic/hf:zai-org/GLM-5.3",
        "--pure",
        "--agent",
        "build",
    ]
    for cli_override in (None, "opencode"):
        info = executor.get_cli_info("syn-glm53", repo_root=tmp_path, cli_override=cli_override)
        assert info["selected_cli"] == "opencode", cli_override
        assert info["model_id"] == "synthetic:hf:zai-org/GLM-5.3", cli_override
        assert info["command"] == expected_command, cli_override
        assert info["stdin_mode"] == "arg", cli_override

    # Z.AI glm53 and Synthetic Flash stay on their own routes.
    assert executor.get_cli_info("glm53", repo_root=tmp_path)["model_id"] == "zai:glm-5.3"
    flash = executor.get_cli_info("syn-glm53-flash", repo_root=tmp_path)
    assert flash["model_id"] == "synthetic:hf:zai-org/GLM-5.3-Flash"

@pytest.mark.parametrize("shorthand", ["syn-glm53", "syn-ergo", "syn-qwen38", "syn-inkling", *[m for m in EXPECTED_MODEL_KEYS if m.endswith("-fast")]])

@pytest.mark.parametrize("variant", ["low", "medium", "high", "xhigh", "max"])
def test_synthetic_rejects_unverified_reasoning_overrides(no_router, tmp_path, monkeypatch, shorthand, variant):
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    with pytest.raises(ValueError, match="[Uu]nsupported|not supported"):
        executor.get_cli_info(shorthand, repo_root=tmp_path, variant=variant)


def test_syn_glm53_none_omits_override_and_preserves_other_models(no_router, tmp_path, monkeypatch):
    monkeypatch.setenv("SYNTHETIC_API_KEY", "test-key")
    info = executor.get_cli_info("syn-glm53", repo_root=tmp_path, variant="none")
    assert info["variant"] is None
    assert "--variant" not in info["command"]
    assert "synthetic/hf:zai-org/GLM-5.3" in info["command"]
    flash = executor.get_cli_info("syn-glm53-flash", repo_root=tmp_path, variant="medium")
    assert flash["command"][flash["command"].index("--variant") + 1] == "medium"


def test_synthetic_missing_key_guidance_includes_all_registered_shorthands(no_router, tmp_path, monkeypatch):
    monkeypatch.delenv("SYNTHETIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError) as error:
        executor.get_cli_info("syn-glm53", repo_root=tmp_path)
    message = str(error.value)
    assert "SYNTHETIC_API_KEY" in message
    shorthands = message.split("--model ", 1)[1].rstrip(".").split(", ")
    assert "syn-glm53" in shorthands
    assert set(shorthands) == executor.SYNTHETIC_MODEL_SHORTHANDS
