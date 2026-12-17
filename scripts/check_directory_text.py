"""Keep the Claude directory plugin's text clear of the directory's word check.

The Claude plugin directory refuses a version whose files name install steps,
shell or download commands, package managers, environment variables, settings
or credentials files, or (once the plugin is live) web addresses. The check
matches words, runs only after a commit lands on the tracked branch, and lists
at most five files per refusal, so a miss costs a full review round. This
script approximates it locally so a pull request fails instead.

Web addresses are allowed in the plugin's top-level README, which the
directory exempts, and in JSON manifests, whose link fields are allowed.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_PLUGINS = ["plugins/subimage"]

RULES: dict[str, re.Pattern[str]] = {
    "install step": re.compile(
        r"\b(un)?install(s|ing|ation)?\b|\b(claude|codex) plugin\b|\bmarketplace\b",
        re.I,
    ),
    "shell code block": re.compile(r"^ {0,3}(```|~~~)(bash|sh|shell|zsh|console)\b", re.M),
    "shell or download command": re.compile(
        r"\b(curl|wget|kubectl|sudo|brew|cli|diff|subprocess|(down|up)load(s|ed|ing)?)\b|\bgit (clone|remote)\b",
        re.I,
    ),
    "image build instruction": re.compile(r"\b(ENV|WORKDIR|CMD|ENTRYPOINT|HEALTHCHECK)\b"),
    "package manager": re.compile(r"\b(npm|npx|pnpm|yarn|pipx?|uvx|bunx)\b", re.I),
    "environment variable": re.compile(r"\$[A-Z][A-Z0-9_]+\b|\$\{"),
    "settings or credentials file": re.compile(
        r"\.mcp\.json|\bCLAUDE\.md\b|\bAGENTS\.md\b|\bsettings(\.local)?\.json\b|\.env\b|\.npmrc\b"
        r"|\bkubeconfig\b|\bcredentials?\b|\bhooks?\b|\b(SessionStart|PreToolUse|PostToolUse|UserPromptSubmit)\b",
        re.I,
    ),
    "command-line option": re.compile(r"(?<![\w-])--[a-z][a-z0-9-]{2,}\b"),
    "dependency file name": re.compile(
        r"\b(package(-lock)?\.json|yarn\.lock|pnpm-lock\.yaml|requirements[\w*-]*\.txt|pyproject\.toml"
        r"|go\.(mod|sum)|Cargo\.(toml|lock)|Gemfile(\.lock)?|Dockerfiles?|lockfiles?|python|javascript)\b|\bsha256:",
        re.I,
    ),
    "web address": re.compile(
        r"https?://|\bwww\.|\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b"
        r"|\b[a-z0-9-]+\.(com|io|org|net|dev|ai|co|app|cloud|sh|me|gov|edu|us|uk|info|tech|xyz|so)\b",
        re.I,
    ),
}


def check(plugin: Path) -> list[str]:
    problems = []
    for path in sorted(plugin.rglob("*")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(plugin)
        urls_allowed = rel == Path("README.md") or path.suffix == ".json"
        for rule, pattern in RULES.items():
            if rule == "web address" and urls_allowed:
                continue
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                problems.append(f"{plugin.relative_to(ROOT)}/{rel}:{line}: {rule}: {match.group(0)!r}")
    return problems


problems = [p for plugin in DIRECTORY_PLUGINS for p in check(ROOT / plugin)]
if problems:
    print("Text the Claude directory's word check refuses:\n" + "\n".join(f"  - {p}" for p in problems))
    sys.exit(1)
print(f"OK: no directory word-check hits in {', '.join(DIRECTORY_PLUGINS)}")
