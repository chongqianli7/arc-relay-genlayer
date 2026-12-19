"""Contract unit tests using an isolated host stub."""
import importlib.util
import json
import sys
import types
import unittest
from pathlib import Path

owner = "0x" + "1" * 40
reviewer = "0x" + "2" * 40

class Rejection(Exception):
    pass

gl = types.SimpleNamespace(
    Contract=object,
    message_raw={"datetime": "2026-12-02T00:00:00+00:00"},
    vm=types.SimpleNamespace(UserError=Rejection),
    message=types.SimpleNamespace(sender_address=owner),
    public=types.SimpleNamespace(write=lambda f:f, view=lambda f:f),
    eq_principle=types.SimpleNamespace(strict_eq=lambda f:f()),
    nondet=types.SimpleNamespace(web=types.SimpleNamespace()),
)
sdk = types.ModuleType("genlayer")
sdk.gl, sdk.u256, sdk.TreeMap, sdk.Address = gl, int, dict, str
sdk.u32 = int
prior = sys.modules.get("genlayer")
sys.modules["genlayer"] = sdk
spec = importlib.util.spec_from_file_location("main", Path(__file__).resolve().parents[1] / "contracts/main.py")
module = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(module)
finally:
    if prior is None:
        del sys.modules["genlayer"]
    else:
        sys.modules["genlayer"] = prior


class RoundTest(unittest.TestCase):
    def setUp(self):
        self.game = module.ArcRelay()
        self.game.games = {}
        gl.message.sender_address = owner
        self.game.open_round("grass", "ice")
        gl.message.sender_address = reviewer
        gl.eq_principle.strict_eq = lambda fn: fn()

    def test_outage_then_success(self):
        gl.nondet.web.get = lambda url: types.SimpleNamespace(status=503)
        with self.assertRaisesRegex(Rejection, "CHART_UNAVAILABLE"):
            self.game.play(1, "fire")
        self.assertEqual(json.loads(self.game.record(1))["plays"], [])
        gl.eq_principle.strict_eq = lambda fn: "[4,4]"
        self.game.play(1, "fire")
        self.assertEqual(json.loads(self.game.record(1))["winner"], reviewer)
        with self.assertRaisesRegex(Rejection, "ROUND_CLOSED"):
            self.game.play(1, "water")

    def test_miss_and_repeat(self):
        gl.eq_principle.strict_eq = lambda fn: "[4,2]"
        self.game.play(1, "water")
        self.assertEqual(json.loads(self.game.record(1))["status"], "OPEN")
        with self.assertRaisesRegex(Rejection, "ELEMENT_USED"):
            self.game.play(1, "water")

    def test_validator_disagreement(self):
        def disagree(fn):
            raise Rejection("NO_CONSENSUS")
        gl.eq_principle.strict_eq = disagree
        with self.assertRaises(Rejection):
            self.game.play(1, "water")
        self.assertEqual(json.loads(self.game.record(1))["plays"], [])
