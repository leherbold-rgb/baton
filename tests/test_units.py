"""Unit tests for baton's pure helpers. Run: python3 tests/test_units.py"""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("baton", str(HERE.parent / "baton"))
spec = importlib.util.spec_from_loader("baton", loader)
baton = importlib.util.module_from_spec(spec)
loader.exec_module(baton)


class Redact(unittest.TestCase):
    def test_known_secret_shapes(self):
        samples = [
            "sk-ant-api03-" + "a" * 40,
            "ghp_" + "A" * 36,
            "github_pat_" + "B" * 50,
            "AKIA" + "C" * 16,
            "xoxb-123456789012-abcdefghij",
            "sk_live_" + "d" * 24,
            "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoiYW5vbiJ9.abcdefghijklmnop",
            "-----BEGIN RSA PRIVATE KEY-----\\nMIIabc\\n-----END RSA PRIVATE KEY-----",
        ]
        for s in samples:
            out, n = baton.redact("token=%s end" % s)
            self.assertEqual(n, 1, s)
            self.assertNotIn(s, out)
            self.assertIn(baton.REDACTED, out)

    def test_leaves_normal_text(self):
        text = "commit 3394bf3, branch sk-feature, path /Users/leo/sk-ant"
        self.assertEqual(baton.redact(text), (text, 0))


class Paths(unittest.TestCase):
    def test_encode_project_matches_claude(self):
        self.assertEqual(baton.encode_project("/Users/leo/Maple Bakery LLC"), "-Users-leo-Maple-Bakery-LLC")
        self.assertEqual(baton.encode_project("/Users/leo/my.app_v2"), "-Users-leo-my-app-v2")

    def test_rewriter_respects_boundaries(self):
        rw = baton.path_rewriter([("/Users/leo", "/Users/eli"), ("/Users/leo/code/app", "/home/eli/app")])
        self.assertEqual(rw('"cwd":"/Users/leo/code/app"'), '"cwd":"/home/eli/app"')
        self.assertEqual(rw("/Users/leo/.zshrc"), "/Users/eli/.zshrc")
        self.assertEqual(rw("/Users/leonard/x"), "/Users/leonard/x")     # not a prefix match
        self.assertEqual(rw("/Users/leo/code/apple"), "/Users/eli/code/apple")

    def test_within(self):
        self.assertTrue(baton.within("/a/b/c", "/a/b"))
        self.assertTrue(baton.within("/a/b", "/a/b/"))
        self.assertFalse(baton.within("/a/bc", "/a/b"))

    def test_norm_url(self):
        same = ["https://github.com/UseSunBreak/DayBreak-Project.git",
                "git@github.com:UseSunBreak/DayBreak-Project.git",
                "ssh://git@github.com/usesunbreak/daybreak-project",
                "https://github.com/UseSunBreak/DayBreak-Project/"]
        self.assertEqual(len({baton.norm_url(u) for u in same}), 1)


class ICloud(unittest.TestCase):
    def test_dataless_flag(self):
        with tempfile.NamedTemporaryFile() as f:
            self.assertFalse(baton.is_dataless(f.name))
            fake = mock.Mock(st_flags=baton.SF_DATALESS | 0x8060)
            with mock.patch.object(baton.os, "lstat", return_value=fake):
                self.assertTrue(baton.is_dataless(f.name))

    def test_scan_counts_and_skips_offloaded_dirs(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d).resolve()
            (d / "a").mkdir()
            (d / "a" / "f1").write_text("x")
            (d / "f2").write_text("y")
            with mock.patch.dict(os.environ, {"BATON_FAKE_DATALESS": str(d / "a")}):
                ev, total = baton.scan_dataless(d)
            self.assertEqual(total, 2)                 # f2 + the offloaded dir itself (not descended)
            self.assertEqual(ev, [str(d / "a")])

    def test_materialize_reads_dirs_and_files(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "sub").mkdir()
            (d / "sub" / "x").write_text("1")
            (d / "y").write_text("2")
            done, failed = baton.materialize([str(d / "sub"), str(d / "y")], timeout=10)
            self.assertEqual((done, failed), (3, 0))

    def test_icloud_location(self):
        with mock.patch.object(baton, "finder_syncs_desktop_documents", return_value=True):
            self.assertTrue(baton.icloud_location(baton.HOME / "Documents" / "x"))
        with mock.patch.object(baton, "finder_syncs_desktop_documents", return_value=False):
            self.assertIsNone(baton.icloud_location(baton.HOME / "Documents" / "x"))
        self.assertIsNone(baton.icloud_location("/tmp/nowhere"))


class Hooks(unittest.TestCase):
    def test_is_ours(self):
        self.assertTrue(baton.is_ours("%s statusline" % baton.SELF))
        self.assertTrue(baton.is_ours("/opt/bin/baton push --hook"))
        self.assertFalse(baton.is_ours("impeccable hook"))
        self.assertFalse(baton.is_ours(None))

    def test_session_ref_modes(self):
        self.assertEqual(baton.session_ref("leo", "hidden"), "refs/baton/leo/session")
        self.assertEqual(baton.session_ref("leo", "branch"), "refs/heads/baton/leo-session")


class Cloud(unittest.TestCase):
    def test_fire_url_shape(self):
        ok = "https://api.anthropic.com/v1/claude_code/routines/trig_01ABCDEFGHJKLMNOPQRSTUVW/fire"
        self.assertTrue(baton.FIRE_URL_RX.match(ok))
        for bad in ("http://api.anthropic.com/v1/claude_code/routines/trig_1/fire",
                    "https://evil.example/v1/claude_code/routines/trig_1/fire",
                    "https://api.anthropic.com/v1/claude_code/routines/trig_1/fire?x=1"):
            self.assertFalse(baton.FIRE_URL_RX.match(bad), bad)

    def test_digest_keeps_conversation_drops_noise(self):
        import json as j
        rows = [
            {"type": "user", "message": {"content": "please fix the parser"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Looking at it."},
                                                           {"type": "tool_use", "name": "Bash",
                                                            "input": {"command": "pytest -q tests/"}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": "HUGE OUTPUT"}]}},
            {"type": "user", "message": {"content": "<system-reminder>noise</system-reminder>"}},
            {"type": "assistant", "isSidechain": True, "message": {"content": "subagent chatter"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Fixed it."}]}},
        ]
        digest, n = baton.conversation_digest("\n".join(j.dumps(r) for r in rows))
        self.assertIn("please fix the parser", digest)
        self.assertIn("[Bash: pytest -q tests/]", digest)
        self.assertIn("Fixed it.", digest)
        for noise in ("HUGE OUTPUT", "noise", "subagent chatter"):
            self.assertNotIn(noise, digest)
        self.assertEqual(n, 2)          # USER, then CLAUDE (consecutive Claude turns merged)

    def test_digest_respects_budget(self):
        import json as j
        raw = "\n".join(j.dumps({"type": "user" if i % 2 else "assistant",
                                  "message": {"content": "x" * 1000}}) for i in range(200))
        digest, n = baton.conversation_digest(raw, max_turns=40, max_chars=10000)
        self.assertLessEqual(len(digest), 10000 + 40 * 20)
        self.assertLessEqual(n, 40)

    def test_wake_targets(self):
        cfg = {"wake": {"sam": {"url": "u", "auto": True}, "alex": {"url": "u", "auto": False}}}
        self.assertEqual(baton.wake_targets(cfg, "sam"), ["sam"])
        self.assertEqual(sorted(baton.wake_targets(cfg, None)), ["alex", "sam"])
        self.assertEqual(baton.wake_targets(cfg, None, auto_only=True), ["sam"])
        self.assertEqual(baton.wake_targets(cfg, "nobody"), [])


class Visibility(unittest.TestCase):
    URL = "https://github.com/someone/app.git"

    def run_check(self, vis, cfg_extra=None, env=None):
        cfg = dict(baton.DEFAULTS, **(cfg_extra or {}))
        with mock.patch.object(baton, "remote_url", return_value=self.URL), \
             mock.patch.object(baton, "gh_repo", return_value=(vis, None)), \
             mock.patch.dict(os.environ, env or {}, clear=False):
            if env is None:
                os.environ.pop("CLAUDE_CODE_REMOTE", None)
            baton.check_visibility(Path("."), cfg)

    def test_private_passes(self):
        self.run_check("PRIVATE")

    def test_public_refused(self):
        with self.assertRaises(baton.BatonError):
            self.run_check("PUBLIC")

    def test_unknown_refused(self):
        with self.assertRaises(baton.BatonError):
            self.run_check(None)

    def test_unknown_allowed_when_opted_in(self):
        self.run_check(None, {"allow_unverified": True})

    def test_unknown_allowed_in_cloud_session(self):
        self.run_check(None, env={"CLAUDE_CODE_REMOTE": "true"})


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "-v"] + sys.argv[1:]
    unittest.main()
