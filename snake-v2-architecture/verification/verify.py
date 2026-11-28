#!/usr/bin/env python3
"""Evidence runner, not a replacement for Mix, Weld or an OS conformance lab.

Use extracted sibling source repositories. Output records each gate independently;
blocked/unrequested is never pass. --weld runs actual installed Weld commands.
--pit-artifact and --bridge-artifact must be real detached full Weld outputs.
The path consumer is explicitly different from exact signed-registry Hex proof.
"""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time


def boundaries(pit, bridge):
    errors = []
    modules = {}
    for product in [pit, bridge]:
        app = product.name
        source = product / "apps" / app
        mixes = sorted(str(p.relative_to(product)) for p in product.rglob("mix.exs")
                       if not any(x in p.parts for x in ["deps", "_build", ".weld", "verification-runs"]))
        if mixes != [f"apps/{app}/mix.exs", "mix.exs"]:
            errors.append(f"{app}: expected exactly root+product Mix projects, got {mixes}")
        for p in source.rglob("*.ex"):
            s = p.read_text()
            for name in re.findall(r"^defmodule\s+([\w.]+)\s+do", s, re.M):
                if name in modules:
                    errors.append(f"duplicate declared module {name}: {p} / {modules[name]}")
                modules[name] = str(p)
            if app == "snakepit" and re.search(r"\bSnakeBridge\b", s):
                errors.append(f"upward product import/reference: {p}")
            if app == "snakebridge" and "/compiler" not in str(p) and "/mix/" not in str(p):
                if re.search(r"\bSnakeBridge\.Compiler[\s.(]", s):
                    errors.append(f"runtime depends on compiler: {p}")
        mix = (source / "mix.exs").read_text()
        if re.search(r"\{:(blitz|weld)\s*,", mix):
            errors.append(f"tooling in product dependencies: {source}")
        if re.search(r"mod:\s*\{", mix):
            errors.append(f"implicit product application callback: {source}")
        for required in ["README.md", "LICENSE", "VERSION"]:
            if not (source / required).is_file():
                errors.append(f"missing package input: {source / required}")
        for p in (source / "priv").rglob("*.py"):
            tree = ast.parse(p.read_text(), filename=str(p))
            if app == "snakebridge":
                for n in ast.walk(tree):
                    names = ([n.module or ""] if isinstance(n, ast.ImportFrom) else
                             [a.name for a in n.names] if isinstance(n, ast.Import) else [])
                    if any(x.split(".")[0] in {"grpc", "socket", "subprocess"} for x in names):
                        errors.append(f"guest dialect owns communication/launch: {p}")
    if list((bridge / "apps/snakebridge/priv").rglob("snakepit_guest")):
        errors.append("Bridge embeds a second canonical guest SDK")
    expected = (bridge / "apps/snakebridge/../../../snakepit/apps/snakepit").resolve()
    if expected != (pit / "apps/snakepit").resolve():
        errors.append("repositories must be sibling directories named snakepit and snakebridge")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pit", type=Path, required=True)
    parser.add_argument("--bridge", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--weld", action="store_true")
    parser.add_argument("--pit-artifact", type=Path)
    parser.add_argument("--bridge-artifact", type=Path)
    parser.add_argument("--registry-url")
    parser.add_argument("--registry-public-key", type=Path)
    args = parser.parse_args()
    if bool(args.registry_url) != bool(args.registry_public_key):
        parser.error("--registry-url and --registry-public-key must be supplied together")
    pit, bridge, output = args.pit.resolve(), args.bridge.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {"schema": "snake.architecture.validation/1",
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "tools": {k: shutil.which(k) for k in ["python3", "node", "mix", "elixir", "erl"]},
              "gates": []}

    def record(name, status, **fields):
        row = {"gate": name, "status": status, **fields}
        report["gates"].append(row)
        print(f"{name}: {status}", flush=True)
        return row

    def run(name, command, cwd, env=None, timeout=300):
        if not shutil.which(command[0]):
            return record(name, "blocked", command=command, reason=f"executable absent: {command[0]}")
        started = time.monotonic()
        path = output / (name + ".log")
        fullenv = os.environ.copy()
        fullenv["PYTHONDONTWRITEBYTECODE"] = "1"
        if command[0] == "mix":
            for key in ["MIX_BUILD_PATH", "MIX_DEPS_PATH", "MIX_BUILD_ROOT", "ERL_LIBS"]:
                fullenv.pop(key, None)
            fullenv["MIX_ENV"] = "test" if len(command) > 1 and command[1] == "test" else "dev"
        fullenv.update(env or {})
        try:
            r = subprocess.run(command, cwd=cwd, env=fullenv, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, timeout=timeout)
            path.write_text(r.stdout)
            return record(name, "pass" if r.returncode == 0 else "fail", command=command,
                          cwd=str(cwd), exit_code=r.returncode,
                          seconds=round(time.monotonic()-started, 3), log=path.name)
        except subprocess.TimeoutExpired as error:
            raw = error.stdout or b""
            path.write_text(raw.decode(errors="replace") if isinstance(raw, bytes) else raw)
            return record(name, "fail", command=command, reason="gate process exceeded timeout",
                          seconds=round(time.monotonic()-started, 3), log=path.name)

    errors = boundaries(pit, bridge)
    record("static-boundaries", "pass" if not errors else "fail", errors=errors,
           limitation="Lexical/Python AST checks; not BEAM compilation, xref or actual package closure")
    sdk = pit / "apps/snakepit/priv/python"
    guest = bridge / "apps/snakebridge/priv/snakebridge/python"
    run("python-values", [sys.executable, "-B", "-m", "unittest", "discover", "-s",
                          "apps/snakepit/test/python", "-v"], pit, {"PYTHONPATH": str(sdk)})
    run("python-bridge", [sys.executable, "-B", "-m", "unittest", "discover", "-s",
                          "apps/snakebridge/test/python", "-v"], bridge,
        {"PYTHONPATH": os.pathsep.join([str(guest), str(sdk)])})
    run("two-by-two-probes", [sys.executable, "-B", "apps/snakepit/test/probes/test_matrix.py"], pit)

    for root in [pit, bridge]:
        name = root.name
        app = root / "apps" / name
        deps = run(name + "-source-deps", ["mix", "deps.get"], app)
        if deps["status"] == "pass":
            run(name + "-source-compile", ["mix", "compile", "--warnings-as-errors"], app)
            run(name + "-source-tests", ["mix", "test", "--warnings-as-errors"], app)
        else:
            record(name + "-source-compile", "blocked", reason="source dependency gate unavailable or failed")
            record(name + "-source-tests", "blocked", reason="source dependency gate unavailable or failed")
        rootdeps = run(name + "-workspace-deps", ["mix", "deps.get"], root)
        if rootdeps["status"] == "pass":
            run(name + "-blitz-compile", ["mix", "blitz.workspace", "compile"], root)
            run(name + "-blitz-tests", ["mix", "blitz.workspace", "test"], root)
        else:
            record(name + "-blitz", "blocked", reason="workspace dependency gate unavailable or failed")
        if args.weld and rootdeps["status"] == "pass":
            setup = run(name + "-weld-setup", ["mix", "weld", "setup", "--root", str(root)], root)
            if setup["status"] == "pass":
                common = ["--root", str(root), "--artifact", name]
                run(name + "-weld-plan", ["mix", "weld", "plan", *common], root)
                run(name + "-weld-full", ["mix", "weld", "project", *common, "--kind", "full"], root)
                run(name + "-weld-path", ["mix", "weld", "path", *common, "--kind", "full"], root)
                if name == "snakebridge" and not (args.registry_url and args.registry_public_key):
                    record(name + "-weld-qualification", "blocked",
                           reason="unpublished candidate requires exact signed registry dependency proof")
                else:
                    registry = (["--registry-url", args.registry_url, "--registry-public-key",
                                 str(args.registry_public_key.resolve())] if args.registry_url else [])
                    run(name + "-weld-qualification",
                        ["mix", "weld", "verify", *common, "--fresh", *registry], root, timeout=1200)
            else:
                record(name + "-weld-qualification", "blocked", reason="real Weld setup failed")
        else:
            record(name + "-weld-qualification", "blocked" if args.weld else "not_requested",
                   reason="workspace dependency gate unavailable or failed" if args.weld else "--weld not selected")

    if args.pit_artifact and args.bridge_artifact and report["tools"]["mix"]:
        artifacts = [args.pit_artifact.resolve(), args.bridge_artifact.resolve()]
        invalid = [str(p) for p in artifacts if not (p / "mix.exs").is_file() or
                   p in [pit, bridge, pit / "apps/snakepit", bridge / "apps/snakebridge"] or
                   any(q.is_symlink() for q in p.rglob("*"))]
        if invalid:
            record("detached-path-consumer", "fail", reason="requires actual detached regular-file artifact roots",
                   invalid=invalid)
        else:
            consumer = output / "detached_consumer"
            consumer.mkdir(exist_ok=False)
            (consumer / "test").mkdir()
            here = Path(__file__).resolve().parent
            shutil.copyfile(here / "consumer_mix.exs.in", consumer / "mix.exs")
            shutil.copyfile(here / "consumer_test.exs", consumer / "test/consumer_test.exs")
            (consumer / "test/test_helper.exs").write_text("# ExUnit starts in consumer_test.exs\n")
            env = {"SNAKE_VERIFY_PIT_ARTIFACT": str(artifacts[0]),
                   "SNAKE_VERIFY_BRIDGE_ARTIFACT": str(artifacts[1])}
            r = run("consumer-deps", ["mix", "deps.get"], consumer, env)
            if r["status"] == "pass":
                run("detached-path-consumer", ["mix", "test", "--warnings-as-errors"], consumer, env)
            else:
                record("detached-path-consumer", "blocked", reason="consumer dependency resolution failed")
    else:
        record("detached-path-consumer", "blocked", reason="requires Mix and both actual Weld full artifact paths")
    record("production-grpc-os", "unimplemented",
           reason="no production channel, durable journal or service-manager conformance execution")

    inventory = []
    for root in [pit, bridge]:
        for p in sorted(root.rglob("*")):
            if p.is_file() and not any(x in p.parts for x in
                [".git", "__pycache__", "_build", "deps", ".weld", ".blitz", "verification-runs"]):
                inventory.append({"path": str(p.relative_to(root.parent)),
                                  "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                                  "bytes": p.stat().st_size})
    report["source_inventory"] = inventory
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["fully_qualified"] = all(r["status"] == "pass" for r in report["gates"])
    (output / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    # Nonzero means incomplete as well as failed; no absent gate becomes a green run.
    return 0 if report["fully_qualified"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
