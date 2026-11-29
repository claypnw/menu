"""Isolated cloud tests; no Drive/network access, writes, or production build."""
import ast
import hashlib
from pathlib import Path
import re
import unittest
from datetime import datetime

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASELINE = ROOT / "build" / "build_morning_dashboard.py"
CANDIDATE = HERE / "build_morning_dashboard_ai_transfer_1_0_2026_11_28.py"
BASELINE_BLOB = "33f9fbc7d6ec92cd7b280f9569e236fc5492601e"
CANDIDATE_BLOB = "c4803f37be7c2465eb96a5de46053b6469548dd4"
FOLDER = "application/vnd.google-apps.folder"
NAMES = ("For Gemini", "For Muggy", "For Aela")

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def load_function(path, expected_blob):
    raw = path.read_bytes()
    if git_blob(raw) != expected_blob:
        raise AssertionError("Source identity changed: " + str(path))
    parsed = ast.parse(raw.decode("utf-8"), filename=str(path))
    nodes = [n for n in parsed.body
             if (isinstance(n, ast.FunctionDef) and n.name == "ai_transfer_lines")
             or (isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id in
                         ("AI_TRANSFER_FOLDERS", "AI_TRANSFER_ROOT_URL")
                         for t in n.targets))]
    ns = {"datetime": datetime, "re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), ns)
    return ns

def fixture(names=NAMES, handoff=False, fail=False):
    ids = dict(zip(NAMES, ("gemini", "muggy", "aela")))
    def read(query):
        if fail:
            raise RuntimeError("Simulated Drive outage")
        if query.startswith("name = 'AI Transfer'"):
            return [{"id": "root", "webViewLink": "test://root"}]
        if "'root' in parents" in query:
            return [{"id": ids[n], "name": n, "mimeType": FOLDER} for n in names]
        if "'aela' in parents" in query and handoff:
            return [{"id": "handoff", "name": "2026-11-28 - fixture",
                     "webViewLink": "test://handoff"}]
        if "'handoff' in parents" in query:
            return [{"id": "payload", "name": "START-HERE.txt"}]
        return []
    return read

def run_card(path, blob, **opts):
    ns = load_function(path, blob)
    ns["drive_list_files"] = fixture(**opts)
    return ns["ai_transfer_lines"]("2026-11-28")

class ReceiverTests(unittest.TestCase):
    def test_reproduces_old_false_warning(self):
        lines = run_card(BASELINE, BASELINE_BLOB)
        self.assertIn(("Missing folder: For Maggie", "test://root"), lines)

    def test_current_receiver_set_has_no_false_missing_warning(self):
        self.assertEqual(run_card(CANDIDATE, CANDIDATE_BLOB),
                         [("0 open hand-offs", None)])

    def test_real_missing_receiver_still_warns(self):
        lines = run_card(CANDIDATE, CANDIDATE_BLOB, names=NAMES[:2])
        self.assertIn(("Missing folder: For Aela", "test://root"), lines)

    def test_aela_handoff_count_and_target_are_preserved(self):
        lines = run_card(CANDIDATE, CANDIDATE_BLOB, handoff=True)
        self.assertEqual(lines[0], ("1 open hand-off", None))
        self.assertEqual(lines[1][1], "test://handoff")
        self.assertFalse(any("Missing folder:" in text for text, _ in lines))

    def test_failed_read_is_not_reported_as_zero(self):
        self.assertEqual(run_card(CANDIDATE, CANDIDATE_BLOB, fail=True),
                         [("AI Transfer — not checked this morning.", None)])

    def test_exactly_one_line_changes(self):
        raw = BASELINE.read_text(encoding="utf-8")
        revised = CANDIDATE.read_text(encoding="utf-8")
        old = 'AI_TRANSFER_FOLDERS = ("For Gemini", "For Muggy", "For Maggie")'
        new = 'AI_TRANSFER_FOLDERS = ("For Gemini", "For Muggy", "For Aela")'
        self.assertEqual(raw.count(old), 1)
        self.assertEqual(revised.replace(new, old, 1), raw)

if __name__ == "__main__":
    unittest.main(verbosity=2)
