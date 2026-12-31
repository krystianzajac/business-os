#!/usr/bin/env python3
"""Reference shared-channel ingress policy for the agent-teams recipe ("Shared channels").

Decides, before any model is called, whether a channel event may become an agent turn.
Order: authenticate the event and check its source (surface, declared metadata, authorised sender and
channel), then decide eligibility and retention, and only then allow anything visible in the channel. Before that point the only output is an operator log line.
The caller authenticates: it verifies the platform's signature or token and sets "authenticated" to True only
then. This module reads that flag; it checks no signature itself. A malformed event (not an object, or a
field of the wrong type) is silent, never an exception.
Standard library only; no network, no credentials.
"""
from __future__ import annotations

from dataclasses import dataclass, field

KINDS = ("direct_request", "mention", "approval", "correction", "observation", "noise")
# Only these can ever become a turn. A configured trigger can only narrow this set, never add to it.
TURN_KINDS = frozenset({"direct_request", "mention", "approval", "correction"})
# Safe default: direct messages answer direct requests, approvals and corrections; shared spaces only a mention.
DEFAULT_TRIGGERS = {
    "direct": {"direct_request", "approval", "correction"},
    "group": {"mention"},
}


@dataclass(frozen=True)
class Policy:
    authorised_senders: frozenset
    authorised_channels: frozenset
    declared_metadata: frozenset
    approved_wording: dict          # known failure class -> stable public text
    triggers: dict = field(default_factory=lambda: {k: set(v) for k, v in DEFAULT_TRIGGERS.items()})
    keep_observations: bool = False

    def __post_init__(self):
        for surface, kinds in self.triggers.items():
            wider = set(kinds) - TURN_KINDS
            if wider:
                raise ValueError(f"triggers on {surface!r} name {sorted(wider)}: observation and noise never become turns")


@dataclass(frozen=True)
class Disposition:
    outcome: str        # "turn" or "silent"
    reason: str         # auditable, for the operator log only
    store_observation: bool = False


def classify(event: dict) -> str:
    kind = event.get("kind")
    return kind if kind in KINDS else "noise"


TEXT_FIELDS = ("surface", "kind", "sender", "channel")


def decide(event: dict, policy: Policy) -> Disposition:
    """Typed disposition; silence is decided here, never by the model."""
    if not isinstance(event, dict):
        return Disposition("silent", "malformed event: not an object")
    if event.get("authenticated") is not True:
        return Disposition("silent", "unauthenticated event")
    wrong = [k for k in TEXT_FIELDS if not isinstance(event.get(k), str)]
    if wrong or not isinstance(event.get("metadata", {}), dict):
        return Disposition("silent", f"malformed event: {', '.join(wrong) or 'metadata'} of the wrong type")
    surface, kind = event.get("surface"), classify(event)
    # The source is checked before anything else is decided, retention included.
    if surface not in policy.triggers:
        return Disposition("silent", f"unknown surface {surface!r}")
    undeclared = set(event.get("metadata", {})) - policy.declared_metadata
    if undeclared:
        return Disposition("silent", f"undeclared metadata {sorted(undeclared)}")
    if event.get("sender") not in policy.authorised_senders or event.get("channel") not in policy.authorised_channels:
        return Disposition("silent", "sender or channel not authorised")
    if kind not in set(policy.triggers[surface]) & TURN_KINDS:
        keep = kind == "observation" and policy.keep_observations
        return Disposition("silent", f"{kind} is not a trigger on {surface!r}", store_observation=keep)
    return Disposition("turn", f"{kind} on {surface}")


def handle(event: dict, policy: Policy, model, send, log) -> Disposition:
    """Run one event. `model(event)` answers; `send(text)` posts to the channel; `log(line)` is operator-only."""
    try:
        d = decide(event, policy)
    except Exception as e:  # noqa: BLE001 - a policy that cannot decide stays silent
        d = Disposition("silent", f"could not decide: {type(e).__name__}")
    log(f"ingress {d.outcome}: {d.reason}")
    if d.outcome != "turn":
        return d
    try:
        reply = model(event)
    except Exception as e:  # noqa: BLE001 - every failure maps to approved wording or silence
        failure = getattr(e, "failure_class", "unknown")
        log(f"ingress failure {failure}: {type(e).__name__}")
        text = policy.approved_wording.get(failure, policy.approved_wording.get("unknown"))
        if text:
            send(text)
        return Disposition("turn", f"failed: {failure}")
    if reply:
        send(reply)
    return d
