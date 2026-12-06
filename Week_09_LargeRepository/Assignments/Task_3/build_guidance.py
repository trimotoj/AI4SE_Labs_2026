"""Index the DragonRider snapshot at directory granularity for Codex."""

import argparse
import os
from pathlib import Path
from xml.etree import ElementTree


MAVEN = {"m": "http://maven.apache.org/POM/4.0.0"}
GUIDANCE = "AGENTS.md"
WORKSPACE_METADATA = {".agents", ".aws", ".codex", ".git"}


def pom_field(directory, field):
    tree = ElementTree.parse(directory / "pom.xml")
    return " ".join((tree.findtext(f"m:{field}", default="", namespaces=MAVEN) or "").split())


def purpose(path, files):
    parts = path.parts
    extensions = {file.suffix for file in files}
    if path.name == "src":
        return "Maven source tree. Follow the child guides for production code, resources, or tests."
    if "test" in parts:
        return "Test code or fixtures. Use these examples to corroborate production behavior."
    if "resources" in parts:
        return "Runtime resources. Inspect configuration, templates, schema, and static assets here."
    if "java" in parts:
        return "Java package tree. Follow declarations and their call sites to verify behavior."
    if extensions.intersection({".css", ".js", ".html", ".png", ".ftl"}):
        return "Web assets. Verify file names against the servlet, template, or web page that serves them."
    if "main" in parts:
        return "Production source layout. Find Java code, build inputs, or packaged resources in the listed children."
    return "Project files or support material for this part of the repository."


def entries(items):
    listed = ", ".join(f"`{item.name}`" for item in items[:18])
    if len(items) > 18:
        listed += f", plus {len(items) - 18} more"
    return listed


def render(root, directory, modules):
    path = directory.relative_to(root)
    contents = sorted(
        entry for entry in directory.iterdir()
        if entry.name != GUIDANCE and (directory != root or entry.name not in WORKSPACE_METADATA)
    )
    children = [entry for entry in contents if entry.is_dir() and not entry.is_symlink()]
    files = [entry for entry in contents if entry.is_file()]
    lines = [f"# DragonRider | `{path.as_posix()}`", "", "Generated from the course source snapshot.", ""]
    if directory == root:
        lines += [
            "DragonRider is a multi-module Maven project for Java feature toggles. "
            "Use the root `pom.xml` for reactor configuration and the module POMs for their dependencies. "
            "Verify the actual Java package and resource paths because the snapshot uses adapted names.",
            "",
            "For repository questions, use the module map below. Read the relevant module guide and "
            "follow its child guides as needed. Verify claims against source or tests and cite relative paths.",
            "",
            "## Maven modules",
            "",
        ]
        for module, description in modules.items():
            lines.append(f"- [{module.name}]({module.name}/{GUIDANCE}) — {description}")
        lines.append("")
    elif directory in modules:
        lines += [modules[directory], "", "Verify coordinates and dependencies in `pom.xml`.", ""]
    else:
        lines += [purpose(path, files), "", f"Parent guide is [../{GUIDANCE}](../{GUIDANCE}).", ""]

    if children:
        guides = ", ".join(f"[{child.name}/]({child.name}/{GUIDANCE})" for child in children if child not in modules)
        if guides:
            lines += [f"Child guides are {guides}.", ""]
    if files:
        lines += [f"Files here include {entries(files)}.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to the supplied DragonRider snapshot")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if not (root / "pom.xml").is_file() or pom_field(root, "artifactId") != "dragon-rider-parent":
        parser.error("expected the DragonRider reactor root")

    directories = []
    for location, children, _ in os.walk(root):
        directory = Path(location)
        if directory == root:
            children[:] = [name for name in children if name not in WORKSPACE_METADATA]
        children.sort()
        directories.append(directory)
    modules = {
        directory: pom_field(directory, "description") or "See this module's Maven configuration and source tree."
        for directory in directories
        if directory.parent == root and (directory / "pom.xml").is_file()
    }
    documents = {directory / GUIDANCE: render(root, directory, modules) for directory in directories}
    conflicts = [path for path, content in documents.items() if path.exists() and path.read_text(encoding="utf-8") != content]
    if conflicts:
        raise SystemExit(f"Existing guide differs from generated content: {conflicts[0]}")
    for path, content in documents.items():
        if not path.exists():
            with path.open("x", encoding="utf-8") as file:
                file.write(content)
    print(f"Verified {len(documents)} AGENTS.md files across {len(directories)} directories and {len(modules)} Maven modules.")


if __name__ == "__main__":
    main()
