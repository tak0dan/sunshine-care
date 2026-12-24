import io, json, unittest, os, sys
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from sunshine_care import registry, events, ladder, cli
FIXD = os.path.join(HERE, "..", "fixes.d")

def fx(**kw):
    d = {"id": "f", "fixes": ["c"], "risk": "low", "strategy": [
        {"id": "a", "kind": "strategy", "run": "p.a"}, {"id": "b", "kind": "alt-source", "run": "p.b"},
        {"id": "m", "kind": "manual", "steps": ["k"]}]}
    d.update(kw); return d

class Lint(unittest.TestCase):
    def test_clean(self): self.assertEqual(registry.lint({"f": fx()}), [])
    def test_last_must_be_manual(self):
        f = fx(); f["strategy"].pop(); self.assertTrue(any("last strategy" in e for e in registry.lint({"f": f})))
    def test_medium_needs_undo(self): self.assertTrue(any("undo" in e for e in registry.lint({"f": fx(risk="medium")})))
    def test_cycle_and_unknown_dep(self):
        e = registry.lint({"f": fx(depends_on=["g"]), "g": fx(id="g", depends_on=["f"])})
        self.assertTrue(any("cycle" in x for x in e))
        self.assertTrue(any("unknown" in x for x in registry.lint({"f": fx(depends_on=["zz"])})))
    def test_shipped_template_is_clean(self):
        fixes, errs = registry.load([FIXD]); self.assertEqual(errs + registry.lint(fixes), [])
    def test_plan_order(self): self.assertEqual(registry.plan_order({"f": fx(depends_on=["g"]), "g": fx(id="g")}, ["f"]), ["g", "f"])

class Ladder(unittest.TestCase):
    def go(self, prims, verify, **ctx):
        em = events.Emitter(); c = {"net": True, "root": True, **ctx}
        return ladder.run_fix(fx(), c, em, prims, verify), em
    def test_second_rung_verifies_manual_skipped(self):
        r, em = self.go({"p.a": lambda a, c: (False, {"error": "boom"}), "p.b": lambda a, c: (True, {})}, lambda f, c: True)
        self.assertEqual([x["state"] for x in r["ladder"]], ["failed", "verified", "skipped"]); self.assertEqual(r["state"], "verified")
        self.assertEqual(em.events[-1]["type"], "ladder")
    def test_unverified_continues_then_manual(self):
        r, _ = self.go({"p.a": lambda a, c: (True, {}), "p.b": lambda a, c: (True, {})}, lambda f, c: False)
        self.assertEqual([x["state"] for x in r["ladder"]], ["unverified", "unverified", "manual"]); self.assertEqual(r["state"], "manual")
    def test_exception_and_missing_primitive_do_not_crash(self):
        def bad(a, c): raise RuntimeError("x")
        r, _ = self.go({"p.a": bad}, lambda f, c: True)
        self.assertEqual([x["state"] for x in r["ladder"]], ["failed", "failed", "manual"])
    def test_dry_run_runs_nothing(self):
        called = []
        r, _ = self.go({"p.a": lambda a, c: called.append(1) or (True, {})}, lambda f, c: True, dry_run=True)
        self.assertEqual(called, []); self.assertEqual(r["ladder"][0]["state"], "skipped")
    def test_no_network_skips_net_rung(self):
        f = fx(); f["strategy"][1]["when"] = "net"
        r = ladder.run_fix(f, {"net": False}, events.Emitter(), {"p.a": lambda a, c: (False, {})}, lambda *_: True)
        self.assertEqual(r["ladder"][1]["state"], "skipped")
    def test_high_risk_needs_yes(self):
        r = ladder.run_fix(fx(risk="high"), {}, events.Emitter(), {"p.a": lambda a, c: (True, {})}, lambda *_: True)
        self.assertEqual(r["ladder"][0]["state"], "skipped")

class Clock(unittest.TestCase):
    def test_absurd_duration_is_null(self):
        c = events.Clock(); c._t0 -= 90000; self.assertIsNone(c.elapsed())
    def test_pause_not_counted(self):
        c = events.Clock(); c._t0 -= 100; c.pause(); c._paused -= 100; c.resume(); self.assertLess(c.elapsed(), 1)

class Emit(unittest.TestCase):
    def test_ndjson_shape_and_closed_pipe(self):
        s = io.StringIO(); events.Emitter(s).emit("notice", level="info")
        d = json.loads(s.getvalue()); self.assertEqual((d["schema"], d["seq"], d["type"]), (1, 1, "notice"))
        class Dead:
            def write(self, _): raise BrokenPipeError
            def flush(self): pass
        events.Emitter(Dead()).emit("notice")

class Cli(unittest.TestCase):
    def test_lint_and_fix_demo(self):
        self.assertEqual(cli.main(["lint", "--dir", FIXD], io.StringIO()), 0)
        o = io.StringIO(); rc = cli.main(["fix", "--id", "example-demo", "--dir", FIXD, "--events", "--json"], o)
        self.assertEqual(rc, 5)  # no primitives registered: every rung fails, the manual step is shown
        types = [json.loads(l).get("type") for l in o.getvalue().splitlines()]
        self.assertIn("manual", types); self.assertIn("ladder", types)
    def test_unknown_id_is_usage_error(self): self.assertEqual(cli.main(["fix", "--id", "nope", "--dir", FIXD], io.StringIO()), 2)

if __name__ == "__main__": unittest.main()

class Present(unittest.TestCase):
    def test_human_output_without_ux_lib_is_plain_and_complete(self):
        os.environ["SUNSHINE_LIB"] = "/nonexistent"
        from sunshine_care import present
        present.LIB_DIRS = ("SUNSHINE_LIB",)
        o = io.StringIO(); rc = cli.main(["fix", "--id", "example-demo", "--dir", FIXD], o)
        self.assertEqual(rc, 5); self.assertIn("Repairing: example-demo", o.getvalue()); self.assertIn("by hand", o.getvalue())
    def test_final_doc_has_status_and_exit(self):
        o = io.StringIO(); cli.main(["fix", "--id", "example-demo", "--dir", FIXD, "--json"], o)
        d = json.loads(o.getvalue()); self.assertEqual((d["status"], d["exit"]), ("needs-attention", 5))
    def test_presenter_bug_does_not_stop_fix(self):
        em = events.Emitter(on_event=lambda e: 1 / 0); em.emit("notice")

class Resolve(unittest.TestCase):
    def test_module_rung_and_check_runner(self):
        import types
        m = types.ModuleType("fakefix")
        st = {"fixed": False}
        def rung(name, args, ctx): st["fixed"] = name == "c/r"; return st["fixed"], {}
        m.care_rung = rung
        m.care_check_runner = lambda ctx=None: (lambda c: c == "c" and st["fixed"])
        sys.modules["fakefix"] = m
        from sunshine_care import primitives
        f = {"id": "f", "fixes": ["c"], "risk": "low", "strategy": [{"id": "a", "kind": "strategy", "run": "fakefix:c/r"}, {"id": "m", "kind": "manual", "steps": ["k"]}]}
        ctx = {}; ctx["check_runner"] = primitives.check_runner([f], ctx)
        r = ladder.run_fix(f, ctx, events.Emitter(), primitives.Resolver({}), primitives.verify)
        self.assertEqual(r["state"], "verified")
    def test_missing_module_is_unavailable_not_crash(self):
        from sunshine_care import primitives
        self.assertIsNone(primitives.Resolver({}).get("no_such_mod_xyz:a/b"))

class NoIssue(unittest.TestCase):
    def test_healthy_check_is_not_a_fix(self):
        called = []
        r = ladder.run_fix(fx(), {"check_runner": lambda c: True}, events.Emitter(), {"p.a": lambda a, c: called.append(1) or (True, {})}, lambda *_: True)
        self.assertEqual((r["state"], r["why"], called), ("skipped", "no-issue", []))
    def test_dry_run_shows_plan_of_module_rungs(self):
        import types
        m = types.ModuleType("fakeplan"); m.care_rung = lambda n, a, c: (True, {"plan": [["pacman", "-S", "x"]]})
        sys.modules["fakeplan"] = m
        from sunshine_care import primitives
        f = fx(); f["strategy"][0]["run"] = "fakeplan:c/r"
        em = events.Emitter(); ladder.run_fix(f, {"dry_run": True}, em, primitives.Resolver({}), lambda *_: True)
        self.assertTrue(any(e["type"] == "plan.rung" and e["plan"] == [["pacman", "-S", "x"]] for e in em.events))

class ChecksAfter(unittest.TestCase):
    def test_rows_normalised_and_errors_ignored(self):
        import types
        from sunshine_care import primitives
        m = types.ModuleType("fakechk"); m.care_checks = lambda ids, ctx=None: [{"id": i, "status": "ok"} for i in ids]
        sys.modules["fakechk"] = m
        f = {"id": "f", "fixes": ["c"], "strategy": [{"id": "a", "kind": "strategy", "run": "fakechk:c/r"}]}
        self.assertEqual(primitives.checks_after([f], {}), [{"id": "c", "status": "ok", "result": "ok"}])
        g = {"id": "g", "fixes": ["c"], "strategy": [{"id": "a", "kind": "strategy", "run": "nomod_zz:c/r"}]}
        self.assertEqual(primitives.checks_after([g], {}), [])

class FrontDoor(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.d = tempfile.mkdtemp(); self.old = os.environ.get("PATH")
    def tearDown(self):
        os.environ["PATH"] = self.old; import shutil; shutil.rmtree(self.d)
    def tool(self, name, body):
        p = os.path.join(self.d, name); open(p, "w").write("#!/bin/sh\n" + body + "\n"); os.chmod(p, 0o755)
    def test_route_passes_flags_and_exit_code(self):
        self.tool("sunshine-update", "exit 3"); os.environ["PATH"] = self.d + ":/usr/bin:/bin"
        from sunshine_care import router
        got = []; rc = router.route("update", ["--check", "--json"], run=lambda argv: got.append(argv) or 3)
        self.assertEqual((rc, got[0][1:]), (3, ["--check", "--json"]))
    def test_missing_tool_is_guided_exit_4(self):
        os.environ["PATH"] = self.d
        from sunshine_care import router
        e = io.StringIO(); rc = router.guided("update", "sunshine-update", "sunshine-update", e)
        self.assertEqual(rc, 4); self.assertIn("pacman -S --needed sunshine-update", e.getvalue())
        self.assertEqual(cli.main(["update"], io.StringIO()), 4)
    def test_status_reads_cache_and_defaults_to_idle(self):
        from sunshine_care import router
        router.STATE = self.d; o = io.StringIO()
        self.assertEqual(router.status(["--json"], o), 0); self.assertEqual(json.loads(o.getvalue())["status"], "idle")
        open(os.path.join(self.d, "last.json"), "w").write('{"schema":1,"status":"needs-reboot","exit":5}')
        o = io.StringIO(); self.assertEqual(router.status(["--json"], o), 5); self.assertEqual(json.loads(o.getvalue())["status"], "needs-reboot")
    def test_self_test_reports_missing(self):
        os.environ["PATH"] = self.d; o = io.StringIO(); from sunshine_care import router
        self.assertEqual(router.self_test(o), 4); self.assertIn("missing", o.getvalue())
    def test_report_runs_health_json(self):
        self.tool("sunshine-health", "echo '{\"summary\":\"ok\"}'"); os.environ["PATH"] = self.d + ":/usr/bin:/bin"
        from sunshine_care import router, present
        present.LIB_DIRS = ("SUNSHINE_LIB",); os.environ["SUNSHINE_LIB"] = "/nonexistent"
        o = io.StringIO(); self.assertEqual(router.report([], out=o), 0); self.assertIn("minimal", o.getvalue())
