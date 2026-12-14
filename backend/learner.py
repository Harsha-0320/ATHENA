"""Authenticated learner summary. Never expose evidence fingerprints."""
import json
from pydantic import BaseModel, Field, ConfigDict
from fastapi import APIRouter
import accounts
from roadmap import plan

router = APIRouter(prefix="/api/account")


class LearningSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    goal: str = Field(max_length=180)
    remember: bool


def snapshot(profile):
    settings = profile.get("_learner", {})
    skills = profile.get("_bkt", {})
    # Stable profile numbers even when MySQL reorders JSON keys.
    labels = {}
    rows = []
    for key, skill in skills.items():
        count = len(skill["seen"])
        p = skill["p"]
        category = ("review" if p < .5 else "strong" if count >= 2 and p >= .8 else "practice")
        label = skill.get("label") or f"Concept {skill['number']}"
        labels[key] = label
        rows.append(dict(name=label, probability=p, count=count, category=category))
    rows.sort(key=lambda row: row["probability"])
    history = [dict(name=labels[e["key"]], correct=e["correct"], at=e["at"])
               for e in profile.get("_recent", []) if e["key"] in labels]
    gaps = []
    for key, skill in skills.items():
        outcomes = [e["correct"] for e in profile.get("_recent", []) if e["key"] == key][:3]
        if skill["p"] < .5 or (outcomes and not outcomes[0]):
            reason = ("Repeated misses" if outcomes.count(False) >= 2 else
                      "Low estimated recall" if skill["p"] < .5 else "Recent miss")
            gaps.append(dict(name=labels[key], reason=reason, probability=skill["p"]))
    gaps.sort(key=lambda g:g["probability"])
    return dict(gaps=gaps, goal=settings.get("goal", ""), remember=settings.get("remember", False),
                roadmap=plan(settings.get("goal", ""), rows), concepts=rows, total=sum(r["count"] for r in rows), history=history)


def number_skills(skills):
    last = max((s.get("number", 0) for s in skills.values()), default=0)
    for skill in skills.values():
        if "number" not in skill:
            last += 1
            skill["number"] = last


def read_or_save(auth, settings=None):
    with accounts.database() as cur:
        owner = accounts.identify(cur, auth)[0]
        profile = accounts.locked_profile(cur, owner)
        skills = profile.get("_bkt", {})
        migrate = any("number" not in skill for skill in skills.values())
        if migrate:
            number_skills(skills)
        if settings is not None:
            profile["_learner"] = dict(goal=settings.goal.strip(), remember=settings.remember)
            if not settings.remember:
                for skill in skills.values():
                    skill.pop("label", None)
        if settings is not None or migrate:
            cur.execute("UPDATE users SET preferences=%s WHERE id=%s", (json.dumps(profile), owner))
        return snapshot(profile)


@router.post("/learner")
def learner(auth: accounts.Auth):
    return read_or_save(auth)


@router.post("/learner/settings")
def save(settings: LearningSettings, auth: accounts.Auth):
    return read_or_save(auth, settings)
