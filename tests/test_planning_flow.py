import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class PlanningFlowTests(unittest.TestCase):
    def test_single_prd_review_before_long(self):
        refs = Path(__file__).resolve().parents[1] / "skills/planning-layer-runtime/references"
        guide = (refs / "10-planning-document-interaction-runtime.md").read_text(encoding="utf8")
        self.assertLess(guide.index("### 内部核对与交接准备"), guide.index("### 技术审阅选择"))
        self.assertLess(guide.index("### 技术审阅选择"), guide.index("### 接续 Long"))
        self.assertIn("用一条聊天消息输出", guide)
        self.assertIn("不得重发整篇 PRD", guide)
        self.assertNotIn("逐份审阅", guide)
        for prefix in ("04-", "08-"):
            self.assertIn("prd_presented_revision", next(refs.glob(prefix+"*.md")).read_text(encoding="utf8"))

    def test_checkpoint_tracks_one_document_list_and_keeps_review_state(self):
        refs = Path(__file__).resolve().parents[1] / "skills/planning-layer-runtime/references"
        formats = next(refs.glob("04-*")).read_text(encoding="utf8")
        schema = formats.split("### 1.2 ", 1)[1].split("```yaml", 1)[1].split("```", 1)[0]
        sections = {}
        for line in schema.splitlines():
            if not line.strip():
                continue
            if not line.startswith(" "):
                current = line.rstrip(":")
                sections[current] = set()
            else:
                sections[current].add(line.strip().removeprefix("- ").split(":")[0])
        assembly = sections["document_assembly"]
        self.assertTrue({"generated_documents", "draft_revision", "document_status"} <= assembly)
        self.assertFalse({"confirmation_queue", "current_confirmation"} & assembly)
        self.assertTrue({"prd_presented_revision", "execution_authorized", "scope_revision"}
                        <= sections["business_review"])
        self.assertIn("facts", sections["discovery_checkpoint"])
        self.assertNotIn("raw_user_input", sections["latest_feedback"])
        self.assertIn("decision_ref", sections["active_change"])

    def test_discovery_example_is_editable_and_revision_safe(self):
        skill = Path(__file__).resolve().parents[1] / "skills/planning-layer-runtime"
        guide = (skill / "references/00-planning-user-discovery.md").read_text(encoding="utf8")
        example = guide.split("scripts/draw_flow.py", 1)[1].split("```json")[1].split("```")[0]
        data = json.loads(example)
        with tempfile.TemporaryDirectory() as folder:
            stem = Path(folder) / "业务流程-v1"
            cmd = [sys.executable, skill / "scripts/draw_flow.py", stem]
            subprocess.run(cmd, input=example.encode(), check=True)
            source = stem.with_suffix(".drawio")
            cells = ET.parse(source).find("diagram/mxGraphModel/root")
            preview = "".join(ET.parse(stem.with_suffix(".svg")).getroot().itertext())
            for key, _, label, *_ in data["nodes"]:
                self.assertEqual(cells.find(f"mxCell[@id='{key}']").get("value"), label)
                self.assertIn(label, preview)
            edges = cells.findall("mxCell[@edge='1']")
            self.assertEqual([[e.get(k) for k in ("source", "target", "value")]
                              for e in edges], data["edges"])
            original = source.read_bytes()
            retry = subprocess.run(cmd, input=example.replace("订单", "记录").encode(),
                                   capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual(source.read_bytes(), original)
