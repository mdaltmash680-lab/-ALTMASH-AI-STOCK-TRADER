import json
import os
import re
import unittest

from _load import ROOT

SKILLS = ["trader-scanner", "trader-news", "trader-entry", "trader-exit", "trader-timemachine",
          "trader-risk", "trader-budget", "trader-broker", "trader-alerts", "trader-analyst",
          "trader-pelosi"]


def frontmatter(path):
    with open(path, encoding="utf-8") as fh:
        content = fh.read()
    match = re.match(r"^---\\n(.*?)\\n---\\n", content, re.S)
    return (match.group(1) if match else ""), content


class Repository(unittest.TestCase):
    def test_all_eleven_skill_folders_exist(self):
        found = sorted(d for d in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, d, "SKILL.md")))
        self.assertEqual(found, sorted(SKILLS))

    def test_root_contains_project_docs_and_skills(self):
        expected = sorted([".claude-plugin", "LICENSE", "README.md", "ALTMASH-SAFETY.md", "tests", "config", "docs", "pyproject.toml", "requirements-data.txt", "stocklab", "webapp", "package.json", "capacitor.config.json"] + SKILLS)
        found = sorted(d for d in os.listdir(ROOT) if not d.startswith(".git") and d != "__pycache__")
        self.assertEqual(found, expected)

    def test_skill_frontmatter_is_present(self):
        for skill in SKILLS:
            meta, content = frontmatter(os.path.join(ROOT, skill, "SKILL.md"))
            self.assertIn("name: %s" % skill, meta)
            self.assertIn("description:", meta)
            self.assertGreater(len(meta), 150, skill)
            self.assertGreater(len(content.splitlines()), 55, skill)

    def test_broker_module_is_simulation_only(self):
        _, content = frontmatter(os.path.join(ROOT, "trader-broker", "SKILL.md"))
        lower = " ".join(content.lower().split())
        for phrase in ("simulation only", "no broker connection", "no order-submission command"):
            self.assertIn(phrase, lower)
        with open(os.path.join(ROOT, "trader-broker", "ticket.py"), encoding="utf-8") as fh:
            code = fh.read().lower()
        for forbidden in ("place_stock_order", "alpaca", "ibkr", "urllib", "requests"):
            self.assertNotIn(forbidden, code)

    def test_plugin_metadata_uses_altmash_identity(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            plugin = json.load(fh)
        self.assertEqual(plugin["name"], "altmash-ai-stock-trader")
        self.assertEqual(plugin["skills"], "./")
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as fh:
            market = json.load(fh)
        self.assertEqual(market["name"], "altmash-ai-stock-trader")
        self.assertEqual(market["plugins"][0]["name"], "altmash-ai-stock-trader")

    def test_config_defaults_to_simulation_and_restricts_risk(self):
        with open(os.path.join(ROOT, "trader-budget", "config.example.json"), encoding="utf-8") as fh:
            config = json.load(fh)
        self.assertEqual(config["broker"], "simulation")
        self.assertIs(config["paper"], True)
        self.assertIs(config["allow_short"], False)
        self.assertIs(config["allow_margin"], False)
        self.assertIs(config["allow_options"], False)
        self.assertIs(config["require_stop"], True)

    def test_desktop_example_has_no_broker_server(self):
        with open(os.path.join(ROOT, "trader-broker", "claude_desktop_config.example.json"), encoding="utf-8") as fh:
            config = json.load(fh)
        self.assertEqual(config["mcpServers"], {})

    def test_safety_policy_and_readme_are_clear(self):
        with open(os.path.join(ROOT, "ALTMASH-SAFETY.md"), encoding="utf-8") as fh:
            safety = fh.read().lower()
        self.assertIn("no live trading", safety)
        self.assertIn("simulation", safety)
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read().lower()
        self.assertIn("altmash ai stock trader", readme)
        self.assertIn("simulation only", readme)
        self.assertIn("python -m unittest discover -s tests -v", readme)

    def test_no_personal_email_is_committed(self):
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
            for filename in files:
                if filename.endswith((".md", ".py", ".json")):
                    path = os.path.join(base, filename)
                    with open(path, encoding="utf-8", errors="replace") as fh:
                        content = fh.read()
                    self.assertNotIn("jakeschincariol" + "@" + "gmail.com", content, path)


if __name__ == "__main__":
    unittest.main()
