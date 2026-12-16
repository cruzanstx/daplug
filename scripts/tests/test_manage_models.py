#!/usr/bin/env python3
"""Tests for the model registry generator."""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = REPO_ROOT / "scripts" / "manage-models.py"
spec = importlib.util.spec_from_file_location("manage_models", MODULE_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Unable to load manage-models from {MODULE_PATH}")
manage_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manage_models)


def copy_model_targets(tmp_path: Path) -> Path:
    root = tmp_path / "plugin"
    for relative, _updater in manage_models.TARGETS:
        source = REPO_ROOT / relative
        dest = root / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
    scripts_dir = root / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / "scripts" / "models.json", scripts_dir / "models.json")
    return root


def test_models_json_loads_and_has_required_fields():
    registry = manage_models.load_registry(REPO_ROOT)
    assert registry["schema_version"] == 1
    assert len(registry["models"]) >= 41
    for model in registry["models"]:
        assert manage_models.REQUIRED_MODEL_FIELDS <= set(model)
        assert manage_models.REQUIRED_DOC_FIELDS <= set(model["docs"])
        assert isinstance(model["command"], list)
        assert all(isinstance(item, str) for item in model["command"])
        assert isinstance(model["env"], dict)
        assert all(isinstance(key, str) and isinstance(value, str) for key, value in model["env"].items())
        assert model["stdin_mode"] in manage_models.ALLOWED_STDIN_MODES


def test_default_command_builder_matches_registry_commands():
    registry = manage_models.load_registry(REPO_ROOT)
    for model in registry["models"]:
        command = manage_models.default_command(
            model["default_cli"],
            model["model_id"],
            model["codex_profile"],
            model["claude_model_flag"],
            model["default_variant"],
        )
        assert command == model["command"], model["name"]
        assert manage_models.command_env(model["default_cli"], command) == model["env"], model["name"]
        assert manage_models.stdin_mode_for_cli(model["default_cli"]) == model["stdin_mode"], model["name"]


def test_agy_commands_are_unattended_but_legacy_gemini_commands_are_not():
    registry = manage_models.load_registry(REPO_ROOT)

    for model in registry["models"]:
        command = manage_models.default_command(
            model["default_cli"],
            model["model_id"],
            model["codex_profile"],
            model["claude_model_flag"],
            model["default_variant"],
        )
        if model["default_cli"] == "agy":
            assert "--dangerously-skip-permissions" in command
            assert command.index("--dangerously-skip-permissions") < command.index("--print")
        elif model["default_cli"] == "gemini":
            assert "--dangerously-skip-permissions" not in command


def test_generate_is_idempotent_on_temp_copy(tmp_path: Path):
    root = copy_model_targets(tmp_path)
    manage_models.generate_models(root, write=True)
    before = {path: path.read_text() for path, _new in manage_models.render_all(root).items()}
    changed = manage_models.generate_models(root, write=True)
    after = {path: path.read_text() for path in before}
    assert changed == []
    assert after == before


def test_check_detects_and_repairs_generated_drift(tmp_path: Path):
    root = copy_model_targets(tmp_path)
    manage_models.generate_models(root, write=True)
    assert manage_models.check_models(root) is True

    run_prompt = root / "commands" / "run-prompt.md"
    run_prompt.write_text(run_prompt.read_text().replace("synthetic, ", "", 1))

    assert manage_models.check_models(root) is False
    manage_models.generate_models(root, write=True)
    assert manage_models.check_models(root) is True


def test_flash_and_glm53_flash_registry_entries(tmp_path: Path):
    """flash and its versioned alias glm53-flash are registered with identical GLM-5.3-Flash routing."""
    registry = manage_models.load_registry(REPO_ROOT)
    by_name = {model["name"]: model for model in registry["models"]}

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
    expected_routing = {
        "cli_overrides": ["opencode"],
        "force_direct_opencode": True,
        "google": False,
        "synthetic": False,
    }
    for name in ("flash", "glm53-flash"):
        assert name in by_name, name
        entry = by_name[name]
        assert entry["model_id"] == "zai:glm-5.3-flash", name
        assert entry["default_cli"] == "opencode", name
        assert entry["supports_codex_reasoning"] is False, name
        assert entry["command"] == expected_command, name
        assert entry["routing"] == expected_routing, name
        assert entry["docs"]["family"] == "Z.AI / OpenCode", name
        assert manage_models.default_command(
            entry["default_cli"],
            entry["model_id"],
            entry["codex_profile"],
            entry["claude_model_flag"],
            entry["default_variant"],
        ) == expected_command, name

    assert by_name["glm53-flash"]["alias_of"] == "flash"
    assert by_name["glm53"]["model_id"] == "zai:glm-5.3"


def test_syn_glm53_flash_registry_entry(tmp_path: Path):
    """syn-glm53-flash routes to Synthetic's hf:zai-org/GLM-5.3-Flash via direct OpenCode."""
    registry = manage_models.load_registry(REPO_ROOT)
    by_name = {model["name"]: model for model in registry["models"]}

    expected_command = [
        "opencode",
        "run",
        "--format",
        "json",
        "-m",
        "synthetic/hf:zai-org/GLM-5.3-Flash",
        "--pure",
        "--agent",
        "build",
    ]
    expected_routing = {
        "cli_overrides": ["opencode"],
        "force_direct_opencode": True,
        "google": False,
        "synthetic": True,
    }

    assert "syn-glm53-flash" in by_name
    entry = by_name["syn-glm53-flash"]
    assert entry["model_id"] == "synthetic:hf:zai-org/GLM-5.3-Flash"
    assert entry["default_cli"] == "opencode"
    assert entry["supports_codex_reasoning"] is False
    assert entry["alias_of"] is None
    assert entry["command"] == expected_command
    assert entry["routing"] == expected_routing
    assert entry["docs"]["family"] == "Synthetic"
    assert manage_models.default_command(
        entry["default_cli"],
        entry["model_id"],
        entry["codex_profile"],
        entry["claude_model_flag"],
        entry["default_variant"],
    ) == expected_command

    # Z.AI GLM-5.3-Flash shorthands stay on the Coding Plan route.
    for name in ("flash", "glm53-flash"):
        assert by_name[name]["model_id"] == "zai:glm-5.3-flash", name
        assert by_name[name]["routing"]["synthetic"] is False, name

    # Generic Synthetic defaults remain GLM-5.2 / GLM-4.7-Flash.
    assert by_name["synthetic"]["model_id"] == "synthetic:syn:large:text"
    assert by_name["syn-flash"]["model_id"] == "synthetic:syn:small:text"


def test_syn_ds41_flash_and_deepseek_registry_entries(tmp_path: Path):
    """syn-ds41-flash and its everyday alias deepseek register DeepSeek V4.1 Flash on Synthetic."""
    registry = manage_models.load_registry(REPO_ROOT)
    by_name = {model["name"]: model for model in registry["models"]}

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
    expected_routing = {
        "cli_overrides": ["opencode"],
        "force_direct_opencode": True,
        "google": False,
        "synthetic": True,
    }

    for name in ("syn-ds41-flash", "deepseek"):
        assert name in by_name, name
        entry = by_name[name]
        assert entry["model_id"] == "synthetic:hf:deepseek-ai/DeepSeek-V4.1-Flash-1214", name
        assert entry["default_cli"] == "opencode", name
        assert entry["supports_codex_reasoning"] is False, name
        assert entry["command"] == expected_command, name
        assert entry["routing"] == expected_routing, name
        assert entry["docs"]["family"] == "Synthetic", name
        assert entry["docs"]["cli_label"] == "opencode", name
        assert manage_models.default_command(
            entry["default_cli"],
            entry["model_id"],
            entry["codex_profile"],
            entry["claude_model_flag"],
            entry["default_variant"],
        ) == expected_command, name

    # Alias relationship: deepseek aliases syn-ds41-flash with identical runtime fields.
    assert by_name["deepseek"]["alias_of"] == "syn-ds41-flash"
    assert by_name["syn-ds41-flash"]["alias_of"] is None
    for field in ("model_id", "default_cli", "command", "routing", "env", "stdin_mode"):
        assert by_name["deepseek"][field] == by_name["syn-ds41-flash"][field], field

    # Placement: both entries sit immediately after syn-glm53-flash so the
    # Synthetic family stays contiguous.
    names = [model["name"] for model in registry["models"]]
    glm53_index = names.index("syn-glm53-flash")
    assert names[glm53_index + 1 : glm53_index + 3] == ["syn-ds41-flash", "deepseek"]

    # Existing Synthetic defaults are unchanged.
    assert by_name["synthetic"]["model_id"] == "synthetic:syn:large:text"
    assert by_name["syn-flash"]["model_id"] == "synthetic:syn:small:text"
    assert by_name["syn-glm53-flash"]["model_id"] == "synthetic:hf:zai-org/GLM-5.3-Flash"


def test_fable51_registry_entry(tmp_path: Path):
    """fable51 pins Fable 5.1 (claude-fable-5-1) via Claude; the floating fable alias is untouched."""
    registry = manage_models.load_registry(REPO_ROOT)
    by_name = {model["name"]: model for model in registry["models"]}

    expected_command = [
        "claude",
        "--print",
        "--no-session-persistence",
        "--output-format",
        "text",
        "--input-format",
        "text",
        "--permission-mode",
        "dontAsk",
        "--model",
        "claude-fable-5-1",
    ]
    expected_routing = {
        "cli_overrides": ["claude"],
        "force_direct_opencode": False,
        "google": False,
        "synthetic": False,
    }

    assert "fable51" in by_name
    entry = by_name["fable51"]
    assert entry["model_id"] == "anthropic:claude-fable-5-1"
    assert entry["claude_model_flag"] == "claude-fable-5-1"
    assert entry["default_cli"] == "claude"
    assert entry["alias_of"] is None
    assert entry["supports_codex_reasoning"] is False
    assert entry["command"] == expected_command
    assert entry["command"][-2:] == ["--model", "claude-fable-5-1"]
    assert entry["routing"] == expected_routing
    assert entry["docs"]["family"] == "Claude"
    assert manage_models.default_command(
        entry["default_cli"],
        entry["model_id"],
        entry["codex_profile"],
        entry["claude_model_flag"],
        entry["default_variant"],
    ) == expected_command

    # Regression guard: the floating `fable` shorthand keeps its routing while its
    # user-facing metadata identifies the model Claude Code currently resolves.
    assert by_name["fable"]["model_id"] == "anthropic:fable"
    assert by_name["fable"]["claude_model_flag"] == "fable"
    assert by_name["fable"]["command"] == expected_command[:-2] + ["--model", "fable"]
    assert "currently Claude Fable 5.2" in by_name["fable"]["docs"]["actual_model"]
    assert "floating" in by_name["fable"]["docs"]["actual_model"]

    # Only one pin spelling exists (no `fable5-1`).
    assert "fable5-1" not in by_name


def test_load_registry_rejects_missing_model_fields(tmp_path: Path):
    root = copy_model_targets(tmp_path)
    registry_path = root / "scripts" / "models.json"
    registry = manage_models.load_registry(root)
    del registry["models"][0]["display"]
    import json
    registry_path.write_text(json.dumps(registry))

    with pytest.raises(manage_models.RegistryError, match="missing fields: display"):
        manage_models.load_registry(root)
