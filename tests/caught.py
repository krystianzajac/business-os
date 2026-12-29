"""When does a test that a safeguard was taken from count as "the fault is caught"? One rule for every file with weakened copies."""
import re

DID_NOT_START = re.compile(r"\b(?:ImportError|ModuleNotFoundError|SyntaxError|IndentationError|TabError|NameError|UnboundLocalError)\b|(?:command not found|syntax error near|unbound variable)")


def not_proved(returncode, said):
    """Why this run does not prove the safeguard, or an empty string. A caught fault is one test that ran and failed by its own assertion, on a weakened copy that still works:
    a copy that cannot start fails every test, whatever the test is about."""
    if returncode == 0:
        return "the test still passes"
    if "Ran 1 test" not in said:
        return "the test did not run"
    if not re.search(r"FAILED \(failures=[0-9]+\)", said):
        return "the test failed by an error, not by its own assertion"
    broken = DID_NOT_START.search(said)
    return f"the weakened copy does not work ({broken.group(0)})" if broken else ""
