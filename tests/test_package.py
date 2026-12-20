"""Keep entry points and documents consistent in a fresh, offline copy."""
import json
import unittest
from pathlib import Path

from engine import plan
from tools import package


class PackageTests(unittest.TestCase):
    def test_documents_and_manifest(self):
        self.assertEqual(package.check(),len(set(package.FILES)))

    def test_sample_briefs(self):
        workflow = json.loads((plan.ROOT/"WORKFLOW.json").read_text(encoding="utf-8"))
        for item in workflow["examples"]:
            metrics = plan.inspect_route(plan.load(plan.ROOT/item["project"]))
            for key in ("seconds","frames","fps"):
                self.assertEqual(item[key],metrics[key])
            for name in ("project","map","video"):
                if name in item:
                    self.assertIn(item[name],package.FILES)

    def test_private_outputs_do_not_ship(self):
        self.assertEqual([f for f in package.FILES if f.endswith(".blend")],["examples/courtyard.blend"])
        self.assertEqual(len([p for p in package.FILES if p.endswith(".mp4")]),2)
        for path in package.FILES:
            self.assertNotIn(Path(path).parts[0],("work",".git",".venv","private"))
            self.assertNotIn("..",Path(path).parts)


if __name__=="__main__":
    unittest.main()
