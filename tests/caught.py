"""When does a test that a safeguard was taken from count as "the fault is caught"? One rule for every file with weakened copies."""
import re
import subprocess
import sys

SHELL_CRASH = re.compile(r"command not found|syntax error near|unbound variable")


def crash_of(said):
    """The name of the error with which the program under test crashed, or None. Its traceback stands in the output of the failed test: quoted with escaped line ends,
    or as it is, and then there is one traceback more than there are failed checks. The line of a traceback that is not indented names the error."""
    quoted = re.findall(r"Traceback \(most recent call last\):\\+n(?:(?!Traceback \(most recent call last\):).)*", said)
    if quoted:   # one error raised while another was handled gives two tracebacks: the program ended with the last
        name = re.search(r"\\n([A-Za-z_][\w.]*)(?=: |\\+n|['\"])", quoted[-1])
        return name.group(1).rsplit(".", 1)[-1] if name else "unknown error"
    blocks = re.split(r"Traceback \(most recent call last\):\n", said)[1:]
    if len(blocks) > len(re.findall(r"(?m)^(?:FAIL|ERROR): ", said)):
        names = [m.group(1) for b in blocks for m in [re.search(r"(?m)^([A-Za-z_][\w.]*)(?:: |$)", b)] if m and m.group(1) != "AssertionError"]
        return names[-1].rsplit(".", 1)[-1] if names else "unknown error"
    shell = SHELL_CRASH.search(said)
    return shell.group(0) if shell else None


def not_proved(returncode, said, crash=None):
    """Why this run does not prove the safeguard, or an empty string. A caught fault is one test that ran and failed by its own assertion, on a weakened copy that still works.
    A crash of the copy is no proof, whatever the error is called, because a broken copy fails every test. The one exception is a safeguard that exists to prevent a crash:
    its row names that error (crash), and then exactly this crash must come."""
    if returncode == 0:
        return "the test still passes"
    if "Ran 1 test" not in said:
        return "the test did not run"
    if not re.search(r"FAILED \(failures=[0-9]+\)", said):
        return "the test failed by an error, not by its own assertion"
    came = crash_of(said)
    if came == crash:
        return ""
    return f"the weakened copy crashed ({came}), and a crash is not a wrong answer" if crash is None else f"the row names the crash {crash}, and what came was {came or 'no crash'}"


def does_not_start(program):
    """Why the weakened copy cannot even start, or an empty string: every program here answers --help with its usage. Asked before its test, so that it does not depend on what the test prints."""
    run = subprocess.run([sys.executable, "-I", "-B", str(program), "--help"], capture_output=True, text=True, timeout=60)
    said = run.stdout + run.stderr
    return "" if "usage" in said.lower() and "Traceback" not in said else f"the weakened copy does not start: {said.strip()[-300:]}"
