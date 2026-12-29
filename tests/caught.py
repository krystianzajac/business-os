"""When does a test that a safeguard was taken from count as "the fault is caught"? One rule for every file with weakened copies."""
import re
import subprocess
import sys

# No word boundary in front: a test quotes a child's traceback with escaped line ends, and "\\nModuleNotFoundError" has none.
DID_NOT_WORK = re.compile(r"Traceback \(most recent call last\)(?:(?!Traceback).)*?(ImportError|ModuleNotFoundError|SyntaxError|IndentationError|TabError|NameError|UnboundLocalError)\b"
                          r"|(ImportError|ModuleNotFoundError|SyntaxError|IndentationError|TabError|NameError|UnboundLocalError): |(command not found|syntax error near|unbound variable)", re.S)


def not_proved(returncode, said):
    """Why this run does not prove the safeguard, or an empty string. A caught fault is one test that ran and failed by its own assertion, on a weakened copy that still works:
    a copy that cannot start fails every test, whatever the test is about."""
    if returncode == 0:
        return "the test still passes"
    if "Ran 1 test" not in said:
        return "the test did not run"
    if not re.search(r"FAILED \(failures=[0-9]+\)", said):
        return "the test failed by an error, not by its own assertion"
    broken = DID_NOT_WORK.search(said)
    return f"the weakened copy does not work ({next(g for g in broken.groups() if g)})" if broken else ""


def does_not_start(program):
    """Why the weakened copy cannot even start, or an empty string: every program here answers --help with its usage. Asked before its test, so that it does not depend on what the test prints."""
    run = subprocess.run([sys.executable, "-I", "-B", str(program), "--help"], capture_output=True, text=True, timeout=60)
    said = run.stdout + run.stderr
    return "" if "usage" in said.lower() and "Traceback" not in said else f"the weakened copy does not start: {said.strip()[-300:]}"
