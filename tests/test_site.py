"""Smoke tests for the static website artifact."""

import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build import build_runtime_config, build_site

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(__file__).resolve().parents[1] / "dist" / "index.html"


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_attributes: dict[str, str | None] = {}
        self.meta_viewport = False
        self.title_depth = 0
        self.title_text = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "html":
            self.html_attributes = attributes
        elif tag == "meta" and attributes.get("name") == "viewport":
            self.meta_viewport = "width=device-width" in (attributes.get("content") or "")
        elif tag == "title":
            self.title_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self.title_depth:
            self.title_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.title_depth:
            self.title_text += data


class StaticSiteTests(unittest.TestCase):
    def test_build_artifact_exists(self) -> None:
        self.assertTrue(SITE.is_file(), "Build artifact dist/index.html must exist")
        self.assertTrue(
            (SITE.parent / "scripts" / "calculator.js").is_file(),
            "Build artifact must include the calculator module",
        )

    def test_document_has_korean_language_and_responsive_viewport(self) -> None:
        parser = SiteParser()
        parser.feed(SITE.read_text(encoding="utf-8"))
        self.assertEqual(parser.html_attributes.get("lang"), "ko")
        self.assertTrue(parser.meta_viewport)

    def test_document_has_a_title(self) -> None:
        parser = SiteParser()
        parser.feed(SITE.read_text(encoding="utf-8"))
        self.assertIn("크리에이터", parser.title_text)

    def test_wireframe_offers_blog_format_supported_by_calculator(self) -> None:
        html = (ROOT / "wireframe.html").read_text(encoding="utf-8")

        self.assertIn('id="blog" name="format" type="radio" value="blog"', html)
        self.assertIn("blog: '블로그 포스팅'", html)

    def test_wireframe_discloses_local_only_analytics(self) -> None:
        html = (ROOT / "wireframe.html").read_text(encoding="utf-8")

        self.assertIn("익명 이용 이벤트는 이 브라우저에만 저장", html)

    def test_build_uses_environment_flags_and_user_targets(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "dist"
            build_site(
                ROOT / "wireframe.html",
                output,
                {
                    "CREATOR_RATE_ENVIRONMENT": "production",
                    "CREATOR_RATE_FLAG_RESULT_COPY": "false",
                    "CREATOR_RATE_FLAG_ESTIMATE_ASSUMPTIONS_USERS": "user-1, user-2",
                },
            )
            html = (output / "index.html").read_text(encoding="utf-8")
            calculator_exists = (output / "scripts" / "calculator.js").is_file()

        self.assertIn('"environment":"production"', html)
        self.assertIn('"result_copy":false', html)
        self.assertIn('"estimate_assumptions":["user-1","user-2"]', html)
        self.assertTrue(calculator_exists)

    def test_runtime_config_keeps_experiment_flag_opt_in(self) -> None:
        config = build_runtime_config({})

        self.assertEqual(
            config["flags"],
            {
                "estimate_assumptions": True,
                "result_copy": True,
                "result_print": True,
                "cta_copy_variant": False,
            },
        )

    def test_cta_experiment_flag_can_be_enabled_for_a_build(self) -> None:
        config = build_runtime_config({"CREATOR_RATE_FLAG_CTA_COPY_VARIANT": "true"})

        self.assertTrue(config["flags"]["cta_copy_variant"])

    def test_invalid_flag_environment_value_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be 'true' or 'false'"):
            build_runtime_config({"CREATOR_RATE_FLAG_RESULT_COPY": "sometimes"})

    def test_script_terminator_in_user_id_is_safe_in_generated_html(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "dist"
            build_site(
                ROOT / "wireframe.html",
                output,
                {"CREATOR_RATE_FLAG_RESULT_COPY_USERS": "</script>"},
            )
            html = (output / "index.html").read_text(encoding="utf-8")

        self.assertIn(r"\u003c/script>", html)


if __name__ == "__main__":
    unittest.main()
