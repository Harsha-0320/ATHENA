"""Bayesian Knowledge Tracing for document term recall, with no forgetting."""
import hashlib
import json
import accounts
from datetime import datetime, timezone
from learner import number_skills

PRIOR, GUESS, SLIP, LEARN = 0.30, 0.20, 0.10, 0.10


def update(prior, correct):
    known = prior * (1 - SLIP if correct else SLIP)
    unknown = (1 - prior) * (GUESS if correct else 1 - GUESS)
    posterior = known / (known + unknown)
    return posterior + (1 - posterior) * LEARN


def fingerprint(owner, value):
    normalized = " ".join(value.casefold().split()).rstrip(".!?")
    return hashlib.sha256(f"{owner}|{normalized}".encode()).hexdigest()


def observe(skills, owner, term, excerpt, correct):
    key = fingerprint(owner, term)
    evidence = fingerprint(owner, excerpt)
    skill = skills.setdefault(key, {"p": PRIOR, "seen": []})
    before = skill["p"]
    counted = evidence not in skill["seen"]
    if counted:
        skill["p"] = update(before, correct)
        skill["seen"].append(evidence)
    return dict(before=before, probability=skill["p"], count=len(skill["seen"]), counted=counted)


def record(auth, term, excerpt, correct, label=None):
    with accounts.database() as cur:
        owner = accounts.identify(cur, auth)[0]
        profile = accounts.locked_profile(cur, owner)
        result = observe(profile.setdefault("_bkt", {}), owner, term, excerpt, correct)
        skills = profile["_bkt"]
        key = fingerprint(owner, term)
        migrate = any("number" not in s for s in skills.values())
        number_skills(skills)
        skill = skills[key]
        remember = profile.get("_learner", {}).get("remember", False)
        if remember:
            skill["label"] = (label or term)[:80]
        result["number"] = skill["number"]
        if result["counted"]:
            event = dict(key=key, correct=correct, at=datetime.now(timezone.utc).isoformat())
            profile["_recent"] = [event, *profile.get("_recent", [])[:9]]
        if migrate or remember or result["counted"]:
            cur.execute("UPDATE users SET preferences=%s WHERE id=%s", (json.dumps(profile), owner))
        return result
