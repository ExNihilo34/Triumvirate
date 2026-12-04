"""1.2.2: Claude Code provider (Anthropic roles on the owner's Claude plan)."""
import json
import subprocess
import types

import pytest

from triumvirate.providers import claude_code_provider as ccp
from triumvirate.providers.base import ProviderError
from triumvirate.runtime import SetupError, claude_code_settings, make_router


def _proc(payload, code=0, err=""):
    out = payload if isinstance(payload, str) else json.dumps(payload)
    return types.SimpleNamespace(stdout=out, stderr=err, returncode=code)


def _provider(monkeypatch, runner):
    monkeypatch.setattr(ccp, "find_executable", lambda configured=None: "claude")
    return ccp.ClaudeCodeProvider(runner=runner)


OK = {"type": "result", "is_error": False, "result": "OK", "stop_reason": "end_turn", "total_cost_usd": 0.01,
      "usage": {"input_tokens": 10, "output_tokens": 3, "cache_read_input_tokens": 5,
                "cache_creation_input_tokens": 2}}


def test_command_env_and_usage(monkeypatch):
    seen = {}

    def runner(cmd, **kw):
        seen["cmd"], seen["kw"] = cmd, kw
        return _proc(OK)

    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-should-not-leak")
    p = _provider(monkeypatch, runner)
    c = p.complete(model="claude-opus-5-5", system="SYS", context="CTX", prompt="DO", history=None,
                   max_output_tokens=4000, effort="minimal")
    cmd, kw = seen["cmd"], seen["kw"]
    assert cmd[1] == "-p" and cmd[cmd.index("--model") + 1] == "claude-opus-5-5"
    assert cmd[cmd.index("--tools") + 1] == "" and cmd[cmd.index("--max-turns") + 1] == "1"
    assert "--no-session-persistence" in cmd and "--strict-mcp-config" in cmd
    assert cmd[cmd.index("--effort") + 1] == "low"
    assert "ANTHROPIC_API_KEY" not in kw["env"] and kw["env"]["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] == "4000"
    assert kw["input"] == "CTX\n\nDO" and "sk-ant" not in " ".join(cmd)
    assert c.text == "OK" and not c.truncated and c.meta["billing"] == "subscription"
    assert (c.usage.input_tokens, c.usage.output_tokens, c.usage.cached_input_tokens,
            c.usage.cache_write_tokens) == (10, 3, 5, 2)


def test_truncation_and_event_array(monkeypatch):
    events = [{"type": "system"}, dict(OK, stop_reason="max_tokens", result="partial")]
    p = _provider(monkeypatch, lambda cmd, **kw: _proc(events))
    c = p.complete(model="m", system="", context="", prompt="x", history=None, max_output_tokens=10)
    assert c.truncated and c.text == "partial"


def test_plan_limit_is_not_retried(monkeypatch):
    calls = []

    def runner(cmd, **kw):
        calls.append(1)
        return _proc({"type": "result", "is_error": True, "result": "Claude usage limit reached. Resets 5pm"}, code=1)

    p = _provider(monkeypatch, runner)
    with pytest.raises(ccp.ClaudeCodeLimit, match="resume"):
        p.complete(model="m", system="", context="", prompt="x", history=None, max_output_tokens=10)
    assert len(calls) == 1


def test_not_signed_in_and_plain_failure(monkeypatch):
    p = _provider(monkeypatch, lambda cmd, **kw: _proc("", code=1, err="Invalid API key - Please run /login"))
    with pytest.raises(ProviderError, match="/login"):
        p.complete(model="m", system="", context="", prompt="x", history=None, max_output_tokens=10)
    p = _provider(monkeypatch, lambda cmd, **kw: _proc("not json", code=2, err="boom"))
    with pytest.raises(ProviderError, match="exit code 2"):
        p.complete(model="m", system="", context="", prompt="x", history=None, max_output_tokens=10)


def test_timeout_becomes_provider_error(monkeypatch):
    def runner(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 1)

    monkeypatch.setattr("triumvirate.providers.base.time.sleep", lambda s: None)
    p = _provider(monkeypatch, runner)
    with pytest.raises(ProviderError, match="timed out"):
        p.complete(model="m", system="", context="", prompt="x", history=None, max_output_tokens=10)


def test_missing_program_is_a_setup_error(cfg, monkeypatch):
    monkeypatch.setattr(ccp, "find_executable", lambda configured=None: None)
    monkeypatch.setenv("TRIUMVIRATE_CLAUDE_CODE", "1")
    for k in ("OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(k, "x")
    with pytest.raises(SetupError, match="claude"):
        make_router(cfg, mock=False)


def test_settings_default_off_and_env_override(cfg, monkeypatch):
    monkeypatch.delenv("TRIUMVIRATE_CLAUDE_CODE", raising=False)
    assert claude_code_settings(cfg)["enabled"] is False
    cfg.raw["claude_code"] = {"enabled": True}
    assert claude_code_settings(cfg)["enabled"] is True
    monkeypatch.setenv("TRIUMVIRATE_CLAUDE_CODE", "0")
    assert claude_code_settings(cfg)["enabled"] is False


def test_router_uses_plan_at_zero_cost_without_anthropic_key(cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(ccp, "find_executable", lambda configured=None: "claude")
    monkeypatch.setattr(ccp.subprocess, "run", lambda cmd, **kw: _proc(OK))
    monkeypatch.setattr("triumvirate.runtime.load_keys", lambda cfg: None)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    cfg.raw["claude_code"] = {"enabled": True}
    router = make_router(cfg, mock=False, run_dir=tmp_path / "r", run_id="cc1")
    assert router.providers["anthropic"].billing == "subscription"
    c = router.call("builder", "build", files_to_write="", current_files="", written="")
    assert c.cost_usd == 0 and c.meta["api_equivalent_usd"] > 0 and c.text == "OK"
    assert router.usage.week_spend().get("claude-opus-5-5", 0) == 0
    assert router.ledger.calls()[0].cost_usd == 0
