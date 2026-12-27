#!/usr/bin/env python3
"""Check the question bank and its picture files against the Recall import rules.

Usage: python3 tools/check_bank.py [bank directory]   (default: bank)
Exit code 0 when every check passes, 1 otherwise.
"""
import base64
import glob
import json
import os
import re
import sys

MAX_FILE_BYTES = 15 * 1024 * 1024
ID_RE = re.compile(r"^[a-z0-9-]+$")
CONCEPT_ID_RE = re.compile(r"^[a-z0-9.-]+$")
PICTURE_NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
MARKER_RE = re.compile(r"\[img:([^\]]+)\]")
# Typographic quotes, en and em dashes, the ellipsis character, odd spaces.
BAD_CHARS = re.compile("[\u2018\u2019\u201a\u201c\u201d\u201e\u2013\u2014\u2026\u00a0\u2009\u202f]")
MIME_BY_EXT = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def magic_mime(data):
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    return None


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def is_rev(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def main():
    bank_dir = sys.argv[1] if len(sys.argv) > 1 else "bank"
    errors = []
    err = errors.append

    bank_path = os.path.join(bank_dir, "qbank-endo.json")
    with open(bank_path, encoding="utf-8") as f:
        bank = json.load(f)
    if os.path.getsize(bank_path) >= MAX_FILE_BYTES:
        err("qbank-endo.json is 15 MB or more")
    if bank.get("format") != "qbank" or bank.get("format_version") != 3:
        err("bank: wrong format or format_version")
    if not is_rev(bank.get("bank_rev")):
        err("bank: bank_rev is not a whole number of 1 or more")
    bank_id = bank.get("bank_id")

    concepts = bank.get("concepts", [])
    topics = bank.get("topics", [])
    items = bank.get("items", [])

    # Concepts
    concept_parent = {}
    for c in concepts:
        cid = c.get("id")
        if not cid or not CONCEPT_ID_RE.match(cid):
            err(f"concept id missing or malformed: {cid!r}")
        if cid in concept_parent:
            err(f"concept id used twice: {cid}")
        concept_parent[cid] = c.get("parent_id")
    for cid, parent in concept_parent.items():
        if parent is not None and parent not in concept_parent:
            err(f"concept {cid}: parent_id {parent} does not exist")
    sub_topics = {cid for cid, parent in concept_parent.items() if parent is not None}

    # Sheets
    topic_ids = set()
    used_pictures = set()
    for t in topics:
        tid = t.get("id")
        if not tid or not ID_RE.match(tid):
            err(f"sheet id missing or malformed: {tid!r}")
        if tid in topic_ids:
            err(f"sheet id used twice: {tid}")
        topic_ids.add(tid)
        if not is_rev(t.get("rev")):
            err(f"sheet {tid}: rev is not a whole number of 1 or more")
        if t.get("concept_id") not in sub_topics:
            err(f"sheet {tid}: concept_id is missing or is not a sub-topic")
        points = t.get("points", [])
        if not 5 <= len(points) <= 10:
            err(f"sheet {tid}: {len(points)} points (5 to 10 expected)")
        for p in points:
            if not re.match(r"^\*\*[^*]+\*\*: ", p):
                err(f"sheet {tid}: point does not start with a bold label")
        if t.get("images"):
            err(f"sheet {tid}: images list is not empty")
        if "tables" in t:
            err(f"sheet {tid}: uses the tables field")
        body = t.get("body", "")
        for block in filter(None, body.split("\n\n")):
            if not block.strip().split("\n")[-1].startswith("Source : "):
                err(f"sheet {tid}: figure block does not end with a 'Source : ' line")
        used_pictures.update(MARKER_RE.findall(body))
        if not t.get("sources"):
            err(f"sheet {tid}: no sources")

    # Questions
    item_ids = set()
    counts = {"single": 0, "kprim": 0}
    for it in items:
        iid = it.get("id")
        if not iid or not ID_RE.match(iid):
            err(f"question id missing or malformed: {iid!r}")
        if iid in item_ids:
            err(f"question id used twice: {iid}")
        item_ids.add(iid)
        if not is_rev(it.get("rev")):
            err(f"question {iid}: rev is not a whole number of 1 or more")
        if it.get("concept_id") not in sub_topics:
            err(f"question {iid}: concept_id is missing or is not a sub-topic")
        links = it.get("topic_ids", [])
        if not 1 <= len(links) <= 3:
            err(f"question {iid}: {len(links)} sheet links (1 to 3 expected)")
        for tid in links:
            if tid not in topic_ids:
                err(f"question {iid}: sheet {tid} does not exist")
        options = it.get("options", [])
        kind = it.get("type")
        if kind == "single":
            if len(options) != 5:
                err(f"question {iid}: {len(options)} options (5 expected)")
            if sum(1 for o in options if o.get("correct") is True) != 1:
                err(f"question {iid}: not exactly one correct option")
        elif kind == "kprim":
            if len(options) != 4:
                err(f"question {iid}: {len(options)} statements (4 expected)")
        else:
            err(f"question {iid}: unknown type {kind!r}")
        counts[kind] = counts.get(kind, 0) + 1
        for o in options:
            if not isinstance(o.get("correct"), bool):
                err(f"question {iid}: option without correct true or false")
            if not o.get("text"):
                err(f"question {iid}: option without text")
            if not o.get("why"):
                err(f"question {iid}: option without why")
        for field in ("stem", "explanation", "source"):
            if not it.get(field):
                err(f"question {iid}: {field} is empty")
        if not 1 <= len(it.get("pearls", [])) <= 3:
            err(f"question {iid}: pearls count is not 1 to 3")
        if not isinstance(it.get("fixed_order"), bool):
            err(f"question {iid}: fixed_order is not true or false")
        used_pictures.update(it.get("images", []))

    # Text conventions
    for label, group in (("concept", concepts), ("sheet", topics), ("question", items)):
        for entry in group:
            for s in strings(entry):
                found = BAD_CHARS.search(s)
                if found:
                    err(f"{label} {entry.get('id')}: character U+{ord(found.group()):04X} is not allowed")
                    break

    # Picture files
    pictures = {}
    paths = sorted(glob.glob(os.path.join(bank_dir, "qbank-endo-images-*.json")))
    for n, path in enumerate(paths, start=1):
        name = os.path.basename(path)
        if os.path.getsize(path) >= MAX_FILE_BYTES:
            err(f"{name} is 15 MB or more")
        with open(path, encoding="utf-8") as f:
            part = json.load(f)
        if part.get("format") != "qbank-images" or part.get("format_version") != 1:
            err(f"{name}: wrong format or format_version")
        if part.get("bank_id") != bank_id:
            err(f"{name}: bank_id differs from the bank")
        if part.get("part") != n or part.get("parts") != len(paths) or name != f"qbank-endo-images-{n}.json":
            err(f"{name}: part numbering is wrong")
        for pic, uri in part.get("images", {}).items():
            if pic in pictures:
                err(f"picture {pic} is in two files")
            pictures[pic] = name
            if not PICTURE_NAME_RE.match(pic):
                err(f"picture name not allowed: {pic}")
            expected = MIME_BY_EXT.get(os.path.splitext(pic)[1].lower())
            head, _, payload = uri.partition(",")
            if expected is None or head != f"data:{expected};base64":
                err(f"picture {pic}: extension and data type do not match")
                continue
            try:
                data = base64.b64decode(payload, validate=True)
            except ValueError:
                err(f"picture {pic}: base64 data is damaged")
                continue
            if magic_mime(data) != expected:
                err(f"picture {pic}: data is not {expected}")

    for pic in sorted(used_pictures - set(pictures)):
        err(f"picture {pic} is used in the bank but is in no picture file")
    for pic in sorted(set(pictures) - used_pictures):
        err(f"picture {pic} is in {pictures[pic]} but is not used")

    categories = len(concepts) - len(sub_topics)
    print(
        f"bank rev {bank.get('bank_rev')}: {categories} categories, {len(sub_topics)} sub-topics, "
        f"{len(topics)} sheets, {len(items)} questions "
        f"({counts.get('single', 0)} single, {counts.get('kprim', 0)} kprim), "
        f"{len(pictures)} pictures in {len(paths)} file(s)"
    )
    for e in errors[:50]:
        print("ERROR:", e)
    if len(errors) > 50:
        print(f"... and {len(errors) - 50} more")
    print("RESULT:", "all checks passed" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
