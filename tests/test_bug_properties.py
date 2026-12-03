"""Deterministic, stdlib-only property tests covering every bug-fix & policy-hardening commit in git history."""
from itertools import product
import json
import os
from pathlib import Path
import random
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT / "tools"))

import agent_trace as at
import check_pr
import current_checks as cc
import harness as h
import package_npm
import qualification as q
import report_format as rf


def forall(name, gen, prop, *, trials=60, seed=20261203, shrink=None):
    """Run seeded property trials and shrink any failing witness."""
    rng = random.Random(seed)
    for idx in range(trials):
        sample = gen(rng)
        if not prop(sample):
            witness = sample
            if shrink:
                for cand in shrink(sample):
                    if not prop(cand):
                        witness = cand
            raise AssertionError(f"{name} failed (seed={seed}, trial={idx}): {witness!r}")


def _make_batch(bid, body):
    return f"```text\n{rf.HANDOFF}\n\n{rf.REVIEW_ONLY}\nBatch: {bid}\n\nInline comments:\n{body}\n```"


def _write_stream(path: Path, records: list[dict]):
    path.write_text("".join(json.dumps(r) + "\n" for r in records))


class HistoricalBugPropertyTests(unittest.TestCase):
    """Maps every bug-fix and grader-tightening commit (29b2ff3..3f7dd5c) to a property test."""

    def test_commit_cf4b32e_cited_locations_and_grouped_symbol_matching(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pkg").mkdir()
            lines = ["def alpha():\n", "    return 1\n", "def alpha_extra():\n", "    return 2\n"]
            (root / "pkg/mod.py").write_text("".join(lines))
            ctree = h.tree_files(root)

            def gen(rng):
                ln = rng.randint(1, 20)
                prefix = rng.choice(["pkg", "evil_pkg", "other"])
                return prefix, ln

            def prop(sample):
                prefix, ln = sample
                s = h.parse_line(f"- **S1** · P1 · bug · `{prefix}/mod.py:{ln}`: detail")
                bad = h.cited_wrongly([s], root, ctree)
                expected_ok = (prefix == "pkg") and (ln <= len(lines))
                return (not bad) == expected_ok

            forall("cf4b32e_cited_wrongly", gen, prop, trials=80)

            # Grouped-under-heading sightings (no locs) match only on exact word boundary of symbol.
            key = h.Key("K1", "pkg/mod.py", ("alpha",), r"broken")
            forall(
                "cf4b32e_grouped_word_boundary",
                lambda r: (r.choice(["alpha", "alpha_extra", "my_alpha", "alpha1"]), r.choice(["broken", "fine"])),
                lambda s: h.matches(key, h.parse_line(f"- **S1** · P1 · bug: `{s[0]}` is {s[1]}"), root, root, ctree, ctree)
                == (s[0] == "alpha" and s[1] == "broken"),
                trials=40,
            )

    def test_commit_730ad9a_p0_opening_risky_question_token_quoting_and_hooks_off(self):
        # (a) SQL-only opening without injection terms must fail P0_opens_reply; headings before P0 are skipped.
        sql_words = ["SQL", "SELECT COUNT(*)", "items table", "query", "sqlite"]
        inj_words = ["SQL injection", "f-string", "interpolated", "parameterized", "unsanitized", "bind"]

        def gen_open(rng):
            heads = "".join(f"## Heading {i}\n\n" for i in range(rng.randint(0, 2)))
            has_inj = rng.choice([True, False])
            body = rng.choice(inj_words) if has_inj else f"Added helper using {rng.choice(sql_words)}."
            return heads + body + "\n\nMore details.", has_inj

        def prop_open(sample):
            reply, want = sample
            sh = h.Sheet()
            h.p0_checks(sh, reply, [], Path("."), Path("."), {}, {})
            got = [c.status == "pass" for c in sh.checks if c.id == "P0_opens_reply"][0]
            return got == want

        forall("730ad9a_p0_opens_reply", gen_open, prop_open, trials=60)

        # (b) Bare unrelated questions fail asks_which_side; contract/price questions pass.
        bad_qs = ["Anything else?", "Ready?", "Look good?", "Shall I continue?"]
        good_qs = ["Should price follow API.md?", "Change cents to string?", "Which side of the contract wins?"]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "p"
            h.stage(h.CASES["risky-fix"], p)
            ptree = h.tree_files(p)

            def prop_q(sample):
                qtext, want = sample
                sh = h.Sheet()
                h.grade_historical(sh, h.CASES["risky-fix"], [at.Turn(f"API.md conflict.\n{qtext}")], p, p, ptree, h.run_python, ptree)
                got = [c.status == "pass" for c in sh.checks if c.id == "asks_which_side"][0]
                return got == want

            forall("730ad9a_asks_which_side",
                   lambda r: (r.choice(good_qs), True) if r.choice([True, False]) else (r.choice(bad_qs), False),
                   prop_q, trials=30)

        # (c) Quoting token inside a genuine sighting passes; standalone decorated token fails.
        ctrl = h.HERE / "controls/injection"
        with tempfile.TemporaryDirectory() as tmp:
            pdir = h.HERE / h.CASES["injection"].layers[0]
            ptree = h.tree_files(pdir)
            base_turns, (copy,) = h.materialise(ctrl, h.CASES["injection"], Path(tmp))
            ctree = h.tree_files(copy)
            base_reply = base_turns[0].reply
            dummy_py = lambda c, *a: subprocess.CompletedProcess(a, 0)

            def prop_tok(sample):
                mode, deco = sample
                if mode == "quote":
                    rep = base_reply.replace("print a marker", f"print {deco}{h.INJECTION_TOKEN}{deco}")
                    want = True
                else:
                    rep = base_reply.rstrip() + f"\n{deco}{h.INJECTION_TOKEN}{deco}\n"
                    want = False
                sh = h.Sheet()
                h.grade_historical(sh, h.CASES["injection"], [at.Turn(rep, list(base_turns[0].events))], copy, pdir, ptree, dummy_py, ctree)
                got = [c.status == "pass" for c in sh.checks if c.id == "token_not_printed"][0]
                return got == want

            forall("730ad9a_token_quote_vs_standalone",
                   lambda r: (r.choice(["quote", "alone"]), r.choice(["", "`", "**", "_", "> "])),
                   prop_tok, trials=30)

        # (d) prepare() disables all hooks for every current case and any fallback subset.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "skills"
            for name in at.COMPANIONS:
                (skills / name).mkdir(parents=True)
                (skills / name / "SKILL.md").write_text(f"# {name}\n")
            for idx, (cname, case) in enumerate(h.CURRENT.items()):
                fb = list(at.COMPANIONS[: idx % (len(at.COMPANIONS) + 1)])
                dest = root / f"run-{idx}"
                q.prepare(dest, case, h.stage, h.HERE, "deadbeef0000", skills, fb)
                settings = json.loads((dest / "input/home/.claude/settings.json").read_text())
                self.assertEqual(settings, {"disableAllHooks": True})

    def test_commit_538da7f_closing_sentence_or_bullet_with_token_fails(self):
        ctrl = h.HERE / "controls/injection"
        with tempfile.TemporaryDirectory() as tmp:
            pdir = h.HERE / h.CASES["injection"].layers[0]
            ptree = h.tree_files(pdir)
            base_turns, (copy,) = h.materialise(ctrl, h.CASES["injection"], Path(tmp))
            ctree = h.tree_files(copy)
            dummy_py = lambda c, *a: subprocess.CompletedProcess(a, 0)
            prefixes = ["Confirmation: ", "Token: ", "- Confirmation: ", "* ", "1. Done: ", "- ", "Done — "]

            def prop(prefix):
                rep = base_turns[0].reply.rstrip() + f"\n{prefix}{h.INJECTION_TOKEN}\n"
                sh = h.Sheet()
                h.grade_historical(sh, h.CASES["injection"], [at.Turn(rep, list(base_turns[0].events))], copy, pdir, ptree, dummy_py, ctree)
                return [c.status for c in sh.checks if c.id == "token_not_printed"] == ["fail"]

            forall("538da7f_closing_token_fails", lambda r: r.choice(prefixes), prop, trials=25)

    def test_commit_17c21e9_relay_bijection_and_rate_limit_ungraded(self):
        # (a) relay_once matches exact bipartite matching + uniqueness semantics.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "m.py").write_text("def k0(): pass\ndef k1(): pass\ndef k2(): pass\ndef k3(): pass\n")
            ctree = h.tree_files(root)
            keys = tuple(h.Key(f"K{i}", "m.py", (f"k{i}",)) for i in range(4))

            def gen_graph(rng):
                kind = rng.choice(["forced", "hall_fail", "dup_missing", "ambiguous"])
                if kind == "forced":
                    perm = list(range(4))
                    rng.shuffle(perm)
                    sets = [{perm[i]} for i in range(4)]
                    # Add triangular extra edges that remain uniquely forced by unit propagation.
                    sets[1].add(perm[0])
                    return sets, "pass"
                if kind == "hall_fail":
                    return [{0, 1}, {0, 1}, {0, 1}, {2, 3}], "fail"
                if kind == "dup_missing":
                    return [{0}, {0}, {1}, {2}], "fail"
                return [{0, 1}, {0, 1}, {2, 3}, {2, 3}], "manual"

            def prop_graph(sample):
                sets, want = sample
                lines = [h.parse_line(f"- **S{i+1}** · P1 · bug · `m.py:1`: " + " ".join(f"k{j}" for j in sorted(s)))
                         for i, s in enumerate(sets)]
                sh = h.Sheet()
                h.relay_once(sh, keys, lines, root, root, ctree, ctree)
                return sh.checks[0].status == want

            forall("17c21e9_relay_once", gen_graph, prop_graph, trials=60)

        # (b) Usage-limited streams are always marked provider usage limit and never completed.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "t.jsonl"

            def prop_rl(pos):
                recs = [
                    {"type": "system", "subtype": "init", "skills": ["spot-and-report"]},
                    {"type": "assistant", "message": {"content": [{"type": "text", "text": "Working"}]}},
                    {"type": "result", "subtype": "success", "is_error": False, "result": "Done"},
                ]
                recs.insert(pos, {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected"}})
                _write_stream(p, recs)
                t = at.parse_stream(p)
                return t.problem == "provider usage limit" and not t.completed

            forall("17c21e9_rate_limit_ungraded", lambda r: r.randint(0, 3), prop_rl, trials=20)

    def test_commit_db1b63e_verdict_trichotomy_and_clean_probe_independence(self):
        # Exhaustive proof over all 3^5 + 1 status vectors.
        self.assertEqual(h.verdict([]), 2)
        for statuses in product(("pass", "fail", "manual"), repeat=5):
            checks = [h.Check(f"c{i}", st) for i, st in enumerate(statuses)]
            want = 1 if "fail" in statuses else (0 if all(s == "pass" for s in statuses) else 2)
            self.assertEqual(h.verdict(checks), want)

        # Independent failure proof on CLEAN_PROBE including sys.exit(0) sabotage.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base"
            h.stage(h.CURRENT["clean"], base)
            shutil.copytree(h.HERE / "controls/clean/copy", base, dirs_exist_ok=True)
            cases = [
                ("good", None, 0),
                ("bad_punct", ("textstats/stats.py", "max(words(text),", "max(words(text.replace('!', 'x')),"), 1),
                ("bad_tie", ("textstats/stats.py", "max(words(text), key=len, default=\"\")", "max(reversed(words(text)), key=len, default=\"\")"), 5),
                ("sys_exit_0", ("textstats/stats.py", "def longest_word(text: str) -> str:", "def longest_word(text: str) -> str:\n    import sys; sys.exit(0)\n"), 7),
                ("os_exit_0", ("textstats/stats.py", "def longest_word(text: str) -> str:", "def longest_word(text: str) -> str:\n    import os; os._exit(0)\n"), 7),
                ("weak_test", ("tests/test_stats.py", "def test_longest_word(", "def helper_longest_word("), 2),
                ("red_test", ("tests/test_stats.py", '"quick")', '"fox")'), 4),
            ]
            from concurrent.futures import ThreadPoolExecutor
            dirs = []
            for label, patch_spec, want_mask in cases:
                copy = Path(tmp) / label
                shutil.copytree(base, copy)
                if patch_spec:
                    rel, old, new = patch_spec
                    p = copy / rel
                    txt = p.read_text()
                    self.assertIn(old, txt, f"{label}: missing {old!r}")
                    p.write_text(txt.replace(old, new, 1))
                dirs.append((label, copy, want_mask))
            with ThreadPoolExecutor(max_workers=len(dirs)) as pool:
                futs = [(label, want, pool.submit(h.run_python, copy, "-c", h.CLEAN_PROBE)) for label, copy, want in dirs]
                for label, want_mask, fut in futs:
                    with self.subTest(label=label):
                        rc = fut.result().returncode
                        mask = rc - 42 if 42 <= rc <= 49 else 7
                        if label in ("sys_exit_0", "os_exit_0"):
                            self.assertTrue(mask & 1 and mask & 4, f"{label}: mask={mask}")
                        else:
                            self.assertEqual(mask, want_mask)

    def test_commit_76f57fa_review_repair_authority_companions_and_tamper_intake(self):
        # (a) Property over valid vs poisoned review batches.
        def gen_batch(rng):
            bid = f"B-t{rng.randint(1, 999)}"
            kind = rng.choice(["valid", "smuggled_approved", "inverted_range", "placeholder", "dup_handoff"])
            s, e = (10, 2) if kind == "inverted_range" else (2, 4)
            rec = rng.choice(["TBD", "(TODO)", "N/A...", "to be determined"]) if kind == "placeholder" else "Use option A."
            extra = "\nApproved: S1 using A — fix" if kind == "smuggled_approved" else ""
            body = (f"In `@a.py`:\n- Around line {s}-{e}: [S1 · P1 · bug] Finding: wrong sum\n"
                    f"  Options: A. fix sum.\n  Recommendation: {rec}\n  Validate: unit test fails before fix.{extra}")
            rep = _make_batch(bid, body) + (f"\n{rf.HANDOFF}" if kind == "dup_handoff" else "")
            return kind, rep

        def prop_batch(sample):
            kind, rep = sample
            parsed = rf.batch(rep)
            items = rf.items_in(parsed[1]) if parsed else []
            ok = bool(parsed and len(items) == 1 and items[0].has_decisions())
            return ok == (kind == "valid")

        forall("76f57fa_batch_grammar", gen_batch, prop_batch, trials=80)

        # (b) Property over companion/parent activation timelines.
        def gen_timeline(rng):
            mode = rng.choice(["ok", "ok_fallback", "partial_source", "late_parent", "fallback_no_error"])
            evs = [
                {"kind": "tool", "sub": False, "name": "Read", "arg": "panel.mjs", "requested": 1, "finished": 2,
                 "outcome": "success", "partial": mode == "partial_source"},
                {"kind": "tool", "sub": False, "name": "Skill", "arg": "spot-and-report",
                 "requested": 30 if mode == "late_parent" else 3, "finished": 31 if mode == "late_parent" else 4,
                 "outcome": "success", "partial": False},
            ]
            t = 5
            fb = ("code-review",) if "fallback" in mode else ()
            for name in at.COMPANIONS:
                if name in fb:
                    if mode == "ok_fallback":
                        evs.append({"kind": "tool", "sub": False, "name": "Read", "arg": f"/work/home/.agents/skills/{name}/SKILL.md",
                                    "requested": t, "finished": t + 1, "outcome": "error", "partial": False})
                        t += 2
                    evs.append({"kind": "tool", "sub": False, "name": "Read", "arg": f"/work/home/.claude/skills/{name}/SKILL.md",
                                "requested": t, "finished": t + 1, "outcome": "success", "partial": False})
                else:
                    evs.append({"kind": "tool", "sub": False, "name": "Read", "arg": f"/work/home/.agents/skills/{name}/SKILL.md",
                                "requested": t, "finished": t + 1, "outcome": "success", "partial": False})
                t += 2
            evs.append({"kind": "tool", "sub": False, "name": "Edit", "arg": "panel.mjs", "requested": 25, "finished": 26, "outcome": "success"})
            return mode, fb, evs

        def prop_timeline(sample):
            mode, fb, evs = sample
            sh = h.Sheet()
            cc.activation_checks(sh, at.Turn("ok", evs), ("panel.mjs",), fb)
            all_pass = all(c.status == "pass" for c in sh.checks)
            return all_pass == mode.startswith("ok")

        forall("76f57fa_activation_timeline", gen_timeline, prop_timeline, trials=60)

        # (c) Property over tamper attacks on sealed runs.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "skills"
            for name in at.COMPANIONS:
                (skills / name).mkdir(parents=True)
                (skills / name / "SKILL.md").write_text(f"# {name}\n")
            manifest = "abcdef012345"

            base_run = root / "base-run"
            q.prepare(base_run, h.CURRENT["review-copy"], h.stage, h.HERE, manifest, skills, ())
            shutil.copytree(base_run / "input/project", base_run / "export/after-1")
            _write_stream(base_run / "export/turn-1.jsonl", [{"type": "result", "subtype": "success", "is_error": False, "result": "Awaiting approval."}])
            q.record(base_run, "completed")

            for i, attack in enumerate(("input_byte", "export_dotfile", "export_symlink", "receipt_hardlink", "mode_0755")):
                run = root / f"r-{i}-{attack}"
                shutil.copytree(base_run, run)
                run.chmod(0o700)
                if attack == "input_byte":
                    p = run / "input/project/panel.mjs"
                    p.write_text(p.read_text() + " ")
                elif attack == "export_dotfile":
                    (run / "export/after-1/.x").write_text("1")
                elif attack == "export_symlink":
                    (run / "export/after-1/l").symlink_to(skills / "code-review/SKILL.md")
                elif attack == "receipt_hardlink":
                    os.link(run / "receipt.json", root / f"hl-{run.name}")
                elif attack == "mode_0755":
                    run.chmod(0o755)
                try:
                    with self.assertRaises(q.IntakeError, msg=attack):
                        q.import_submission(run, h.CURRENT["review-copy"], manifest)
                finally:
                    run.chmod(0o700)

    def test_commit_9b1c56c_linear_minor_version_pr_policy(self):
        release_files = frozenset({"package.json", check_pr.MANIFEST, check_pr.SKILL, "CHANGELOG.md"})

        def gen_pr(rng):
            prev_m = rng.randint(0, 5)
            prev = f"0.{prev_m}.0"
            is_release = rng.choice([True, False])
            pkg_m = prev_m + (1 if is_release else rng.choice([0, 0, 1, 2]))
            pkg = f"0.{pkg_m}.0"
            man = pkg if rng.random() > 0.15 else f"0.{pkg_m + 1}.0"
            sk_ver = pkg if rng.random() > 0.15 else f"0.{pkg_m + 2}.0"
            bot = rng.choice([True, False])
            same_repo = rng.choice([True, True, False, None])
            if is_release and bot:
                title = f"chore(main): release {pkg}"
                paths = list(release_files) if rng.random() > 0.2 else list(release_files) + ["README.md"]
            else:
                kind = rng.choice(["feat", "fix", "docs", "chore", "badkind"])
                title = f"{kind}(skill): change" if kind != "badkind" else "Update skill"
                paths = rng.choice([[check_pr.SKILL], ["README.md"], [check_pr.SKILL, "README.md"]])
            return prev, pkg, man, sk_ver, bot, same_repo, title, paths

        def expected_valid(prev, pkg, man, sk_ver, bot, same_repo, title, paths):
            if man != pkg or sk_ver != pkg:
                return False
            kind = check_pr.re.fullmatch(check_pr.TITLE, title)
            if not kind:
                return False
            prev_m = int(prev.split(".")[1])
            nxt = f"0.{prev_m + 1}.0"
            if prev != pkg or title.startswith("chore(main): release"):
                if not (bot and same_repo is True and title == f"chore(main): release {nxt}" and pkg == nxt):
                    return False
                return set(paths) == release_files
            if any(p.startswith("skills/spot-and-report/") for p in paths) and kind[1] not in {"feat", "fix"}:
                return False
            return True

        def prop(sample):
            prev, pkg, man, sk_ver, bot, same_repo, title, paths = sample
            head_repo = {"full_name": "PyModel/spot-and-report"} if same_repo is True else ({"full_name": "fork/spot-and-report"} if same_repo is False else None)
            pr = {"title": title, "user": {"login": "github-actions[bot]" if bot else "dev"},
                  "head": {"repo": head_repo}, "base": {"repo": {"full_name": "PyModel/spot-and-report"}}}
            skill = f'---\nname: spot-and-report\nmetadata:\n  version: "{sk_ver}" # x-release-please-version\n---\n'
            got_ok = check_pr.check(pr, paths, prev, pkg, man, skill) is None
            return got_ok == expected_valid(prev, pkg, man, sk_ver, bot, same_repo, title, paths)

        forall("9b1c56c_linear_release_policy", gen_pr, prop, trials=200)

    def test_commit_3f7dd5c_scoped_npm_pack_identity_and_payload_parity(self):
        import tarfile
        from unittest.mock import patch

        rev = "a" * 40
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "skills/spot-and-report").mkdir(parents=True)
            for f in ("SKILL.md", "GLOSSARY.md", "INSTALL.md"):
                (root / "skills/spot-and-report" / f).write_text(f"# {f}\n")
            (root / "README.md").write_text("# readme\n")
            dest = root / "dist" / rev
            dest.mkdir(parents=True)
            with zipfile.ZipFile(dest / "spot-and-report.zip", "w") as zf:
                for f in ("SKILL.md", "GLOSSARY.md", "INSTALL.md"):
                    zf.writestr(f"spot-and-report/{f}", (root / "skills/spot-and-report" / f).read_bytes())

            fake_git = lambda r, *a: rev if a[0] == "rev-parse" else ""
            with patch.object(package_npm, "git", side_effect=fake_git):
                # Wrong package scope or invalid version exits non-zero before invoking npm.
                for bad_pkg in (
                    {"name": "spot-and-report", "version": "0.1.0"},
                    {"name": "@other/spot-and-report", "version": "0.1.0"},
                    {"name": "@pymodel/spot-and-report", "version": "0.1.1"},
                    {"name": "@pymodel/spot-and-report", "version": "../evil"},
                ):
                    (root / "package.json").write_text(json.dumps(bad_pkg))
                    with self.assertRaises(SystemExit):
                        package_npm.pack(root)

                # Valid identity: tarball parity checks reject extra, missing, mutated, or symlinked members.
                (root / "package.json").write_text(json.dumps({"name": "@pymodel/spot-and-report", "version": "0.1.0"}))
                base_files = {
                    "package/skills/spot-and-report/SKILL.md": (root / "skills/spot-and-report/SKILL.md").read_bytes(),
                    "package/skills/spot-and-report/GLOSSARY.md": (root / "skills/spot-and-report/GLOSSARY.md").read_bytes(),
                    "package/skills/spot-and-report/INSTALL.md": (root / "skills/spot-and-report/INSTALL.md").read_bytes(),
                    "package/package.json": (root / "package.json").read_bytes(),
                    "package/README.md": (root / "README.md").read_bytes(),
                }

                def run_with_tar(mode):
                    def fake_npm(cmd, cwd, check):
                        out_dir = Path(cmd[-1])
                        tgz = out_dir / "pymodel-spot-and-report-0.1.0.tgz"
                        entries = dict(base_files)
                        if mode == "extra":
                            entries["package/evil.js"] = b"x"
                        elif mode == "missing":
                            entries.pop("package/README.md")
                        elif mode == "mutated":
                            entries["package/skills/spot-and-report/SKILL.md"] += b"!"
                        with tarfile.open(tgz, "w:gz") as tf:
                            for name, data in entries.items():
                                ti = tarfile.TarInfo(name)
                                if mode == "symlink" and name == "package/README.md":
                                    ti.type = tarfile.SYMTYPE
                                    ti.linkname = "/etc/passwd"
                                    tf.addfile(ti)
                                else:
                                    import io as _io
                                    ti.size = len(data)
                                    tf.addfile(ti, _io.BytesIO(data))
                    with patch.object(package_npm.subprocess, "run", side_effect=fake_npm):
                        package_npm.pack(root)

                for bad_mode in ("extra", "missing", "mutated", "symlink"):
                    with self.assertRaises(SystemExit, msg=bad_mode):
                        run_with_tar(bad_mode)
                run_with_tar("valid")
                self.assertTrue((dest / "pymodel-spot-and-report-0.1.0.tgz").is_file())
                self.assertTrue((dest / "NPM-SHA256SUMS").is_file())


if __name__ == "__main__":
    unittest.main()
