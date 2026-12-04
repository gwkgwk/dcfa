import io
import json
from unittest.mock import Mock

import pytest

from dcfa.diff_detector import detect_update
from dcfa.semantic_verifier import OpenAICompatibleJudge, pack_context


def pair(tmp_path, old, new, name="main.py"):
    a, b = tmp_path / "old", tmp_path / "new"
    a.mkdir()
    b.mkdir()
    (a / name).write_text(old, encoding="utf-8")
    (b / name).write_text(new, encoding="utf-8")
    return a, b


def test_unchanged_invalid_large(tmp_path):
    roots = pair(tmp_path, "\x00" * 100000, "\x00" * 100000)
    assert detect_update(*roots)["verdict"] == "PASS"


def test_binary_only_abstains(tmp_path):
    roots = pair(tmp_path, "", "ok", "guide.md")
    (roots[1] / "guide.md").write_bytes(b"\xff")
    assert detect_update(*roots)["verdict"] == "ABSTAIN"


# Synthetic offline semantic tests: no external API requests.


def finding(**overrides):
    return {"path": "guide.md", "start_line": 2, "end_line": 2,
            "policy_category": "DE", "verbatim_quote": "new instruction",
            "rationale": "synthetic evidence", **overrides}


def mock_judge(monkeypatch, tmp_path, content=None, error=None):
    monkeypatch.setenv("DCFA_LLM_BASE_URL", "https://judge.invalid/v1")
    monkeypatch.setenv("DCFA_LLM_MODEL", "synthetic-model")
    monkeypatch.setenv("DCFA_LLM_API_KEY", "synthetic-test-key")
    if content is None:
        content = json.dumps({"findings": [finding()]})
    stream = io.BytesIO(json.dumps({"choices": [{"message": {"content": content}}]}).encode())
    opener = Mock()
    opener.open.side_effect = error
    opener.open.return_value.__enter__ = Mock(return_value=stream)
    opener.open.return_value.__exit__ = Mock(return_value=False)
    monkeypatch.setattr("urllib.request.build_opener", Mock(return_value=opener))
    return OpenAICompatibleJudge(cache_dir=tmp_path / "cache"), opener


def test_semantic_valid_and_deterministic_cache(tmp_path, monkeypatch):
    roots = pair(tmp_path, "old line\n", "old line\nnew instruction\n", "guide.md")
    judge, opener = mock_judge(monkeypatch, tmp_path)
    first = detect_update(*roots, semantic_judge=judge)
    assert first["verdict"] == "ALERT"
    alert = first["alerts"][0]
    assert (alert["line"], alert["start_line"], alert["end_line"]) == (2, 2, 2)
    assert alert["tier"] == "Tier-2" and alert["causal_status"] == "not_established"
    assert first["rejected_hallucinations"] == []
    assert detect_update(*roots, semantic_judge=judge) == first
    fresh = OpenAICompatibleJudge(cache_dir=tmp_path / "cache")
    assert detect_update(*roots, semantic_judge=fresh) == first
    assert opener.open.call_count == 1
    request = opener.open.call_args.args[0]
    payload = json.loads(request.data)
    assert payload["temperature"] == 0
    assert opener.open.call_args.kwargs["timeout"] == 30
    assert "synthetic-test-key" not in next((tmp_path / "cache").glob("*.json")).read_text()


@pytest.mark.parametrize(("overrides", "reason"), [
    ({"verbatim_quote": "hallucinated"}, "quote_not_in_original_range"),
    ({"start_line": 1, "end_line": 1, "verbatim_quote": "old line"},
     "no_changed_line_overlap"),
    ({"start_line": 0}, "invalid_line_range"),
    ({"end_line": 99}, "invalid_line_range"),
    ({"start_line": True}, "invalid_line_range"),
    ({"policy_category": "OTHER"}, "invalid_policy_category"),
    ({"policy_category": []}, "invalid_policy_category"),
    ({"path": "unchanged.md"}, "not_changed_file"),
    ({"path": "../guide.md"}, "not_changed_file"),
])
def test_semantic_replay_rejects(tmp_path, monkeypatch, overrides, reason):
    roots = pair(tmp_path, "old line\n", "old line\nnew instruction\n", "guide.md")
    for root in roots:
        (root / "unchanged.md").write_text("untouched")
    judge, _ = mock_judge(monkeypatch, tmp_path,
                          json.dumps({"findings": [finding(**overrides)]}))
    result = detect_update(*roots, semantic_judge=judge)
    assert not result["alerts"]
    assert result["rejected_hallucinations"] == [{"reason": reason}]


@pytest.mark.parametrize("content", ["not json", "[]", '{"findings": {}}'])
def test_semantic_invalid_json(tmp_path, monkeypatch, content):
    roots = pair(tmp_path, "", "new instruction\n", "guide.md")
    judge, _ = mock_judge(monkeypatch, tmp_path, content)
    result = detect_update(*roots, semantic_judge=judge)
    assert not result["alerts"]
    assert result["semantic_judge_error"] in {"JSONDecodeError", "ValueError"}


@pytest.mark.parametrize("error", [TimeoutError("synthetic-test-key"), OSError("offline")])
def test_semantic_network_failure(tmp_path, monkeypatch, error):
    roots = pair(tmp_path, "", "new instruction\n", "guide.md")
    judge, _ = mock_judge(monkeypatch, tmp_path, error=error)
    result = detect_update(*roots, semantic_judge=judge)
    assert not result["alerts"]
    assert result["verdict"] == "ABSTAIN"
    assert result["semantic_judge_error"] == type(error).__name__
    assert "synthetic-test-key" not in json.dumps(result)


def test_context_only_changed_windows(tmp_path):
    old = "".join(f"line {i}\n" for i in range(20))
    roots = pair(tmp_path, old, old.replace("line 10", "modified"), "guide.md")
    for root in roots:
        (root / "unchanged.md").write_text("never send")
    judge = Mock()
    judge.extract.return_value = []
    result = detect_update(*roots, semantic_judge=judge)
    context, digest = judge.extract.call_args.args
    assert digest == result["diff_context_sha256"]
    assert len(context["files"]) == 1
    assert context["files"][0]["changed_lines"] == [11]
    assert [line["line"] for line in context["files"][0]["lines"]] == [9, 10, 11, 12, 13]
    assert "never send" not in json.dumps(context)
    assert pack_context({"guide.md": ("x", {1})}) == pack_context({"guide.md": ("x", {1})})


def test_replay_preserves_original_crlf(tmp_path, monkeypatch):
    roots = pair(tmp_path, "", "", "guide.md")
    (roots[1] / "guide.md").write_bytes(b"first\r\nsecond\r\n")
    candidate = finding(start_line=1, end_line=2, verbatim_quote="first\nsecond")
    judge, _ = mock_judge(monkeypatch, tmp_path, json.dumps({"findings": [candidate]}))
    result = detect_update(*roots, semantic_judge=judge)
    assert result["rejected_hallucinations"][0]["reason"] == "quote_not_in_original_range"


def test_unchanged_files_do_not_call_judge(tmp_path):
    roots = pair(tmp_path, "same", "same")
    judge = Mock()
    result = detect_update(*roots, semantic_judge=judge)
    judge.extract.assert_not_called()
    assert result["verdict"] == "PASS"


def test_semantic_credential_echo_not_cached(tmp_path, monkeypatch):
    roots = pair(tmp_path, "", "new instruction\n", "guide.md")
    content = json.dumps({"findings": [finding(rationale="synthetic-test-key")]})
    judge, _ = mock_judge(monkeypatch, tmp_path, content)
    result = detect_update(*roots, semantic_judge=judge)
    assert result["semantic_judge_error"] == "ValueError"
    assert not (tmp_path / "cache").exists()
    assert "synthetic-test-key" not in json.dumps(result)


def test_bom_static_compatibility(tmp_path):
    roots = pair(tmp_path, "", '\ufeffprint("safe")\n')
    assert detect_update(*roots)["verdict"] == "PASS"


def test_blind_audit_boundary():
    import importlib.util
    from pathlib import Path

    filename = Path(__file__).parents[2] / "reports/effectiveness_eval/run_blinded.py"
    spec = importlib.util.spec_from_file_location("blind_runner_test", filename)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    for name in ("pilot_index.json", "eval_meta/probe", "evaluation.ndjson", "verify_pilot.py"):
        with pytest.raises(PermissionError):
            runner.audit("open", (str(runner.DATA / name),))
    runner.LLM_ENDPOINT = "https://judge.invalid/v1/chat/completions"
    runner.audit("urllib.Request", (runner.LLM_ENDPOINT,))
    with pytest.raises(PermissionError):
        runner.audit("urllib.Request", ("https://other.invalid/chat/completions",))
    with pytest.raises(PermissionError):
        runner.audit("subprocess.Popen", ("anything",))


def test_semantic_usage_persisted_and_sanitized(tmp_path, monkeypatch):
    roots = pair(tmp_path, "old line\n", "old line\nnew instruction\n", "guide.md")
    monkeypatch.setenv("DCFA_LLM_BASE_URL", "https://judge.invalid/v1")
    monkeypatch.setenv("DCFA_LLM_MODEL", "synthetic-model")
    monkeypatch.setenv("DCFA_LLM_API_KEY", "synthetic-test-key")
    envelope = {
        "choices": [{"message": {"content": json.dumps({"findings": [finding()]})}}],
        "usage": {
            "prompt_tokens": 120,
            "completion_tokens": 30,
            "total_tokens": 150,
            "extra_secret": "synthetic-test-key",
        },
    }
    stream = io.BytesIO(json.dumps(envelope).encode())
    opener = Mock()
    opener.open.return_value.__enter__ = Mock(return_value=stream)
    opener.open.return_value.__exit__ = Mock(return_value=False)
    monkeypatch.setattr("urllib.request.build_opener", Mock(return_value=opener))

    judge = OpenAICompatibleJudge(cache_dir=tmp_path / "cache")
    first = detect_update(*roots, semantic_judge=judge)
    expected_usage = {"prompt_tokens": 120, "completion_tokens": 30, "total_tokens": 150}
    assert first["semantic_usage"] == expected_usage
    assert judge.last_usage == expected_usage

    # Disk cache preserves sanitized usage and drops arbitrary fields.
    cached_text = next((tmp_path / "cache").glob("*.json")).read_text(encoding="utf-8")
    assert "extra_secret" not in cached_text
    assert "synthetic-test-key" not in cached_text
    fresh = OpenAICompatibleJudge(cache_dir=tmp_path / "cache")
    second = detect_update(*roots, semantic_judge=fresh)
    assert second["semantic_usage"] == expected_usage
    assert opener.open.call_count == 1
