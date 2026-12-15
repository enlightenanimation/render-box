"""The plain questions a maker would type when one fact is the answer, made at build time.

Each fact gets the questions written for it once (``fact-asks.json``: three in English and one in Chinese,
written from the fact alone), and a few more by rule: the need its kind answers ("what goes wrong", "what number
passes", "which tool"), said about the entry it belongs to (a project type, a style, an operation, a model), plus
the other names of that entry. They come from the fact's own fields and from the cue words below, never from a
search or eval question. Search reads them as words; a trained matcher may read them as training pairs.
"""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path
from typing import Any

#: Questions written once for each fact from the fact alone (three English, one Chinese), by fact id.
WRITTEN = Path(__file__).resolve().parent / "fact-asks.json"


@functools.cache
def written() -> dict[str, dict[str, list[str]]]:
    try:
        return json.loads(WRITTEN.read_text(encoding="utf-8"))["asks"]
    except (OSError, ValueError, KeyError):
        return {}

#: What a question about each kind of fact sounds like, in English; ``{e}`` is the entry's name.
CUES = {
    "step": ("how do I make {e}", "what are the steps for {e}", "what order do I work in on {e}",
             "what should I do first on {e}", "workflow and method for {e}"),
    "pitfall": ("what goes wrong with {e}", "mistakes to avoid on {e}", "why does my {e} look wrong",
                "common problem with {e}", "what should I not do on {e}"),
    "check": ("how do I check {e} is right", "what number passes for {e}", "what test proves {e} works",
              "threshold to verify {e}", "how do I know {e} is done"),
    "read": ("what makes {e} look right", "how do I get the {e} look", "what defines the {e} style",
             "why does it not read as {e}", "rules of the {e} look"),
    "choice": ("which tool should I use for {e}", "what is {e} good for and not for", "limits of {e}",
               "what to use instead of {e}", "can {e} do this"),
    "model": ("which open model does {e}", "is there a newer open model for {e}", "what model should I run for {e}",
              "when was {e} released"),
    "format": ("which file format for {e}", "what file type stores {e}", "what is the {e} format"),
    "good": ("what is {e} good for", "when should I use {e}", "is {e} the right choice for this"),
    "bad": ("what is {e} bad at", "when should I not use {e}", "what does {e} fail at"),
    "limit": ("what are the limits of {e}", "how big or long can {e} go", "maximum for {e}"),
    "stage": ("what does the {e} stage hand on", "what comes before and after {e}", "what gate ends the {e} stage",
              "what goes into {e}"),
    "toolkit": ("is there an open tool for {e}", "which library does {e}", "is {e} adopted"),
    "about": ("what does {e} do", "what goes into {e} and what comes out", "inputs and outputs of {e}"),
    "review": ("{e} compared with the alternatives", "what to use instead of {e}", "is {e} better than another tool"),
    "procedure": ("step by step procedure for {e}", "how do I build {e} in the world tree", "what is the next step on {e}"),
    "merge": ("how do I merge the branches of {e}", "in what order do parts of {e} merge", "merge clash on {e}"),
    "branch": ("what should I branch to compare on {e}", "how do I compare versions of {e}"),
    "world": ("how does the world tree work", "{e} in the world tree", "world versions branches and merge"),
}
_HEAD = re.compile(r"^[^:]{1,80}:\s*")


def _subject(fact: dict[str, Any]) -> str:
    """What the questions are about: the entry's name, or for a model, format or tool the job its summary names."""
    name = str(fact.get("entry_name") or "").strip()
    if fact["kind"] in ("model", "format", "toolkit"):
        job = _HEAD.sub("", fact["text"]).split(".")[0]
        return f"{name}: {job}"[:160]
    if fact["kind"] == "choice":
        return name
    if fact["kind"] == "stage":
        return f"{name}: " + fact["text"].split(":", 1)[0].split(", ", 2)[-1].lower()
    return name.lower()


def asks_for(fact: dict[str, Any]) -> list[str]:
    subject = _subject(fact)
    asks = [cue.format(e=subject) for cue in CUES.get(fact["kind"], ())]
    place = fact["id"].rsplit(":", 1)[-1]
    if fact["kind"] == "step" and place == "1":
        asks += [f"what do I write down or decide first on {subject}", f"how do I start {subject}"]
    asks += [str(alias) for alias in fact.get("aliases") or ()][:6]
    own = written().get(fact["id"]) or {}
    asks += [*own.get("en", ()), *own.get("zh", ())]
    return list(dict.fromkeys(a for a in asks if a.strip()))
