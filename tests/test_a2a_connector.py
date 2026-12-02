#!/usr/bin/env python3
"""
Unit & compatibility invariant tests for WaveWeaver × Atlassian Forge Assignable Agent (`rovo:agentConnector` / A2A 1.0).
Runs cleanly with stdlib `unittest` (`python3 -m unittest tests/test_a2a_connector.py`).
"""

from __future__ import annotations

import base64
import json
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from a2a_connector import (
    ATLASSIAN_FORGE_JWKS_URL,
    WaveWeaverA2ATaskManager,
    build_agent_card,
    validate_forge_invocation_token,
)


def _b64url(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode("utf-8")).decode("ascii").rstrip("=")


def _make_mock_fit(iss: str = "forge/invocation-token", exp_offset: int = 600, cloud_id: str = "site-jira-804") -> str:
    hdr = _b64url({"alg": "RS256", "kid": "forge-key-1"})
    payload = _b64url(
        {
            "iss": iss,
            "aud": "ari:cloud:ecosystem::app/00000000-0000-0000-0000-waveweaver2026",
            "exp": int(time.time()) + exp_offset,
            "app": {"id": "ari:cloud:ecosystem::app/00000000-0000-0000-0000-waveweaver2026"},
            "context": {"cloudId": cloud_id},
        }
    )
    return f"{hdr}.{payload}.mock_sig"


class TestWaveWeaverA2AConnector(unittest.TestCase):
    def test_agent_card_exposes_a2a_v1_and_streaming(self) -> None:
        card = build_agent_card("https://waveweaver.example.com")
        self.assertEqual(card["protocolVersion"], "1.0")
        self.assertEqual(card["url"], "https://waveweaver.example.com/a2a/json-rpc")
        self.assertTrue(card["capabilities"]["streaming"])

    def test_fit_validation_strict_and_simulator_modes(self) -> None:
        sim = validate_forge_invocation_token({}, strict=False)
        self.assertTrue(sim["ok"])
        self.assertEqual(sim["mode"], "local_simulator")

        missing_strict = validate_forge_invocation_token({}, strict=True)
        self.assertFalse(missing_strict["ok"])
        self.assertEqual(missing_strict["error"], "missing_forge_invocation_token")
        self.assertEqual(missing_strict["jwks_url"], ATLASSIAN_FORGE_JWKS_URL)

        valid_token = _make_mock_fit()
        ok_strict = validate_forge_invocation_token(
            {"Authorization": f"Bearer {valid_token}", "x-forge-oauth-user": "user-tok"},
            strict=True,
        )
        self.assertTrue(ok_strict["ok"])
        self.assertEqual(ok_strict["site_context"], "site-jira-804")
        self.assertTrue(ok_strict["has_user_oauth"])

        expired_token = _make_mock_fit(exp_offset=-60)
        exp_res = validate_forge_invocation_token({"Authorization": f"Bearer {expired_token}"}, strict=True)
        self.assertFalse(exp_res["ok"])
        self.assertEqual(exp_res["error"], "expired_forge_invocation_token")

    def test_jira_polling_invariant_preserves_initial_working_event_and_get_task(self) -> None:
        mgr = WaveWeaverA2ATaskManager()
        code, resp = mgr.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 101,
                "method": "SendMessage",
                "params": {
                    "message": {
                        "role": "user",
                        "parts": [
                            {
                                "kind": "text",
                                "text": "Delving into game-changing release brief for PLAT-512",
                            }
                        ],
                    }
                },
            }
        )
        self.assertEqual(code, 200)
        # SendMessage wraps task as result.task
        task = resp["result"]["task"]
        self.assertEqual(task["epicKey"], "PLAT-512")
        self.assertEqual(task["status"]["state"], "completed")
        # Invariant: initial event MUST be `working`
        self.assertEqual(task["statusHistory"][0]["state"], "working")
        self.assertEqual(len(task["artifacts"]), 2)
        kit_data = task["artifacts"][1]["parts"][0]["data"]
        self.assertGreaterEqual(len(kit_data["interceptedSlopPatterns"]), 2)
        self.assertTrue(kit_data["sha256Provenance"].startswith("sha256:"))

        # GetTask returns task directly in result
        code2, get_resp = mgr.handle_jsonrpc(
            {"jsonrpc": "2.0", "id": 102, "method": "GetTask", "params": {"id": task["id"]}}
        )
        self.assertEqual(code2, 200)
        self.assertEqual(get_resp["result"]["id"], task["id"])
        self.assertEqual(get_resp["result"]["status"]["state"], "completed")

    def test_pause_input_required_resume_and_cancel_lifecycle(self) -> None:
        mgr = WaveWeaverA2ATaskManager()
        code, paused_resp = mgr.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 201,
                "method": "SendMessage",
                "params": {
                    "pauseForCalibration": True,
                    "message": {
                        "role": "user",
                        "parts": [{"kind": "text", "text": "Prepare release media kit for CORE-901"}],
                    },
                },
            }
        )
        self.assertEqual(code, 200)
        task = paused_resp["result"]["task"]
        self.assertEqual(task["status"]["state"], "input-required")
        # Crucial Jira compatibility invariant: initial `working` event retained before `input-required`
        self.assertEqual([h["state"] for h in task["statusHistory"]], ["working", "input-required"])
        self.assertEqual(task["artifacts"], [])

        # Resume same task -> working -> completed
        code_res, resumed_resp = mgr.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 202,
                "method": "SendMessage",
                "params": {
                    "message": {
                        "taskId": task["id"],
                        "role": "user",
                        "parts": [{"kind": "text", "text": "Approved calibration diff, render 9:16 video."}],
                    }
                },
            }
        )
        self.assertEqual(code_res, 200)
        resumed_task = resumed_resp["result"]["task"]
        self.assertEqual(resumed_task["status"]["state"], "completed")
        self.assertEqual(
            [h["state"] for h in resumed_task["statusHistory"]],
            ["working", "input-required", "working", "completed"],
        )
        self.assertEqual(len(resumed_task["artifacts"]), 2)

        # Cancel another task -> terminal `canceled`
        _, p2 = mgr.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 203,
                "method": "SendMessage",
                "params": {
                    "pauseForCalibration": True,
                    "message": {"role": "user", "parts": [{"kind": "text", "text": "ENG-777"}]},
                },
            }
        )
        tid2 = p2["result"]["task"]["id"]
        _, cancel_resp = mgr.handle_jsonrpc(
            {"jsonrpc": "2.0", "id": 204, "method": "CancelTask", "params": {"id": tid2}}
        )
        self.assertEqual(cancel_resp["result"]["status"]["state"], "canceled")

    def test_streaming_sse_preserves_event_order(self) -> None:
        mgr = WaveWeaverA2ATaskManager()
        code, frames = mgr.stream_sse_events(
            {
                "jsonrpc": "2.0",
                "id": 301,
                "method": "SendStreamingMessage",
                "params": {"message": {"role": "user", "parts": [{"kind": "text", "text": "ENG-804"}]}},
            }
        )
        self.assertEqual(code, 200)
        self.assertGreaterEqual(len(frames), 4)
        parsed = [json.loads(f.split("data: ", 1)[1].strip()) for f in frames]
        self.assertEqual(parsed[0]["result"]["kind"], "status-update")
        self.assertEqual(parsed[0]["result"]["status"]["state"], "working")
        self.assertEqual(parsed[-1]["result"]["kind"], "artifact-update")
        self.assertTrue(parsed[-1]["result"]["lastChunk"])


if __name__ == "__main__":
    unittest.main()
