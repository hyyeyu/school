"""Tests for the lean PRD structure validator."""

import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.validate_prd import validate_prd

ROOT = Path(__file__).resolve().parents[1]
PRD_DIR = ROOT / "docs" / "prd"


class PrdValidationTests(unittest.TestCase):
    def test_generated_prd_is_valid(self) -> None:
        self.assertEqual(validate_prd(PRD_DIR), [])

    def test_missing_chapter_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            copy = Path(temporary_directory) / "prd"
            shutil.copytree(PRD_DIR, copy)
            (copy / "00-overview.md").unlink()
            errors = validate_prd(copy)
        self.assertIn("Missing required chapter: 00-overview.md", errors)

    def test_dangling_cross_reference_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            copy = Path(temporary_directory) / "prd"
            shutil.copytree(PRD_DIR, copy)
            hypotheses = copy / "01-hypotheses.md"
            hypotheses.write_text(
                hypotheses.read_text(encoding="utf-8").replace("M1", "M99", 1),
                encoding="utf-8",
            )
            errors = validate_prd(copy)
        self.assertIn("Undefined M99 reference", errors)

    def test_mvp_in_item_requires_hypothesis_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            copy = Path(temporary_directory) / "prd"
            shutil.copytree(PRD_DIR, copy)
            mvp = copy / "03-mvp.md"
            text = mvp.read_text(encoding="utf-8").replace(
                "| In | 플랫폼, 콘텐츠 형식, 팔로워·조회·참여 지표 입력 | H2 |",
                "| In | 플랫폼, 콘텐츠 형식, 팔로워·조회·참여 지표 입력 | — |",
            )
            mvp.write_text(text, encoding="utf-8")
            errors = validate_prd(copy)
        self.assertTrue(any("MVP In item must reference an H#" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
