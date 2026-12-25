from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProjectContractTests(unittest.TestCase):
    def test_forbidden_product_name_is_absent_from_site_sources(self):
        forbidden = "com" + "sol"
        roots = [
            ROOT / "hugo.yaml",
            ROOT / "README.md",
            ROOT / "AGENTS.md",
            ROOT / "archetypes",
            ROOT / "content",
            ROOT / "data",
            ROOT / "docs",
            ROOT / "layouts",
            ROOT / "scripts",
            ROOT / "static",
        ]
        offenders: list[str] = []
        for source in roots:
            files = [source] if source.is_file() else source.rglob("*")
            for path in files:
                if not path.is_file() or path.suffix.lower() not in {
                    ".css", ".html", ".js", ".json", ".md", ".py", ".svg", ".txt", ".xml", ".yaml", ".yml"
                }:
                    continue
                if forbidden in path.read_text(encoding="utf-8").casefold():
                    offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])

    def test_current_original_repositories_are_curated(self):
        snapshot = json.loads(
            (ROOT / "data" / "generated" / "github_repos.json").read_text(encoding="utf-8")
        )
        overrides = (ROOT / "data" / "project_overrides.yaml").read_text(encoding="utf-8")
        curated = set(re.findall(r"^  - slug:\s*(.+?)\s*$", overrides, re.MULTILINE))
        originals = {repo["name"] for repo in snapshot if not repo.get("fork")}
        self.assertTrue(curated.issubset(originals))
        self.assertEqual(len(curated), 10)

    def test_project_covers_follow_asset_convention(self):
        overrides = (ROOT / "data" / "project_overrides.yaml").read_text(encoding="utf-8")
        top_level_covers = re.findall(r"^    cover:\s*(.+?)\s*$", overrides, re.MULTILINE)
        covers = re.findall(r"^\s+cover:\s*(.+?)\s*$", overrides, re.MULTILINE)
        self.assertEqual(len(top_level_covers), 10)
        self.assertEqual(len(covers), 13)
        for cover in covers:
            self.assertTrue(cover.startswith("images/projects/"))
            self.assertTrue((ROOT / "assets" / cover).is_file(), cover)

    def test_paper_reproduce_subprojects_follow_contract(self):
        overrides = (ROOT / "data" / "project_overrides.yaml").read_text(encoding="utf-8")
        subproject_block = overrides.split("    subprojects:\n", 1)[1].split("  - slug: ml-dev", 1)[0]
        slugs = re.findall(r"^      - slug:\s*(.+?)\s*$", subproject_block, re.MULTILINE)
        paths = re.findall(r"^        path:\s*(.+?)\s*$", subproject_block, re.MULTILINE)
        self.assertEqual(slugs, ["te-method-audit", "thermal-runaway-propagation", "pemfc-cold-start"])
        self.assertEqual(paths, ["TE-paper", "TRSim-paper", "AE-pemfc-paper"])
        self.assertNotIn("/Users/", subproject_block)

    def test_published_wechat_articles_follow_content_contract(self):
        expected = {
            "personal-skill-first-attempt": "https://mp.weixin.qq.com/s/LD8cLvB-KsX2L1RIA18WAw",
            "lfp-surrogate-pareto-optimization": "https://mp.weixin.qq.com/s/sKfXX74PWcs0nKF6s63UyA",
            "vibe-coding-automl-platform": "https://mp.weixin.qq.com/s/ZriyrHOQrOOoD-IMIaaKDQ",
            "severson-2019-battery-life-reproduction": "https://mp.weixin.qq.com/s/TBFrrXSTu3XAZeAS-BYlQA",
            "aihot-battery-dual-site": "https://mp.weixin.qq.com/s/wHlOP1IzXc06iULEXZ2LJw",
        }
        article_files = sorted((ROOT / "content" / "wechat").glob("*/index.md"))
        self.assertEqual({path.parent.name for path in article_files}, set(expected))
        for path in article_files:
            source = path.read_text(encoding="utf-8")
            slug = path.parent.name
            self.assertIn(f'external_url: "{expected[slug]}"', source)
            self.assertIn('wechat_account: "半导铁盒-硅迹"', source)
            self.assertIn("draft: false", source)
            cover_match = re.search(r'^cover:\s*"([^"]+)"', source, re.MULTILINE)
            self.assertIsNotNone(cover_match)
            cover = cover_match.group(1)
            self.assertTrue(cover.startswith("images/wechat/"))
            self.assertTrue((ROOT / "assets" / cover).is_file(), cover)

    def test_about_publications_have_complete_doi_index(self):
        source = (ROOT / "content" / "about" / "index.md").read_text(encoding="utf-8")
        expected = {
            "10.11949/0438-1157.20251355",
            "10.1016/j.enconman.2023.116858",
            "10.1016/j.ces.2022.118132",
            "10.1016/j.apenergy.2022.118792",
            "10.1016/j.ijhydene.2020.09.225",
            "10.1016/j.ijhydene.2018.09.002",
        }
        actual = set(re.findall(r"https://doi\.org/([^\)]+)", source))
        self.assertEqual(actual, expected)
        self.assertEqual(source.count("**Yang L**"), len(expected))


if __name__ == "__main__":
    unittest.main()
