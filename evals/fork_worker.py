"""Run trusted selftest probes in fresh children of a warm, single-threaded worker."""
import csv  # Preload common fixture imports before forking.
import json
import os
import signal
import sqlite3
import sys
import unittest.mock


def run_probe(request):
    try:
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), 1)
            os.dup2(sink.fileno(), 2)
        os.chdir(request["cwd"])
        sys.path.insert(0, request["cwd"])
        args = request["args"]
        if args[0] == "-c":
            exec(compile(args[1], "<p>", "exec"), {"__name__": "__main__"})
            os._exit(0)
        result = unittest.TestResult()
        unittest.defaultTestLoader.discover(".", pattern="test*.py").run(result)
        os._exit(0 if result.wasSuccessful() and result.testsRun else 1)
    except SystemExit as exc:
        os._exit(exc.code if isinstance(exc.code, int) else 1)
    except BaseException:
        os._exit(1)


def main():
    children, results = {}, {}

    def reap():
        pid, status = os.waitpid(-1, 0)
        results[children.pop(pid)] = os.waitstatus_to_exitcode(status)

    def stop(signum, frame):
        raise SystemExit(1)

    signal.signal(signal.SIGTERM, stop)
    try:
        for line in sys.stdin:
            request = json.loads(line)
            while len(children) >= 16:
                reap()
            # Cancellation must not land between fork and registering the child.
            mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})
            try:
                pid = os.fork()
                if pid == 0:
                    signal.signal(signal.SIGTERM, signal.SIG_DFL)
                    signal.pthread_sigmask(signal.SIG_SETMASK, mask)
                    run_probe(request)
                children[pid] = request["id"]
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        while children:
            reap()
        print(json.dumps(results))
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        for pid in children:
            try:
                # A signal can interrupt reap() after waitpid but before pop.
                if not os.waitpid(pid, os.WNOHANG)[0]:
                    os.kill(pid, signal.SIGKILL)
                    os.waitpid(pid, 0)
            except ChildProcessError:
                pass  # Already reaped; this PID is no longer ours.


if __name__ == "__main__":
    main()
