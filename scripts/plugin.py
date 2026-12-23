"""Check, refresh and package the VibePaper plugin without network access."""

import argparse
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/"
SKILLS = {
    "vibepaper-guide", "vibepaper-cinematic-prompting", "vibepaper-compare-models",
    "vibepaper-credits-and-cost", "vibepaper-generate-image", "vibepaper-generate-video",
    "vibepaper-iterate-and-edit", "vibepaper-voice-and-music",
}


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def adapters(plugin, mcp):
    identity = {key: plugin[key] for key in (
        "name", "version", "description", "author", "homepage", "repository", "license"
    )}
    name = identity["name"]
    catalog = {
        "name": f"{name}-plugins",
        "owner": plugin["author"],
        "metadata": {"description": plugin["description"]},
        "plugins": [{"name": name, "source": "./", "description": plugin["description"]}],
    }
    ui = plugin["extensions"]["com.openai"]["interface"]
    url = mcp["mcpServers"][name]["url"]
    return {
        ".agents/plugins/marketplace.json": {
            "name": catalog["name"],
            "interface": {"displayName": ui["displayName"]},
            "plugins": [{
                "name": name,
                "source": {"source": "local", "path": "./"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": ui["category"],
            }],
        },
        ".claude-plugin/marketplace.json": catalog,
        ".claude-plugin/plugin.json": identity,
        ".cursor-plugin/marketplace.json": catalog,
        ".cursor-plugin/plugin.json": {
            **identity,
            "displayName": ui["displayName"],
            "logo": ui["logo"].removeprefix("./"),
            "keywords": plugin["keywords"],
            "category": "integrations",
            "tags": ["vibepaper", "ai-video", "ai-image", "generative-media", "mcp"],
            "mcpServers": "./.mcp.json",
        },
        ".mcp.json": {"mcpServers": {name: {"type": "http", "url": url}}},
        # Antigravity loads this file when portable plugin support is disabled.
        "mcp_config.json": {"mcpServers": {name: {"serverUrl": url}}},
    }


def check_skills():
    files = sorted((ROOT / "skills").rglob("SKILL.md"))
    expected = {ROOT / "skills" / name / "SKILL.md" for name in SKILLS}
    if set(files) != expected:
        raise SystemExit(f"Unexpected or missing skills: {set(files) ^ expected}")
    for path in files:
        text = path.read_text(encoding="utf-8")
        header, separator, body = text.removeprefix("---\n").partition("\n---\n")
        if not (text.startswith("---\n") and separator and body.strip()
                and f"name: {path.parent.name}" in header.splitlines()
                and re.search(r"^description:\s*(?:>-\s+)?[^\s>|]", header, re.M)):
            raise SystemExit(f"Invalid skill metadata or body: {path}")
        for link in re.findall(r"\]\((\.\./[^)]+/SKILL\.md)\)", body):
            if (path.parent / link).resolve() not in expected:
                raise SystemExit(f"Unknown skill link in {path}: {link}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="Refresh checked-in client files")
    parser.add_argument("--zip", type=Path, help="Write an installable ZIP after validation")
    args = parser.parse_args()
    plugin, mcp = read_json("plugin.json"), read_json("mcp.json")
    if plugin["$schema"] != SCHEMA + "plugin.schema.json" or plugin["name"] != "vibepaper":
        raise SystemExit("Unexpected plugin name or schema")
    if mcp != {"$schema": SCHEMA + "mcp.schema.json", "mcpServers": {
        "vibepaper": {"type": "streamable-http", "url": "https://mcp.vibepaper.io/mcp"}
    }}:
        raise SystemExit("Expected only the hosted VibePaper MCP server with no credentials")
    skills = check_skills()
    overlay = plugin["extensions"]["com.openai"]
    if ROOT / overlay["onboardingSkill"] not in skills:
        raise SystemExit("The onboarding skill must be bundled")
    if not re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]):
        raise SystemExit("Expected a release version such as 1.1.0")
    files = adapters(plugin, mcp)
    for name, data in files.items():
        path = ROOT / name
        if args.sync:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        if not path.is_file() or read_json(name) != data:
            raise SystemExit(f"Outdated {name}. Run python3 scripts/plugin.py --sync")
    assets = {Path(overlay["interface"][key]) for key in ("logo", "composerIcon")}
    if any(asset.parent != Path("assets") for asset in assets):
        raise SystemExit("Package icons must be in assets/")
    paths = [ROOT / name for name in (
        "plugin.json", "mcp.json", "README.md", "CHANGELOG.md", "LICENSE", *assets, *files
    )] + skills
    for path in paths:
        if not path.is_file() or path.resolve() != path:
            raise SystemExit(f"Missing or linked package file: {path}")
    print(f"VibePaper {plugin['version']}: {len(skills)} skills, 1 MCP server")
    if args.zip:
        args.zip.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(args.zip, "x") as archive:
            for path in sorted(paths):
                info = ZipInfo("vibepaper/" + path.relative_to(ROOT).as_posix())
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
        print(args.zip)


if __name__ == "__main__":
    main()
