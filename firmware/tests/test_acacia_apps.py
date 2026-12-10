"""Host tests for firmware/tools/acacia_apps.py (the extra-apps import tool)."""

import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import acacia_apps as A


def fam(appid, name, apptype="EXTERNAL", version=None, weburl="", description=""):
    lines = [
        "App(",
        f'    appid="{appid}",',
        f'    name="{name}",',
        f"    apptype=FlipperAppType.{apptype},",
    ]
    if version is not None:
        lines.append(f"    fap_version={version},")
    if weburl:
        lines.append(f'    fap_weburl="{weburl}",')
    if description:
        lines.append(f'    fap_description="{description}",')
    lines.append(")")
    return "\n".join(lines) + "\n"


def write_app(root, rel, *fams):
    folder = pathlib.Path(root, rel)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "application.fam").write_text("\n".join(fams))
    (folder / "main.c").write_text("int main(void) { return 0; }\n")
    return folder


def cand(root, source, rel, *fams):
    folder = write_app(root, rel, *fams)
    return A.Candidate(source, folder, A.parse_manifest((folder / "application.fam").read_text()))


class ParsingTest(unittest.TestCase):
    def test_parse_manifest_reads_fields(self):
        text = fam("a", "Alpha", version='"1.2"', weburl="https://x/a", description="d") + fam(
            "b", "Beta", apptype="PLUGIN", version="(1, 2)"
        )
        apps = A.parse_manifest(text)
        self.assertEqual([a.appid for a in apps], ["a", "b"])
        self.assertEqual(apps[0].apptype, "EXTERNAL")
        self.assertEqual(apps[1].apptype, "PLUGIN")
        self.assertEqual(apps[0].name, "Alpha")
        self.assertEqual(apps[0].version, (1, 2))
        self.assertEqual(apps[1].version, (1, 2))
        self.assertEqual(apps[0].weburl, "https://x/a")
        self.assertEqual(apps[0].description, "d")

    def test_parse_manifest_ignores_commented_out_apps(self):
        text = '# App(\n#     appid="old",\n#     name="Old",\n#     apptype=FlipperAppType.EXTERNAL,\n# )\n' + fam(
            "new", "New"
        )
        self.assertEqual([a.appid for a in A.parse_manifest(text)], ["new"])

    def test_versions_equal_up_to_trailing_zeros(self):
        self.assertEqual(A.parse_version("1"), A.parse_version("1.0"))
        self.assertLess(A.parse_version("1.0"), A.parse_version("1.0.1"))

    def test_norm_name(self):
        self.assertEqual(A.norm_name("4 In A Row"), "4inarow")
        self.assertEqual(A.norm_name("4-in-a-row"), "4inarow")

    def test_parse_version(self):
        self.assertEqual(A.parse_version("1.10"), (1, 10))
        self.assertGreater(A.parse_version("1.10"), A.parse_version("1.9"))
        self.assertEqual(A.parse_version((2, 0)), (2,))
        for raw in ("1.2b", "v2", "", None):
            self.assertIsNone(A.parse_version(raw))

    def test_is_jammer(self):
        def app(name, description=""):
            return A.AppInfo("x", "EXTERNAL", name, None, "", description)

        self.assertTrue(A.is_jammer(app("FZ nRF24 Jammer")))
        self.assertTrue(A.is_jammer(app("Radio Tool", "jamming Wi-Fi")))
        self.assertFalse(A.is_jammer(app("Jamboree")))
        self.assertFalse(A.is_jammer(app("Pyjama")))
        # Tools that detect jamming are not jammers
        self.assertFalse(
            A.is_jammer(
                app("Sub-GHz Jammer Detect", "Detects sustained RF carrier waves indicating SubGHz jamming attacks")
            )
        )
        self.assertFalse(A.is_jammer(app("Cerberus", "a passive Sub-GHz RF watchdog. Alerts on jamming")))

    def test_is_jammer_catches_joined_words_ids_and_folders(self):
        def app(name, description="", appid="x"):
            return A.AppInfo(appid, "EXTERNAL", name, None, "", description)

        self.assertTrue(A.is_jammer(app("WiFiJammer")))
        self.assertTrue(A.is_jammer(app("RF Tool", "Jams 2.4GHz")))
        self.assertTrue(A.is_jammer(app("RF Tool", appid="nrf24_jam")))
        self.assertTrue(A.is_jammer(app("BT Tool", "disrupts Bluetooth")))
        self.assertTrue(A.is_jammer(app("RF Lab", "signal generator"), folder="rf_jammer_lab"))
        # An alert is not a detector: this one still jams
        self.assertTrue(A.is_jammer(app("Jam radio and alert user")))
        self.assertFalse(A.is_jammer(app("Pajama Party")))

    def test_parse_manifest_reads_shared_argument_dicts(self):
        text = (
            'COMMON_ARGS = {\n    "apptype": FlipperAppType.EXTERNAL,\n'
            '    "fap_weburl": "https://github.com/x/poa.git",\n    "fap_version": "1.0",\n}\n\n'
            'App(\n    appid="poa",\n    name="Prince",\n    **COMMON_ARGS\n)\n'
        )
        apps = A.parse_manifest(text)
        self.assertEqual(apps[0].apptype, "EXTERNAL")
        self.assertEqual(apps[0].version, (1,))
        self.assertEqual(apps[0].weburl, "https://github.com/x/poa.git")


class GroupingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_groups_by_appid_and_by_name(self):
        m = cand(self.root / "m", "momentum", "applications/external/4inrow", fam("4inrow", "4 In A Row"))
        r = cand(self.root / "r", "roguemaster", "applications/external/four", fam("4_in_a_row", "4 In A Row"))
        o = cand(self.root / "r", "roguemaster", "applications/external/other", fam("other", "Other"))
        groups = A.group_duplicates([m, r, o])
        sizes = sorted(len(g) for g in groups)
        self.assertEqual(sizes, [1, 2])
        pair = next(g for g in groups if len(g) == 2)
        self.assertEqual({c.source for c in pair}, {"momentum", "roguemaster"})

    def test_multi_app_folder_groups_all_ids(self):
        r = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/a",
            fam("a", "A App"),
            fam("a_plugin", "A Plugin", apptype="PLUGIN"),
        )
        m = cand(self.root / "m", "momentum", "applications/external/ap", fam("a_plugin", "Something"))
        groups = A.group_duplicates([r, m])
        self.assertEqual(len(groups), 1)

    def test_plugin_names_do_not_join_groups(self):
        game = cand(
            self.root,
            "roguemaster",
            "applications/external/elementis",
            fam("elementis", "Elementis"),
            fam("elementis_link", "Link", apptype="PLUGIN"),
        )
        link = cand(self.root, "roguemaster", "applications/external/link", fam("link_app", "Link"))
        self.assertEqual(len(A.group_duplicates([game, link])), 2)

    def test_destination_folders_are_unique(self):
        u = cand(self.root / "u", "unleashed", "applications/system/snake_game", fam("snake", "Snake"))
        r = cand(self.root / "r", "roguemaster", "applications/external/snake_game", fam("snake2", "Snake 2"))
        self.assertEqual(u.dest_name, "unl_system_snake_game")
        self.assertEqual(r.dest_name, "rm_external_snake_game")


class RankingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def pair(self, m_version, r_version, m_url="https://github.com/x/app", r_url="https://github.com/x/app"):
        m = cand(
            self.root / "m", "momentum", "applications/external/app", fam("app", "App", version=m_version, weburl=m_url)
        )
        r = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/app2",
            fam("app_rm", "App", version=r_version, weburl=r_url),
        )
        return m, r

    def test_rank_same_weburl_higher_version_wins(self):
        m, r = self.pair('"1.5"', '"2.0"', r_url="HTTP://github.com/x/app.git/")
        self.assertEqual(A.rank([m, r], set(), {})[0], r)

    def test_unparseable_versions_fall_back_to_source_order(self):
        m, r = self.pair('"1.2b"', '"3"')
        self.assertEqual(A.rank([m, r], set(), {})[0], m)

    def test_rank_different_projects_source_order(self):
        m = cand(
            self.root / "m",
            "momentum",
            "applications/external/app",
            fam("app", "App", version='"1.0"', weburl="https://a"),
        )
        u = cand(
            self.root / "u",
            "unleashed",
            "applications/system/app",
            fam("app", "App", version='"9.0"', weburl="https://b"),
        )
        r = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/app",
            fam("app", "App", version='"9.0"', weburl="https://c"),
        )
        self.assertEqual([c.source for c in A.rank([r, u, m], set(), {})], ["momentum", "unleashed", "roguemaster"])

    def test_failed_ranks_last(self):
        m, r = self.pair('"1.5"', '"2.0"')
        self.assertEqual(A.rank([m, r], {"roguemaster:app_rm"}, {})[0], m)

    def test_override_wins(self):
        m, r = self.pair('"9.0"', '"1.0"')
        self.assertEqual(A.rank([m, r], set(), {"app": "roguemaster:app_rm"})[0], r)

    def test_momentum_not_replaceable_outside_external(self):
        m = cand(
            self.root / "m",
            "momentum",
            "applications/system/app",
            fam("app", "App", version='"1.0"', weburl="https://github.com/x/app"),
        )
        r = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/app2",
            fam("app_rm", "App", version='"2.0"', weburl="https://github.com/x/app"),
        )
        self.assertEqual(A.rank([m, r], set(), {"app": "roguemaster:app_rm"})[0], m)

    def test_copy_that_supersedes_momentum_beats_unrelated_same_name(self):
        m = cand(
            self.root / "m",
            "momentum",
            "applications/external/mine",
            fam("mine", "Mine Sweeper", version='"1.0"', weburl="https://github.com/x/mine"),
        )
        newer = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/zz_mine",
            fam("mine", "Minesweeper Redux", version='"2.0"', weburl="https://github.com/x/mine"),
        )
        other = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/aa_other",
            fam("other_mine", "Minesweeper", version='"9.0"', weburl="https://github.com/y/other"),
        )
        self.assertEqual(A.rank([m, other, newer], set(), {})[0], newer)

    def test_momentum_copy_fbt_cannot_load_loses(self):
        m = cand(self.root / "m", "momentum", "applications/external/cli_bridge", fam(".cli_gui", "CLI-GUI Bridge"))
        r = cand(self.root / "r", "roguemaster", "applications/external/cli_bridge", fam("cli_gui", "CLI-GUI Bridge"))
        self.assertEqual(A.rank([m, r], set(), {})[0], r)

    def test_momentum_debug_app_is_replaceable(self):
        m = cand(
            self.root / "m", "momentum", "applications/debug/ccid_test", fam("ccid_test", "CCID Debug", apptype="DEBUG")
        )
        r = cand(self.root / "r", "roguemaster", "applications/external/ccid", fam("ccid_test", "CCID Emu"))
        self.assertEqual(A.rank([m, r], set(), {})[0], r)

    def test_example_apps_matching_momentums_examples_stay_out(self):
        # Momentum leaves its example apps out of releases; an import of the same example must not ship
        m = cand(self.root / "m", "momentum", "applications/examples/example_adc", fam("example_adc", "Example: ADC"))
        u = cand(self.root / "u", "unleashed", "applications/examples/example_adc", fam("example_adc", "Example: ADC"))
        self.assertEqual(A.rank([m, u], set(), {})[0], m)

    def test_momentum_not_replaceable_when_folder_has_other_apps(self):
        m = cand(
            self.root / "m",
            "momentum",
            "applications/external/app",
            fam("app", "App", version='"1.0"', weburl="https://github.com/x/app"),
            fam("lonely", "Lonely Tool"),
        )
        r = cand(
            self.root / "r",
            "roguemaster",
            "applications/external/app2",
            fam("app_rm", "App", version='"2.0"', weburl="https://github.com/x/app"),
        )
        self.assertEqual(A.rank([m, r], set(), {})[0], m)


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = pathlib.Path(self.tmp.name)
        self.mntm, self.unl, self.rm = t / "work" / "mntm", t / "unl", t / "rm"
        for d in (self.mntm / "applications_user", self.unl / "applications", self.rm / "applications"):
            d.mkdir(parents=True)
        self.state = t / "state.json"
        self.block = t / "blocklist.txt"
        self.over = t / "overrides.txt"
        self.block.write_text("# blocklist\n")
        self.over.write_text("# overrides\n")
        self.build = t / "build"
        (self.build / ".extapps").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return A.main([*args, "--state", str(self.state)])

    def run_import(self):
        return self.run_cli(
            "import",
            "--momentum",
            str(self.mntm),
            "--unleashed",
            str(self.unl),
            "--roguemaster",
            str(self.rm),
            "--blocklist",
            str(self.block),
            "--overrides",
            str(self.over),
        )

    def test_fallback_restores_momentum(self):
        write_app(
            self.mntm,
            "applications/external/four",
            fam("4inrow", "4 In A Row", version='"1.0"', weburl="https://github.com/x/four"),
        )
        write_app(
            self.rm,
            "applications/external/four",
            fam("4_in_a_row", "4 In A Row", version='"2.0"', weburl="https://github.com/x/four"),
        )
        self.assertEqual(self.run_import(), 0)
        self.assertFalse((self.mntm / "applications/external/four").exists())
        self.assertTrue((self.mntm / "applications_user/rm_external_four").exists())

        log = self.build / "faps.log"
        log.write_text("applications_user/rm_external_four/main.c:1: error: boom\n")
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 3)
        self.assertTrue((self.mntm / "applications/external/four/application.fam").exists())
        self.assertFalse((self.mntm / "applications_user/rm_external_four").exists())
        state = json.loads(self.state.read_text())
        failures = [f for g in state["groups"] for f in g["failures"]]
        self.assertEqual(len(failures), 1)
        self.assertIn("boom", failures[0]["error"])

        # Nothing imported is left to fail: a second prune changes nothing
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 0)

    def test_report_lists_decisions_and_gates(self):
        write_app(
            self.mntm,
            "applications/external/four",
            fam("4inrow", "4 In A Row", version='"1.0"', weburl="https://github.com/x/four"),
        )
        write_app(
            self.rm,
            "applications/external/four",
            fam("4_in_a_row", "4 In A Row", version='"2.0"', weburl="https://github.com/x/four"),
        )
        write_app(self.rm, "applications/external/game", fam("game", "Game"))
        write_app(self.rm, "applications/external/jam", fam("nrf_jam", "FZ nRF24 Jammer"))
        self.run_import()
        (self.build / ".extapps" / "game.fap").write_bytes(b"fap")
        log = self.build / "faps.log"
        log.write_text("applications_user/rm_external_four/main.c:1: error: boom\n")
        self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log))
        tgz = self.build / "pkg.tgz"
        tgz.write_bytes(b"x" * 10)
        out = self.build / "report.md"
        # 1 of 2 imports failed: over the 25% limit
        self.assertEqual(self.run_cli("report", "--out", str(out), "--tgz", str(tgz)), 1)
        text = out.read_text()
        self.assertIn("- Imported and shipped: 1", text)
        self.assertIn("- Dropped because they did not build against Momentum: 1", text)
        self.assertIn("roguemaster:game (Game, v?)", text)
        self.assertIn("momentum:4inrow", text)
        self.assertIn("error: boom", text)
        self.assertIn("roguemaster:nrf_jam (FZ nRF24 Jammer): jammer (its name", text)

    def test_prune_after_every_copy_failed(self):
        write_app(self.rm, "applications/external/solo", fam("solo", "Solo"))
        self.run_import()
        log = self.build / "faps.log"
        log.write_text("")
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 3)
        self.assertFalse((self.mntm / "applications_user/rm_external_solo").exists())
        # The next round has nothing left to check in that group
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 0)

    def test_momentum_folder_used_by_other_code_is_kept(self):
        write_app(
            self.mntm,
            "applications/external/ir_remote",
            fam("ir_remote", "IR Remote", version='"1.0"', weburl="https://github.com/x/ir"),
        )
        archive = self.mntm / "applications/main/archive"
        archive.mkdir(parents=True)
        (archive / "archive_files.c").write_text('#include "applications/external/ir_remote/infrared_remote.h"\n')
        write_app(
            self.rm,
            "applications/external/ir_remote",
            fam("ir_remote", "IR Remote", version='"2.0"', weburl="https://github.com/x/ir"),
        )
        self.assertEqual(self.run_import(), 0)
        self.assertTrue((self.mntm / "applications/external/ir_remote/application.fam").exists())
        self.assertFalse((self.mntm / "applications_user/rm_external_ir_remote").exists())

    def test_stale_fap_does_not_count_as_built(self):
        write_app(
            self.mntm,
            "applications/external/barcode",
            fam("barcode_app", "Barcode", version='"1.0"', weburl="https://github.com/x/bc"),
        )
        write_app(
            self.rm,
            "applications/external/barcode",
            fam("barcode_app", "Barcode", version='"2.0"', weburl="https://github.com/x/bc"),
        )
        self.run_import()
        # Left over from building Momentum's copy, which has the same app ID
        stale = self.build / ".extapps" / "barcode_app.fap"
        stale.write_bytes(b"old")
        self.assertEqual(self.run_cli("clean-faps", "--build-dir", str(self.build)), 0)
        self.assertFalse(stale.exists())
        log = self.build / "faps.log"
        log.write_text("")
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 3)
        self.assertTrue((self.mntm / "applications/external/barcode/application.fam").exists())

    def test_failure_records_error_lines_first(self):
        write_app(self.rm, "applications/external/solo", fam("solo", "Solo"))
        self.run_import()
        log = self.build / "faps.log"
        log.write_text(
            "\tCC\tapplications_user/rm_external_solo/a.c\n"
            "applications_user/rm_external_solo/a.c:3:10: fatal error: cfw/cfw.h: No such file\n"
        )
        self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log))
        failure = json.loads(self.state.read_text())["groups"][0]["failures"][0]
        self.assertTrue(failure["error"].startswith("applications_user/rm_external_solo/a.c:3:10: fatal error"))

    def test_drop_ratio_gate(self):
        self.assertTrue(A.drop_ratio_ok(100, 25))
        self.assertFalse(A.drop_ratio_ok(100, 26))

    def test_blocklist_and_jammer_rule(self):
        write_app(self.rm, "applications/external/foo", fam("foo", "Foo"))
        write_app(self.rm, "applications/external/jam", fam("nrf_jam", "FZ nRF24 Jammer"))
        write_app(self.rm, "applications/external/ok", fam("ok", "Fine App"))
        self.block.write_text("*:foo  # crashes on start\n")
        self.assertEqual(self.run_import(), 0)
        user = sorted(p.name for p in (self.mntm / "applications_user").iterdir())
        self.assertEqual(user, ["rm_external_ok"])
        blocked = {b["appid"]: b["reason"] for b in json.loads(self.state.read_text())["blocked"]}
        self.assertEqual(blocked["foo"], "crashes on start")
        self.assertIn("jammer", blocked["nrf_jam"])

    def test_unresolved_firmware_symbols_count_as_failure(self):
        write_app(self.rm, "applications/external/cerb", fam("cerberus", "Cerberus"))
        self.run_import()
        (self.build / ".extapps" / "cerberus.fap").write_bytes(b"fap")
        log = self.build / "faps.log"
        log.write_text(
            "build/f7-firmware-C/.extapps/cerberus.impsyms: build/f7-firmware-C/.extapps/cerberus.fap: "
            "app may not be runnable. Symbols not resolved using firmware's API: {'f'}\n"
        )
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 3)
        failure = json.loads(self.state.read_text())["groups"][0]["failures"][0]
        self.assertIn("may not be runnable", failure["error"])
        self.assertFalse((self.mntm / "applications_user/rm_external_cerb").exists())

    def test_prune_stops_when_fbt_quit_early(self):
        for i in range(25):
            write_app(self.rm, f"applications/external/app{i}", fam(f"app{i}", f"App {i}"))
        self.run_import()
        log = self.build / "faps.log"
        log.write_text("")  # fbt died before building anything
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 2)

    def test_manifest_without_app_type_is_reported(self):
        write_app(self.rm, "applications/external/odd", 'App(\n    appid="odd",\n    name="Odd",\n    **ARGS\n)\n')
        self.run_import()
        tgz = self.build / "pkg.tgz"
        tgz.write_bytes(b"x")
        out = self.build / "report.md"
        self.run_cli("report", "--out", str(out), "--tgz", str(tgz))
        self.assertIn("roguemaster:odd (Odd): manifest not understood", out.read_text())

    def test_import_drops_manifest_keywords_momentum_does_not_know(self):
        folder = write_app(self.unl, "applications/system/ra", fam("remote_analyzer", "Remote Analyzer"))
        manifest = folder / "application.fam"
        manifest.write_text(manifest.read_text().replace(")", '    fap_exclude_libs=["gcc"],\n)'))
        self.run_import()
        imported = (self.mntm / "applications_user/unl_system_ra/application.fam").read_text()
        self.assertNotIn("fap_exclude_libs", imported)
        self.assertIn('appid="remote_analyzer"', imported)
        self.assertIn("fap_exclude_libs", manifest.read_text())  # the source is left alone

    def test_import_copies_dangling_symlinks(self):
        folder = write_app(self.rm, "applications/external/odd", fam("odd", "Odd"))
        (folder / "broken").symlink_to(folder / "missing")
        self.assertEqual(self.run_import(), 0)
        self.assertTrue((self.mntm / "applications_user/rm_external_odd/application.fam").exists())

    def test_every_app_in_an_imported_folder_must_build(self):
        write_app(self.rm, "applications/external/poa", fam("poa", "Prince"), fam("poa_ex", "Prince Experimental"))
        self.run_import()
        (self.build / ".extapps" / "poa.fap").write_bytes(b"fap")
        log = self.build / "faps.log"
        log.write_text("applications_user/rm_external_poa/ex.c:1: error: boom\n")
        self.assertEqual(self.run_cli("prune", "--build-dir", str(self.build), "--log", str(log)), 3)
        failure = json.loads(self.state.read_text())["groups"][0]["failures"][0]
        self.assertIn("boom", failure["error"])

    def test_clean_faps_removes_every_app_of_an_import(self):
        write_app(self.rm, "applications/external/poa", fam("poa", "Prince"), fam("poa_ex", "Prince Experimental"))
        self.run_import()
        for name in ("poa.fap", "poa_ex.fap"):
            (self.build / ".extapps" / name).write_bytes(b"old")
        self.run_cli("clean-faps", "--build-dir", str(self.build))
        self.assertEqual(list((self.build / ".extapps").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
