"""Select a lesson from verified account evidence, independently of generation."""
import json
import re

import accounts
from learner import number_skills, snapshot
from roadmap import match, plan


def summary(profile):
    number_skills(profile.get("_bkt", {}))
    data = snapshot(profile)
    if not data["total"]:
        return ""
    count = len(data["concepts"])
    progress = f"You’ve practised {count} concept{'s' if count != 1 else ''}."
    if data["gaps"]:
        name = match(data["gaps"][0]["name"]) if data["remember"] else None
        return progress + (f" Let’s revisit {name}." if name else " A review is due in your learning profile.")
    return progress + " You can continue your learning path."


def choose(profile, question):
    number_skills(profile.get("_bkt", {}))
    data = snapshot(profile)
    if not data["remember"]:
        return None
    target = match(question, goal=True)
    if not target and re.search(r"\b(what (should|can) I (study|learn|revise|review)|my (weaknesses|gaps|next lesson)|recommend a topic)\b", question, re.I):
        target = next((match(g["name"]) for g in data["gaps"] if match(g["name"])), None)
        if not target and data["roadmap"] and data["roadmap"]["mapped"]:
            target = data["roadmap"]["target"]
    if not target:
        return None
    path = plan(target, data["concepts"])
    known = [step for step in path["steps"] if step["state"] != "untested"]
    if not known:
        return None
    focus = min(known, key=lambda step:step["probability"])
    topic = focus["name"]
    row = next(r for r in data["concepts"] if match(r["name"]) == topic)
    activity = focus if focus["state"] == "review" else path["steps"][-1]
    return dict(target=target, topic=topic, state=focus["state"], count=row["count"],
                percent=round(100*focus["probability"]), task=activity["task"])


def for_account(auth, question):
    with accounts.database() as cur:
        raw = accounts.identify(cur, auth)[2]
    return choose(json.loads(raw) if raw else {}, question)


# Factual constraints for common confusions, separate from generated examples.
CONCEPT_NOTES = {
    "GroupBy": "A DataFrame is a table with named columns. GroupBy collects rows sharing a key. Use df.shape for the table dimensions. Use df.groupby('department').size() for row counts per department.",
    "Stack": "A stack removes the most recently added item first.",
    "Queue": "A FIFO queue removes the earliest remaining arrival first.",
    "SQL HAVING": "WHERE filters rows before grouping. HAVING filters groups after grouping.",
    "SQL GROUP BY": "Rows with matching grouping keys form groups. ORDER BY controls result ordering.",
    "Dependency injection": "The caller or container supplies a dependency from outside the class.",
}


def instruction(decision):
    style = {
        "review": "First explain {topic} in everyday words. Then show how {target} uses {topic} in the example.",
        "practice": "Reinforce {topic} with one fresh example while explaining {target}.",
        "strong": "The learner knows {topic}. Show a concrete {target} operation and interpret the result. Avoid generic definitions."
    }[decision["state"]].format(**decision)
    note = CONCEPT_NOTES.get(decision["target"], "")
    if decision["target"] == "GroupBy" and decision["topic"] == "DataFrame":
        if decision["state"] == "review":
            note = "Explain that a DataFrame is a table with named columns. df.shape gives (rows, columns). GroupBy puts rows with the same department together. Do not discuss counts per group."
        else:
            note = "Show the exact expression df.groupby('department').size() and explain that it counts rows per department."
    return (" Teaching guidance based on quiz evidence. " + style +
            " Respect the requested format. Never invent scores or describe untested skills as weak. "
            "Use this specific example when compatible with the question: " + decision["task"] + (" Reference facts: " + note + " Use literal examples, avoid analogies." if note else ""))
