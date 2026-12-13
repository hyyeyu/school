"""Build the static prototype into a deployable directory."""

import json
import os
import re
import shutil
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "wireframe.html"
CALCULATOR_SOURCE = ROOT / "scripts" / "calculator.js"
OUTPUT = ROOT / "dist"
CONFIG_PATTERN = re.compile(
    r'(<script id="creator-rate-runtime-config" type="application/json">).*?(</script>)',
    re.DOTALL,
)
FEATURE_FLAGS = (
    "estimate_assumptions",
    "result_copy",
    "result_print",
    "cta_copy_variant",
)


def build_runtime_config(environ: Mapping[str, str]) -> dict[str, object]:
    """Read public feature-flag settings from the build environment."""
    flags: dict[str, bool] = {}
    target_users: dict[str, list[str]] = {}

    for flag in FEATURE_FLAGS:
        flag_name = flag.upper()
        enabled_variable = f"CREATOR_RATE_FLAG_{flag_name}"
        default_enabled = "false" if flag == "cta_copy_variant" else "true"
        raw_enabled = environ.get(enabled_variable, default_enabled).strip().lower()
        if raw_enabled not in {"true", "false"}:
            raise ValueError(f"{enabled_variable} must be 'true' or 'false'")
        flags[flag] = raw_enabled == "true"

        users_variable = f"{enabled_variable}_USERS"
        if users_variable in environ:
            target_users[flag] = [
                user_id.strip()
                for user_id in environ[users_variable].split(",")
                if user_id.strip()
            ]

    environment = environ.get("CREATOR_RATE_ENVIRONMENT", "development").strip()
    if not environment:
        raise ValueError("CREATOR_RATE_ENVIRONMENT must not be empty")

    return {
        "environment": environment,
        "flags": flags,
        "targetUsers": target_users,
    }


def build_site(source: Path, output: Path, environ: Mapping[str, str]) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"Required site entry point is missing: {source}")
    if not CALCULATOR_SOURCE.is_file():
        raise FileNotFoundError(f"Required calculator module is missing: {CALCULATOR_SOURCE}")

    config = json.dumps(build_runtime_config(environ), separators=(",", ":"))
    config = config.replace("<", r"\u003c")
    html = source.read_text(encoding="utf-8")
    html, replacements = CONFIG_PATTERN.subn(
        lambda match: f"{match.group(1)}{config}{match.group(2)}",
        html,
    )
    if replacements != 1:
        raise ValueError("Site must contain exactly one runtime-config script")

    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / "index.html").write_text(html, encoding="utf-8")
    scripts_output = output / "scripts"
    scripts_output.mkdir()
    shutil.copyfile(CALCULATOR_SOURCE, scripts_output / CALCULATOR_SOURCE.name)
    print(f"Built static site: {output / 'index.html'}")


def main() -> None:
    build_site(SOURCE, OUTPUT, os.environ)


if __name__ == "__main__":
    main()
