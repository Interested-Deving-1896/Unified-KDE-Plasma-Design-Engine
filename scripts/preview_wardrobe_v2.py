#!/usr/bin/env python3
"""Build a read-only preview of a Penguins' Wardrobe v2 recipe.

This tool parses recipe metadata and lists intended package and sysroot changes.
It never executes Tailor, commands, scripts, package managers, repository updates,
or file overlays. Unsupported mutation surfaces fail closed.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path, PurePosixPath
import sys
from typing import Any

import yaml


class StrictSafeLoader(yaml.SafeLoader):
    """SafeLoader variant that rejects duplicate mapping keys."""


def _construct_mapping(loader: StrictSafeLoader, node: yaml.MappingNode, deep: bool = False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise ValueError("recipe mapping keys must be scalar/hashable") from exc
        if duplicate:
            raise ValueError(f"duplicate YAML key: {key}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


StrictSafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)

ROOT_KEYS = {
    "name", "description", "author", "release", "distribution",
    "distributions", "branding", "sequence",
}
SEQUENCE_KEYS = {"repositories", "packages", "accessories", "cmds"}


def _load_recipe(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as stream:
            document = yaml.load(stream, Loader=StrictSafeLoader)
    except (OSError, yaml.YAMLError, ValueError) as exc:
        raise ValueError(f"cannot read recipe {path}: {exc}") from exc
    if not isinstance(document, dict):
        raise ValueError(f"recipe {path} must contain a YAML mapping")
    unknown = set(document) - ROOT_KEYS
    if unknown:
        raise ValueError(f"unsupported top-level recipe keys in {path}: {sorted(unknown)}")
    return document


def select_recipe(recipe_dir: Path, distribution: str) -> Path:
    """Prefer index recipes; otherwise match a distro-specific recipe by its declared codenames."""
    for name in ("index.yaml", "index.yml"):
        candidate = recipe_dir / name
        if candidate.is_file():
            return candidate

    exact = [
        recipe_dir / f"{distribution}.yaml",
        recipe_dir / f"{distribution}.yml",
    ]
    for candidate in exact:
        if candidate.is_file():
            return candidate

    matches: list[Path] = []
    for candidate in sorted((*recipe_dir.glob("*.yaml"), *recipe_dir.glob("*.yml"))):
        recipe = _load_recipe(candidate)
        declared = recipe.get("distribution", recipe.get("distributions"))
        values = [declared] if isinstance(declared, str) else declared
        if isinstance(values, list) and distribution in values:
            matches.append(candidate)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError(
            f"multiple recipe files in {recipe_dir} declare distribution {distribution!r}; "
            "select a single unambiguous recipe"
        )
    raise ValueError(
        f"no recipe in {recipe_dir} matches distribution {distribution!r}; "
        "fallback files must declare supported distribution codenames"
    )


def _string_list(value: Any, field: str, path: Path) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        raise ValueError(f"{field} in {path} must be a list of non-empty strings")
    return value


def _sysroot_targets(recipe_dir: Path) -> list[str]:
    sysroot = recipe_dir / "sysroot"
    if not sysroot.exists():
        return []
    if sysroot.is_symlink() or not sysroot.is_dir():
        raise ValueError(f"sysroot must be a real directory: {sysroot}")
    targets: list[str] = []
    for current, dirs, files in os.walk(sysroot, followlinks=False):
        current_path = Path(current)
        for name in list(dirs):
            candidate = current_path / name
            if candidate.is_symlink():
                raise ValueError(f"symlinks are not accepted in sysroot: {candidate}")
        for name in files:
            candidate = current_path / name
            if candidate.is_symlink() or not candidate.is_file():
                raise ValueError(f"only regular files are accepted in sysroot: {candidate}")
            relative = candidate.relative_to(sysroot)
            if not relative.parts or any(part in (".", "..") for part in relative.parts):
                raise ValueError(f"unsafe sysroot path: {relative}")
            targets.append("/" + relative.as_posix())
    return sorted(targets)


def _validate_distribution(recipe: dict[str, Any], distribution: str, path: Path) -> None:
    declared = recipe.get("distribution", recipe.get("distributions"))
    if declared is None:
        return
    values = [declared] if isinstance(declared, str) else declared
    if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
        raise ValueError(f"distribution(s) in {path} must be a string or list of strings")
    if distribution not in values:
        raise ValueError(
            f"{path} declares distributions {values!r}, not requested {distribution!r}"
        )


def build_wardrobe_plan(recipe_dir: Path, wardrobe_root: Path, distribution: str) -> list[str]:
    """Resolve a costume/accessory graph into descriptive, non-applying plan lines."""
    if not distribution or any(ch.isspace() for ch in distribution):
        raise ValueError("distribution must be a non-empty distro codename")
    if not recipe_dir.is_dir():
        raise ValueError(f"recipe directory does not exist: {recipe_dir}")

    plan: list[str] = []
    visited: set[Path] = set()
    active: set[Path] = set()

    def visit(directory: Path, label: str) -> None:
        resolved = directory.resolve()
        if resolved in active:
            raise ValueError(f"accessory cycle detected at {label}")
        if resolved in visited:
            return
        if not directory.is_dir():
            raise ValueError(f"recipe directory does not exist: {directory}")
        active.add(resolved)
        recipe_path = select_recipe(directory, distribution)
        recipe = _load_recipe(recipe_path)
        _validate_distribution(recipe, distribution, recipe_path)
        name = recipe.get("name", directory.name)
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"name in {recipe_path} must be a non-empty string")
        plan.append(f"recipe: {label} ({name}) [{recipe_path.name}]")

        if recipe.get("branding"):
            raise ValueError(f"branding replacement is not previewed: {recipe_path}")
        for unsupported in ("packages.yaml", "packages.yml", "packages.preseed"):
            if (directory / unsupported).exists():
                raise ValueError(f"{unsupported} requires separate review and is not previewed: {directory}")
        if (directory / "scripts").exists():
            raise ValueError(f"recipe scripts are not previewed or executed: {directory / 'scripts'}")
        if recipe.get("finalize"):
            raise ValueError(f"finalize commands/configuration are not previewed: {recipe_path}")

        sequence = recipe.get("sequence", {})
        if not isinstance(sequence, dict):
            raise ValueError(f"sequence in {recipe_path} must be a mapping")
        unknown = set(sequence) - SEQUENCE_KEYS
        if unknown:
            raise ValueError(f"unsupported sequence keys in {recipe_path}: {sorted(unknown)}")
        if sequence.get("cmds"):
            raise ValueError(f"sequence.cmds are executable and are not accepted: {recipe_path}")
        repositories = sequence.get("repositories", {})
        if repositories not in (None, {}):
            raise ValueError(
                f"repository configuration/update is outside the safe preview subset: {recipe_path}"
            )

        for package in _string_list(sequence.get("packages"), "sequence.packages", recipe_path):
            plan.append(f"package intent: {package} (availability not checked)")
        for target in _sysroot_targets(directory):
            plan.append(f"sysroot overlay intent: {target} (content not copied; review required)")

        accessories = _string_list(
            sequence.get("accessories"), "sequence.accessories", recipe_path
        )
        for accessory in accessories:
            normalized = PurePosixPath(accessory)
            parts = normalized.parts
            if normalized.is_absolute() or not parts or any(p in ("", ".", "..") for p in parts):
                raise ValueError(f"unsafe accessory reference in {recipe_path}: {accessory!r}")
            if parts[0] == "accessories":
                parts = parts[1:]
            if not parts:
                raise ValueError(f"empty accessory reference in {recipe_path}")
            child = wardrobe_root.joinpath("accessories", *parts)
            try:
                child.resolve().relative_to(wardrobe_root.resolve())
            except ValueError as exc:
                raise ValueError(f"accessory path escapes Wardrobe root: {accessory!r}") from exc
            visit(child, "accessories/" + "/".join(parts))
        active.remove(resolved)
        visited.add(resolved)

    visit(recipe_dir, recipe_dir.name)
    if not plan:
        return ["No declarative package or file-overlay intent found."]
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe_dir", type=Path, help="costume directory containing index.yaml or a distro recipe")
    parser.add_argument("--wardrobe-root", type=Path, required=True, help="path to the Wardrobe v2 root")
    parser.add_argument("--distribution", required=True, help="target distro codename, e.g. trixie")
    args = parser.parse_args()
    try:
        plan = build_wardrobe_plan(args.recipe_dir, args.wardrobe_root, args.distribution)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("WARDROBE V2 PREVIEW ONLY — no files, packages, repositories, or system state were changed.")
    for item in plan:
        print(f"- {item}")
    print("Commands, scripts, branding, preseed, repository operations, and apply actions are not supported.")
    print("Package availability, file contents, compatibility, and reversibility are not verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
