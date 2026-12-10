#!/usr/bin/env python3
"""Import extra apps from Unleashed and RogueMaster into the Momentum tree.

Every decision lives here, so it can be tested on a normal computer:

  import  scan Momentum and both sources, drop blocklisted apps and jammers,
          group duplicates, copy each group's winner into applications_user/
  clean-faps  before an fbt build round, delete imported apps' old .fap files
  prune   after an fbt build round, drop imported apps that produced no .fap and
          fall back to the next-best copy (exit 3 when the tree changed)
  report  write the apps report and apply the release gates (exit 1 on failure)

Manifests (application.fam) are read with regular expressions, never executed.
"""

import argparse
import dataclasses
import json
import pathlib
import re
import shutil
import sys

SOURCES = ("momentum", "unleashed", "roguemaster")
PREFIX = {"unleashed": "unl", "roguemaster": "rm"}
FAP_TYPES = {"EXTERNAL", "MENUEXTERNAL"}
MOMENTUM_DIRS = ["services", "main", "settings", "system", "debug", "external", "examples", "drivers"]
SOURCE_DIRS = {"unleashed": ["main", "system", "examples"], "roguemaster": ["external", "main", "system"]}
DROP_LIMIT = 0.25
TGZ_LIMIT = 209_715_200  # 200 MB
# "jammer" and "jamming" anywhere (WiFiJammer), "jam"/"jams" as a word (nrf24_jam, Jams 2.4GHz), "disrupt".
JAMMER = re.compile(r"jammer|jamming|(?<![a-z])jams?(?![a-z])|disrupt", re.IGNORECASE)
# Apps that watch for jamming (detectors, watchdogs) mention it too but do not jam.
DETECTOR = re.compile(r"detect|watchdog", re.IGNORECASE)
# fbt refuses app IDs outside this pattern; Momentum uses that to switch apps off (".cli_gui").
FBT_APPID = re.compile(r"^[a-z0-9_]+$")
# Momentum folders an import may replace: external apps, and debug apps (left out of releases).
# Example apps stay pinned: Momentum leaves them out of releases on purpose, so a copy of
# the same example from another firmware stays out too.
REPLACEABLE_DIRS = {"external", "debug"}
# If more apps than this fail in one round without a single error line, fbt itself stopped.
SILENT_FAILURE_LIMIT = 20
# Manifest keywords other firmwares' fbt knows and Momentum's rejects ("unexpected keyword
# argument"), so the whole app fails to load. Imports drop them. fap_exclude_libs only keeps
# libgcc out of the link; without it the app links libgcc as Momentum's own apps do.
FOREIGN_KEYWORDS = re.compile(r"^[ \t]*fap_exclude_libs\s*=\s*\[[^\]]*\],?[ \t]*\n", re.MULTILINE)
REPO = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_STATE = REPO / "firmware" / "work" / "acacia-apps.json"


@dataclasses.dataclass(frozen=True)
class AppInfo:
    appid: str
    apptype: str
    name: str
    version: tuple | None
    weburl: str
    description: str


@dataclasses.dataclass
class Candidate:
    source: str
    folder: pathlib.Path
    apps: list
    referenced: bool = False  # other code in the Momentum tree includes files from this folder

    @property
    def main(self):
        return next((a for a in self.apps if a.apptype in FAP_TYPES), self.apps[0])

    @property
    def key(self):
        return f"{self.source}:{self.main.appid}"

    @property
    def rel(self):
        """Path below the tree's applications/ folder, e.g. external/snake_game."""
        parts = self.folder.parts
        i = len(parts) - 1 - parts[::-1].index("applications")
        return "/".join(parts[i + 1 :])

    @property
    def dest_name(self):
        if self.source == "momentum":
            return self.folder.name
        return f"{PREFIX[self.source]}_{self.rel.replace('/', '_')}"

    @property
    def built_ids(self):
        """App IDs fbt builds into a .fap of their own: the main app and every other external app."""
        return [self.main.appid] + [a.appid for a in self.apps if a.apptype == "EXTERNAL" and a is not self.main]

    def match_keys(self):
        keys = set()
        for app in self.apps:
            keys.add(("id", app.appid))
            # A plugin's name ("menu", "link") is not shown in the Apps menu, so it can't clash
            if app.apptype != "PLUGIN" and norm_name(app.name):
                keys.add(("name", norm_name(app.name)))
        return keys


# ------------------------------------------------------------------ parsing


def _field(block, name):
    m = re.search(rf'\b{name}\s*=\s*"((?:[^"\\]|\\.)*)"', block)
    return m.group(1) if m else ""


def _shared_args(text, name):
    """A dict passed as **name, rewritten as keyword arguments so _field can read it."""
    m = re.search(rf"^{name}\s*=\s*\{{(.*?)^\}}", text, re.MULTILINE | re.DOTALL)
    if not m:
        return ""
    return re.sub(r'"(\w+)"\s*:', r"\1=", m.group(1))


def parse_manifest(text):
    text = re.sub(r"^[ \t]*#.*$", "", text, flags=re.MULTILINE)  # commented-out App( blocks
    apps = []
    for block in re.split(r"(?<![\w.])App\(", text)[1:]:
        block = block + "".join(_shared_args(text, n) for n in re.findall(r"\*\*(\w+)", block))
        appid = _field(block, "appid")
        if not appid:
            continue
        apptype = re.search(r"apptype\s*=\s*FlipperAppType\.(\w+)", block)
        version = re.search(r'fap_version\s*=\s*(?:"([^"]*)"|\(([^)]*)\))', block)
        raw = None
        if version:
            raw = (
                version.group(1)
                if version.group(1) is not None
                else version.group(2).replace(",", ".").replace(" ", "")
            )
        apps.append(
            AppInfo(
                appid=appid,
                apptype=apptype.group(1) if apptype else "",
                name=_field(block, "name"),
                version=parse_version(raw),
                weburl=_field(block, "fap_weburl"),
                description=_field(block, "fap_description"),
            )
        )
    return apps


def norm_name(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def norm_url(url):
    url = (url or "").strip().lower().replace("http://", "https://", 1)
    url = url.rstrip("/")
    url = url.removesuffix(".git")
    return url.rstrip("/")


def parse_version(raw):
    if raw is None:
        return None
    if isinstance(raw, (tuple, list)):
        version = tuple(raw) if raw and all(isinstance(p, int) for p in raw) else None
    else:
        parts = str(raw).strip().split(".")
        if not parts or not all(p.isdigit() for p in parts):
            return None
        version = tuple(int(p) for p in parts)
    while version and len(version) > 1 and version[-1] == 0:
        version = version[:-1]  # "1" and "1.0" are the same version
    return version


def is_jammer(app, folder=""):
    text = f"{app.appid}\n{folder}\n{app.name}\n{app.description}"
    return bool(JAMMER.search(text)) and not DETECTOR.search(text)


def load_list(path):
    """Blocklist lines: 'source:appid  # reason'. Overrides lines: 'appid = source:appid'."""
    entries = {}
    for line in pathlib.Path(path).read_text().splitlines():
        content, _, comment = line.partition("#")
        content = content.strip()
        if not content:
            continue
        if "=" in content:
            key, _, value = content.partition("=")
            entries[key.strip()] = value.strip()
        else:
            entries[content] = comment.strip()
    return entries


# ------------------------------------------------------------------ scanning and ranking


def scan(root, source, subdirs, skipped=None):
    """Candidates under root/applications/<subdirs>. Manifests whose app type can't be read
    are added to skipped (when given) so the report can list them."""
    cands = []
    for sub in subdirs:
        base = pathlib.Path(root, "applications", sub)
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            manifest = entry / "application.fam"
            if entry.name.startswith(".") or not manifest.is_file():
                continue
            apps = parse_manifest(manifest.read_text(errors="replace"))
            if not apps:
                continue
            if source != "momentum" and not any(a.apptype in FAP_TYPES for a in apps):
                if skipped is not None and any(not a.apptype for a in apps):
                    skipped.append(
                        {
                            "source": source,
                            "appid": apps[0].appid,
                            "name": apps[0].name,
                            "reason": "manifest not understood (app type not found)",
                        }
                    )
                continue
            cands.append(Candidate(source, entry, apps))
    return cands


SOURCE_SUFFIXES = {".c", ".h", ".cpp", ".hpp", ".cc", ".fam", ".scons", ".py"}
SKIP_DIRS = {".git", "build", "dist", "toolchain", "applications_user"}


def external_references(root):
    """Names of applications/external folders that code outside them refers to."""
    pattern = re.compile(r"applications/external/([^/\"'\s>]+)/")
    names = set()
    root = pathlib.Path(root)
    stack = [root]
    while stack:
        d = stack.pop()
        for entry in d.iterdir():
            if entry.is_dir():
                if entry.name not in SKIP_DIRS:
                    stack.append(entry)
            elif entry.suffix in SOURCE_SUFFIXES:
                rel = entry.relative_to(root).as_posix()
                for name in pattern.findall(entry.read_text(errors="replace")):
                    if not rel.startswith(f"applications/external/{name}/"):
                        names.add(name)
    return names


def group_duplicates(cands):
    parent = list(range(len(cands)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for i, c in enumerate(cands):
        for k in c.match_keys():
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    groups = {}
    for i, c in enumerate(cands):
        groups.setdefault(find(i), []).append(c)
    return list(groups.values())


def _pinned(c, group):
    """A Momentum copy that must not be replaced."""
    if c.source != "momentum":
        return False
    if c.referenced or c.rel.split("/")[0] not in REPLACEABLE_DIRS or c.rel.count("/") != 1:
        return True
    others = set().union(*(o.match_keys() for o in group if o.source != "momentum")) if group else set()
    for app in c.apps:
        if ("id", app.appid) not in others and ("name", norm_name(app.name)) not in others:
            return True
    return False


def _superseded(c, group):
    url = norm_url(c.main.weburl)
    if not url or c.main.version is None:
        return False
    return any(
        o is not c and norm_url(o.main.weburl) == url and o.main.version is not None and o.main.version > c.main.version
        for o in group
    )


def _unloadable(c):
    """A Momentum copy that never reaches a release package: fbt refuses its app ID
    (Momentum's way of switching an app off), or it is a debug app."""
    return c.source == "momentum" and (not FBT_APPID.match(c.main.appid) or c.rel.split("/")[0] == "debug")


def _supersedes_momentum(c, group):
    url = norm_url(c.main.weburl)
    return (
        bool(url)
        and c.main.version is not None
        and any(
            o.source == "momentum"
            and norm_url(o.main.weburl) == url
            and o.main.version is not None
            and c.main.version > o.main.version
            for o in group
        )
    )


def _override_target(group, overrides):
    for c in group:
        for app in c.apps:
            if app.appid in overrides:
                return overrides[app.appid]
    return None


def rank(group, failed, overrides):
    target = _override_target(group, overrides)

    def is_target(c):
        if not target:
            return False
        source, _, appid = target.partition(":")
        return c.source == source and any(a.appid == appid for a in c.apps)

    return sorted(
        group,
        key=lambda c: (
            0 if _pinned(c, group) and not _unloadable(c) else 1,
            1 if c.key in failed or _unloadable(c) else 0,
            0 if is_target(c) else 1,
            1 if _superseded(c, group) else 0,
            0 if _supersedes_momentum(c, group) else 1,
            SOURCES.index(c.source),
            c.dest_name,
        ),
    )


def explain(ranked, failed, overrides):
    w = ranked[0]
    if len(ranked) == 1:
        return "only copy"
    if _pinned(w, ranked) and not _unloadable(w):
        return "Momentum's copy is kept (built in, used by other Momentum code, or its folder holds other apps)"
    if any(_unloadable(c) for c in ranked[1:]):
        return "Momentum's copy is not in its release package (switched off, or a debug app)"
    if any(c.key in failed for c in ranked):
        reason = "next-best copy after a build failure"
    elif _override_target(ranked, overrides):
        reason = "overrides.txt"
    elif any(_superseded(c, ranked) for c in ranked[1:]):
        reason = "newer version of the same project"
    else:
        reason = "source order (Momentum, Unleashed, RogueMaster)"
    return reason


def drop_ratio_ok(imported, dropped, limit=DROP_LIMIT):
    return imported == 0 or dropped / imported <= limit


# ------------------------------------------------------------------ state


def _cand_to_json(c):
    return {
        "source": c.source,
        "folder": str(c.folder),
        "referenced": c.referenced,
        "apps": [dataclasses.asdict(a) for a in c.apps],
    }


def _cand_from_json(d):
    apps = [AppInfo(**{**a, "version": tuple(a["version"]) if a["version"] else None}) for a in d["apps"]]
    return Candidate(d["source"], pathlib.Path(d["folder"]), apps, d.get("referenced", False))


def _held_path(state, c):
    return pathlib.Path(state["held_root"], c.rel.replace("/", "__"))


def _apply_winner(state, group_state, old, new):
    """Move folders in the Momentum tree from the old winner to the new one."""
    user = pathlib.Path(state["momentum_root"], "applications_user")
    group = [_cand_from_json(d) for d in group_state["candidates"]]
    if old is not None and old.source != "momentum":
        shutil.rmtree(user / old.dest_name, ignore_errors=True)
    if new.source == "momentum":
        for c in group:
            held = _held_path(state, c)
            if c.source == "momentum" and held.exists():
                shutil.move(str(held), str(c.folder))
    else:
        shutil.copytree(new.folder, user / new.dest_name, symlinks=True)
        manifest = user / new.dest_name / "application.fam"
        manifest.write_text(FOREIGN_KEYWORDS.sub("", manifest.read_text(errors="replace")))
        for c in group:
            if c.source == "momentum" and c.folder.exists():
                held = _held_path(state, c)
                held.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(c.folder), str(held))
    group_state["winner"] = new.key


def cmd_import(args):
    state_path = pathlib.Path(args.state)
    momentum = pathlib.Path(args.momentum)
    blocklist = load_list(args.blocklist)
    overrides = load_list(args.overrides)
    state = {
        "momentum_root": str(momentum),
        "held_root": str(momentum.parent / "acacia-apps-held"),
        "overrides": overrides,
        "groups": [],
        "blocked": [],
        "skipped": [],
    }
    shutil.rmtree(state["held_root"], ignore_errors=True)

    cands = scan(momentum, "momentum", MOMENTUM_DIRS)
    used = external_references(momentum)
    for c in cands:
        c.referenced = c.rel.startswith("external/") and c.folder.name in used
    for source, root in (("unleashed", args.unleashed), ("roguemaster", args.roguemaster)):
        for c in scan(root, source, SOURCE_DIRS[source], state["skipped"]):
            reason = blocklist.get(c.key, blocklist.get(f"*:{c.main.appid}"))
            if reason is None and any(is_jammer(a, c.folder.name) for a in c.apps):
                reason = "jammer (its name or description says it jams)"
            if reason is not None:
                state["blocked"].append(
                    {"source": source, "appid": c.main.appid, "name": c.main.name, "reason": reason or "blocklist.txt"}
                )
                continue
            cands.append(c)

    for group in group_duplicates(cands):
        if all(c.source == "momentum" for c in group):
            continue
        ranked = rank(group, set(), overrides)
        group_state = {
            "candidates": [_cand_to_json(c) for c in ranked],
            "winner": None,
            "reason": explain(ranked, set(), overrides),
            "failures": [],
        }
        if ranked[0].source == "momentum":
            group_state["winner"] = ranked[0].key
        else:
            _apply_winner(state, group_state, None, ranked[0])
        state["groups"].append(group_state)

    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=1))
    imported = sum(1 for g in state["groups"] if not g["winner"].startswith("momentum:"))
    print(f"acacia_apps: {imported} apps imported, {len(state['blocked'])} blocked, {len(state['groups'])} groups")
    return 0


def _imported_winners(state):
    for g in state["groups"]:
        if g["winner"] and not g["winner"].startswith("momentum:"):
            yield next(c for c in map(_cand_from_json, g["candidates"]) if c.key == g["winner"])


def cmd_clean_faps(args):
    """Delete imported apps' .fap files so a build round proves each one builds now.

    A Momentum app that an import replaced may share its app ID and leave an
    old .fap behind, which would otherwise look like a successful build.
    """
    state = json.loads(pathlib.Path(args.state).read_text())
    for c in _imported_winners(state):
        for appid in c.built_ids:
            for fap in pathlib.Path(args.build_dir, ".extapps").rglob(f"{appid}.fap"):
                fap.unlink()
    return 0


def _fap_built(build_dir, appid):
    return any(pathlib.Path(build_dir, ".extapps").rglob(f"{appid}.fap"))


def cmd_prune(args):
    state_path = pathlib.Path(args.state)
    state = json.loads(state_path.read_text())
    log_lines = (
        pathlib.Path(args.log).read_text(errors="replace").splitlines() if pathlib.Path(args.log).exists() else []
    )
    changed = False
    silent = 0
    for g in state["groups"]:
        if g["winner"] is None:
            continue  # every copy already failed; nothing of this group ships
        group = [_cand_from_json(d) for d in g["candidates"]]
        winner = next(c for c in group if c.key == g["winner"])
        if winner.source == "momentum":
            continue
        # Built, but calls firmware functions this build doesn't export: it would not load
        unresolved = [
            line.strip()
            for line in log_lines
            for appid in winner.built_ids
            if f"/{appid}.fap: app may not be runnable" in line
        ]
        if all(_fap_built(args.build_dir, appid) for appid in winner.built_ids) and not unresolved:
            continue
        needle = f"applications_user/{winner.dest_name}/"
        mentions = unresolved + [line.strip() for line in log_lines if needle in line]
        # Real errors first, then whatever else mentions the folder (compile lines)
        errors = [m for m in mentions if re.search(r"error|failed", m, re.IGNORECASE)]
        errors = (errors + [m for m in mentions if m not in errors])[:5]
        if not errors:
            silent += 1
        g["failures"].append(
            {"key": winner.key, "name": winner.main.name, "error": "\n".join(errors) or "no .fap was produced"}
        )
        failed = {f["key"] for f in g["failures"]}
        ranked = rank(group, failed, state["overrides"])
        new = ranked[0]
        if new.key in failed:
            # Every copy failed: nothing of this group ships.
            shutil.rmtree(
                pathlib.Path(state["momentum_root"], "applications_user", winner.dest_name), ignore_errors=True
            )
            g["winner"] = None
        else:
            _apply_winner(state, g, winner, new)
        g["reason"] = explain(ranked, failed, state["overrides"])
        changed = True
    if silent > SILENT_FAILURE_LIMIT:
        print(
            f"acacia_apps: {silent} apps produced no .fap and no error line; "
            "fbt seems to have stopped early (see the log)",
            file=sys.stderr,
        )
        return 2
    state["groups"] = [g for g in state["groups"] if g["winner"] is not None or g["failures"]]
    state_path.write_text(json.dumps(state, indent=1))
    return 3 if changed else 0


# ------------------------------------------------------------------ report


def cmd_report(args):
    state = json.loads(pathlib.Path(args.state).read_text())
    groups = state["groups"]
    shipped = [g for g in groups if g["winner"] and not g["winner"].startswith("momentum:")]
    failures = [f for g in groups for f in g["failures"]]
    attempted = len(shipped) + len(failures)
    replaced = [g for g in shipped if any(c["source"] == "momentum" for c in g["candidates"])]
    dupes = [g for g in groups if len(g["candidates"]) > 1]

    def main_of(d):
        return next((a for a in d["apps"] if a["apptype"] in FAP_TYPES), d["apps"][0])

    def key_of(d):
        return f"{d['source']}:{main_of(d)['appid']}"

    def label(d):
        main = main_of(d)
        version = ".".join(map(str, main["version"])) if main["version"] else "?"
        return f"{d['source']}:{main['appid']} ({main['name']}, v{version})"

    out = [
        "# Acacia extra apps report",
        "",
        f"- Imported and shipped: {len(shipped)}",
        f"- Momentum apps replaced by a better copy: {len(replaced)}",
        f"- Dropped because they did not build against Momentum: {len(failures)}",
        f"- Blocked: {len(state['blocked'])}",
        f"- Not imported because the manifest could not be read: {len(state.get('skipped', []))}",
        f"- Duplicate groups resolved: {len(dupes)}",
        "",
        "## Shipped imports",
        "",
    ]
    for g in sorted(shipped, key=lambda g: g["winner"]):
        w = next(d for d in g["candidates"] if key_of(d) == g["winner"])
        out.append(f"- {label(w)}")
    out += ["", "## Duplicates", ""]
    for g in sorted(dupes, key=lambda g: g["winner"] or ""):
        others = ", ".join(label(d) for d in g["candidates"] if key_of(d) != g["winner"])
        out.append(f"- **{g['winner'] or 'none (every copy failed)'}** — {g['reason']}; over {others}")
    out += ["", "## Dropped (did not build)", ""]
    for f in sorted(failures, key=lambda f: f["key"]):
        first = f["error"].splitlines()[0] if f["error"] else ""
        out.append(f"- {f['key']} ({f['name']}): `{first}`")
    out += ["", "## Blocked", ""]
    for b in sorted(state["blocked"], key=lambda b: (b["source"], b["appid"])):
        out.append(f"- {b['source']}:{b['appid']} ({b['name']}): {b['reason']}")
    out += ["", "## Not imported (manifest not understood)", ""]
    for b in sorted(state.get("skipped", []), key=lambda b: (b["source"], b["appid"])):
        out.append(f"- {b['source']}:{b['appid']} ({b['name']}): {b['reason']}")

    ok = True
    if not drop_ratio_ok(attempted, len(failures)):
        print(
            f"acacia_apps: {len(failures)} of {attempted} imported apps failed to build "
            f"(limit {int(DROP_LIMIT * 100)}%)",
            file=sys.stderr,
        )
        ok = False
    if args.tgz:
        size = pathlib.Path(args.tgz).stat().st_size
        out[2:2] = [f"- Update package size: {size / 1_048_576:.1f} MB"]
        if size > TGZ_LIMIT:
            print(f"acacia_apps: update package is {size} bytes (limit {TGZ_LIMIT})", file=sys.stderr)
            ok = False
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text("\n".join(out) + "\n")
    return 0 if ok else 1


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--state", default=str(DEFAULT_STATE))
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("import", parents=[common])
    for opt in ("--momentum", "--unleashed", "--roguemaster", "--blocklist", "--overrides"):
        p.add_argument(opt, required=True)
    p = sub.add_parser("prune", parents=[common])
    p.add_argument("--build-dir", required=True)
    p.add_argument("--log", required=True)
    p = sub.add_parser("clean-faps", parents=[common])
    p.add_argument("--build-dir", required=True)
    p = sub.add_parser("report", parents=[common])
    p.add_argument("--out", required=True)
    p.add_argument("--tgz")
    args = parser.parse_args(argv)
    commands = {"import": cmd_import, "clean-faps": cmd_clean_faps, "prune": cmd_prune, "report": cmd_report}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
