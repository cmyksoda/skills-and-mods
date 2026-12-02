#!/usr/bin/env python3
"""Gate 2 of the writing-style skill: a deterministic scan for slop patterns.

Reads plain text, Markdown or MediaWiki and reports pattern findings with line
numbers, a weighted score and a band. It reports patterns, never authorship.

    check_slop.py [--profile prose|docs|notes|author] [--format auto|text|markdown|mediawiki]
                  [--json] [--fail-over N] [--stats] [FILE ...]

With no FILE it reads standard input. --stats prints voice measurements
(for /teach-voice) instead of findings.
"""

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

PROFILES = ("prose", "docs", "notes", "author")
FLOOR, REFLEX, FINISH, INFO = 3, 2, 1, 0
BANDS = ((2, "clean"), (6, "light edit"))

# Habits writers use on purpose in their own voice. Under the author profile they are reported,
# never scored.
AUTHOR_HABITS = (
    "dash", "hyphen", "negative parallelism", "colon-then-reveal", "staccato", "same opener",
    "inline-header", "rule of three", "uniform", "metronomic", "trailing affirmation",
    "performed candor",
)
IGNORE = re.compile(r"<!--\s*slop-ignore\b(?P<rules>[^>]*?)-->", re.I)

# Each entry: (regex, label, hint, weight in docs and notes). None means "same as prose".
TELL_WORDS = [
    (r"delv(?:e|es|ed|ing)", "delve", "say what was looked at", None),
    (r"tapestr(?:y|ies)", "tapestry", "name the actual mix", None),
    (r"(?:a |the )?testaments? to", "testament to", "say what it shows, or cut it", None),
    (
        r"underscor(?:es|ed|ing)|underscore (?:the|its|their|how|that|this)",
        "underscore (verb)", "use 'shows', or cut it", None,
    ),
    (r"pivotal", "pivotal", "say what changed", None),
    (r"realms?", "realm", "name the field", None),
    (r"beacons?", "beacon", "say what it does", None),
    (r"symphon(?:y|ies)", "symphony", "name the parts", None),
    (
        r"landscapes?(?! (?:mode|orientation|format|photo))",
        "landscape", "fine for scenery or screen orientation", None,
    ),

    (r"foster(?:s|ed|ing)?", "foster", "use 'help' or 'build'", None),
    (r"garner(?:s|ed|ing)?", "garner", "use 'get' or 'earn'", None),
    (r"intricate(?:ly)?|intricac(?:y|ies)", "intricate", "say what makes it complicated", None),
    (r"vibrant", "vibrant", "name the color or the activity", None),
    (r"boast(?:s|ed|ing)?", "boast", "use 'has'", None),
    (r"meticulous(?:ly)?", "meticulous", "say what care was taken", None),
    (r"showcas(?:e|es|ed|ing)", "showcase", "use 'show'", None),
    (r"seamless(?:ly)?", "seamless", "say what works without a step", None),
    (r"embark(?:s|ed|ing)?", "embark", "use 'start'", None),
    (r"nestled", "nestled", "say where it is", None),
    (r"bustling", "bustling", "say what's happening", None),
    (r"interplay", "interplay", "say how they affect each other", None),
    (r"enduring", "enduring", "say how long", None),
    (r"bolster(?:s|ed|ing)?", "bolster", "use 'support' or 'strengthen'", None),
    (
        r"ever-(?:evolving|changing|growing|expanding)",
        "ever-evolving", "say what changed and when", None,
    ),

    (r"game-?chang(?:er|ers|ing)", "game-changer", "say what it changes", None),
    (
        r"cutting-edge|state-of-the-art|next-generation|world-class|best-in-class",
        "hype adjective", "say what's new about it", None,
    ),
    (
        r"groundbreaking|revolutionar(?:y|ies)|revolutioniz(?:e|es|ed|ing)",
        "revolutionary", "say what it does differently", None,
    ),
    (r"transformative", "transformative", "say what it changes", None),
    (
        r"supercharg(?:e|es|ed|ing)|turbocharg(?:e|es|ed|ing)",
        "supercharge", "give the measured speedup, if there is one", None,
    ),
    (r"effortless(?:ly)?", "effortless", "say how many steps it takes", None),
    (r"empower(?:s|ed|ing)?", "empower", "say what it lets the reader do", None),
    (r"elevat(?:e|es|ing)(?! privileges)", "elevate", "say what improves", None),
    (r"unleash(?:es|ed|ing)?", "unleash", "say what it allows", None),
    (
        r"unlock(?:s|ing)? (?:the |your |its |their )?(?:full )?(?:potential|possibilities|power)",
        "unlock potential", "say what becomes possible", None,
    ),
    (r"(?:deep[- ]dive|dive (?:deep )?into)", "deep dive", "say what's covered", None),
    (
        r"(?:your|our|my|the|this) [\w-]+ journey|journey (?:of|into|through|toward)",
        "journey (metaphor)", "say what happened", None,
    ),
    (r"robust(?:ly|ness)?", "robust", "say what it survives", INFO),
    (r"at its (?:core|heart)", "at its core", "cut it and say the thing", None),
]

CLARITY = [
    (r"utiliz(?:e|es|ed|ing|ation)", "utilize", "use", None),
    (r"leverag(?:e|es|ed|ing)(?= \w)", "leverage (verb)", "use", None),
    (r"in order to", "in order to", "to (a clarity edit, not a tell)", None),
    (r"due to the fact that", "due to the fact that", "because", None),
    (r"spearhead(?:s|ed|ing)?", "spearhead", "lead", None),
    (r"paradigms?(?:-shifting| shift)?", "paradigm", "say what changed", None),
    (r"holistic(?:ally)?", "holistic", "whole, or name the parts", None),
    (r"multifaceted", "multifaceted", "name the facets", None),
    (r"actionable (?:insights?|steps?|items?)", "actionable insights", "say what to do", None),
    (r"facilitat(?:e|es|ed|ing)", "facilitate", "help or let", INFO),
    (r"commenc(?:e|es|ed|ing)", "commence", "start", None),
    (r"ascertain(?:s|ed|ing)?", "ascertain", "find out", None),
    (r"endeavou?rs?", "endeavor", "try, or name the project", None),
    (r"at this (?:point|moment) in time", "at this point in time", "now", None),
    (r"prior to", "prior to", "before", None),
    (r"in the event that", "in the event that", "if", None),
    (r"with (?:regard|respect) to", "with regard to", "about", None),
    (r"is able to|are able to", "is able to", "can", None),
    (
        r"a (?:wide|broad|diverse|vast) (?:range|array|variety|selection) of",
        "a wide range of", "name them, or give the count", None,
    ),
    # "follow" is ambiguous in technical text, so it is flagged in every sense.
    (
        r"follow(?:s|ed|ing)?",
        "follow [core]", "say what happens: moves with, comes after, then, uses, matches", None,
    ),
]

# Ordinary alone, a tell in company: scored only when 2+ distinct ones share a paragraph.
CLUSTER_WORDS = [
    r"harness(?:es|ed|ing)?", r"navigat(?:e|es|ed|ing)", r"streamlin(?:e|es|ed|ing)",
    r"resonat(?:e|es|ed|ing)", r"nuanced?", r"crucial(?:ly)?", r"myriad", r"plethora",
    r"encompass(?:es|ed|ing)?", r"catalyz(?:e|es|ed)", r"reimagin(?:e|es|ed|ing)",
    r"galvaniz(?:e|es|ed)", r"augment(?:s|ed|ing)?", r"cultivat(?:e|es|ed|ing)",
    r"illuminat(?:e|es|ed|ing)", r"elucidat(?:e|es|ed)", r"cornerstones?", r"paramount", r"poised",
    r"burgeoning", r"nascent", r"quintessential", r"overarching", r"quietly",
    r"enhanc(?:e|es|ed|ing|ement)", r"valuable", r"notably", r"additionally", r"comprehensive",
    r"highlight(?:s|ed|ing)",
    r"key (?:feature|role|factor|aspect|component|element|takeaway|insight|benefit|advantage)s?",
    r"dynamic", r"innovati(?:ve|on)", r"compelling", r"remarkabl[ey]", r"significant(?:ly)?",
    r"profound(?:ly)?", r"renowned", r"exemplif(?:y|ies|ied)", r"unparalleled", r"unprecedented",
    r"invaluable", r"align(?:s|ed)? with", r"ecosystems?", r"empowering", r"curated", r"elevated",
    r"holistic",
]

PHRASES = [
    # Core list (graphic-design slop-tropes): floor.
    (
        r"(?:it'?s|it is) worth (?:noting|mentioning|pointing out)|worth noting",
        "stock phrase [core]", "cut it and say the thing", FLOOR, None,
    ),
    (r"honest caveat", "stock phrase [core]", "cut the frame", FLOOR, None),
    (
        r"let'?s (?:dive|jump|dig) (?:in|into|right in)|let'?s explore|let'?s break "
        r"(?:it|this) down",
        "stock opener [core]", "start with the first fact", FLOOR, None,
    ),
    (
        r"in today'?s (?:fast-paced |rapidly[- ]evolving |ever-changing |digital |modern )*"
        r"(?:world|landscape|age|era|climate)",
        "stock opener [core]", "cut it", FLOOR, None,
    ),
    (
        r"whether you'?re an? [^,.;]{1,40},? or an? ",
        "stock phrase [core]", "name the one reader", FLOOR, None,
    ),
    (r"gone are the days|say goodbye to", "stock phrase [core]", "say what changed", FLOOR, None),
    (
        r"^(?:in summary|in conclusion|to sum up|moreover|furthermore)\b",
        "stock transition [core]", "cut it", FLOOR, None,
    ),

    # Chatbot residue and leftovers: floor.
    (
        r"i hope this helps|great question|happy to help|you'?re absolutely right|let me know if|"
        r"feel free to (?:reach out|ask|let me know)",
        "chatbot residue", "delete", FLOOR, None,
    ),
    (
        r"as an ai\b|as a (?:large )?language model|my (?:knowledge|training) cutoff|"
        r"as of my last (?:update|training)",
        "chatbot residue", "delete", FLOOR, None,
    ),
    (r"^(?:certainly|absolutely|of course|sure thing)!", "chatbot residue", "delete", FLOOR, None),
    (
        r"would you like me to|here is (?:a|the|your) (?:summary|draft|revised|rewritten|updated)",
        "chatbot residue", "delete", FLOOR, None,
    ),

    # Throat-clearing and performed candor.
    (
        r"here'?s the thing|the thing is,|let'?s be honest|to be (?:honest|frank)|real talk|"
        r"make no mistake",
        "performed candor", "cut the frame", REFLEX, None,
    ),
    (
        r"without further ado|here'?s what you need to know|picture this|imagine a world|"
        r"(?:have you )?ever wondered",
        "throat-clearing", "start with the first fact", REFLEX, None,
    ),
    (
        r"look no further|when it comes to|at the end of the day|the bottom line is",
        "throat-clearing", "cut it", REFLEX, INFO,
    ),
    (
        r"let that sink in|read that again|sit with that|that'?s not nothing|the punchline is|"
        r"here'?s where it gets",
        "performed insight", "cut it", REFLEX, None,
    ),
    (
        r"^(?:the (?:catch|kicker|twist|result|best part|secret|answer)|plot twist)[?:]",
        "infomercial hook", "say it in one sentence", REFLEX, None,
    ),

    # Planted worry (clean-copy): reassurance about a problem nobody raised.
    (
        r"don['’]?t worry|do not worry|no need to worry|nothing to worry about|rest assured",
        "planted worry",
        "cut it, or state the fact plainly where readers really do wonder",
        REFLEX,
        None,
    ),
    (
        r"(?:this|that) is (?:perfectly |completely |totally )?normal\b",
        "planted worry", "keep it only where readers really do stop and wonder", FINISH, INFO,
    ),

    # Puffery and significance staging.
    (
        r"(?:stands|serves) as an? (?:testament|reminder|symbol|beacon)",
        "puffery", "say what it shows", REFLEX, None,
    ),
    (
        r"plays? an? (?:vital|crucial|pivotal|key|significant|important|central) role",
        "puffery", "say what it does", REFLEX, None,
    ),
    (
        r"(?:leaves?|left) an? (?:lasting|indelible|enduring) (?:impact|mark|legacy|impression)|"
        r"indelible mark",
        "puffery", "say what changed", REFLEX, None,
    ),
    (
        r"setting the stage for|paves? the way for|paving the way|ushering in",
        "puffery", "say what came next", REFLEX, None,
    ),
    (
        r"marks? an? (?:pivotal|significant|new|major|important) "
        r"(?:moment|milestone|chapter|era|step)|a new era",
        "puffery", "say what happened", REFLEX, None,
    ),
    (
        r"the future looks bright|only time will tell|exciting times ahead|continues to thrive|"
        r"despite (?:these|its|the) challenges",
        "puffery", "end on the last concrete fact", REFLEX, None,
    ),
    (
        r"takes? (?:it|things) to the next level|speaks volumes|rich "
        r"(?:history|heritage|tradition)",
        "puffery", "say what's true", REFLEX, None,
    ),
    (r"\band everything in between\b", "false range", "name what's covered", REFLEX, None),

    # Borrowed authority.
    (
        r"experts (?:say|agree|believe|argue|suggest)|studies (?:show|suggest|have shown)|"
        r"research (?:shows|suggests)|it is widely (?:believed|regarded|considered)|industry "
        r"(?:reports|leaders|experts)|observers have|some critics",
        "vague attribution", "name the source, or cut the claim", REFLEX, None,
    ),

    # Hedging and copula avoidance.
    (
        r"could potentially|may potentially|might possibly|could possibly|may perhaps|"
        r"might perhaps|it could be argued",
        "hedge stack", "keep one hedge, or none", FINISH, None,
    ),
    (
        r"it'?s important to (?:note|remember|understand)|it is important to "
        r"(?:note|remember|understand)",
        "throat-clearing", "cut it", REFLEX, FINISH,
    ),
    (
        r"(?:serves|stands|functions|acts) as (?:a|an|the)\b",
        "copula avoidance", "use 'is'", FINISH, None,
    ),
    (
        r"(?:and that'?s|which is) (?:a good thing|exactly what you want|okay|the point)|"
        r"and that matters",
        "trailing affirmation", "cut it", FINISH, None,
    ),
]

TRAILING_ING = re.compile(
    r",\s+(?:highlighting|underscoring|emphasizing|showcasing|reflecting|symbolizing|signaling|"
    r"cementing|solidifying|fostering|cultivating|encompassing|ensuring|paving|marking|"
    r"contributing to|demonstrating|illustrating|reinforcing|offering|underlining)"
    r"\b[^.!?]*[.!?]?$",
    re.I,
)

NEG_PARALLEL = [
    re.compile(
        r"\b(?:it'?s|it is|this is|that'?s|that is|they'?re|they are)\s+not\s+"
        r"(?:just|only|merely|simply|about)?\s*[^.!?;]{1,80}?\s*[,;:—–]\s*(?:but\s+)?"
        r"(?:it'?s|it is|they'?re|this is|that'?s)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:isn'?t|aren'?t|wasn'?t|is not|are not)\s+(?:just|only|merely|simply)\s+"
        r"[^.!?;]{1,60}?\s*[,;:—–]\s*(?:but\s+)?(?:it'?s|it is|they'?re|it was|it'?s also)\b",
        re.I,
    ),
    re.compile(
        r"\bnot\s+(?:just|only|merely|simply)\s+[^.!?;]{1,60}?,?\s+but\s+(?:also\s+)?",
        re.I,
    ),
    re.compile(r"\bless about\s+[^.!?;]{1,50}?,?\s+(?:and\s+)?more about\b", re.I),
    re.compile(r"\bno\s+[\w' -]{1,25},\s+no\s+[\w' -]{1,25},?\s+(?:just|only|simply)\b", re.I),
]
SPLIT_NEG_FIRST = re.compile(
    r"^(?:it|this|that|the \w+)(?:'s| is| was)\s+(?:not|n't)\b"
    r"|^(?:it|this|that) (?:isn't|wasn't)\b",
    re.I,
)
SPLIT_NEG_SECOND = re.compile(r"^(?:it'?s|it is|it was|this is|that'?s|they'?re|the real)\b", re.I)

LABEL_WORDS = {
    "note", "warning", "tip", "caution", "important", "example", "examples", "requires",
    "requirement", "requirements", "default", "defaults", "source", "download", "version", "author",
    "license", "update", "edit", "usage", "controls", "fix", "fixed", "changes", "changed", "added",
    "removed", "known issue", "known issues", "see also", "credits", "q", "a", "status", "result",
    "results", "input", "output",
}
COLON_REVEAL = re.compile(r"^(?P<head>[^:]{2,60}):\s+(?P<tail>[^:]{1,60}?)[.!]?$")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿⭐⬆↔-⇿]")
WORD = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
ABBREV = re.compile(
    r"\b(?:e\.g|i\.e|etc|vs|approx|ca|cf|Mr|Mrs|Ms|Dr|St|No|Vol|Fig|fig|Jr|Sr|Inc|Ltd)\."
)
SENT_SPLIT = re.compile(r"(?<=[.!?])[\"'”’)\]]*\s+(?=[\"'“‘(\[]?[A-Z0-9])")
QUOTED = re.compile(r'"[^"\n]{1,200}"|\u201c[^\u201d\n]{1,200}\u201d')
CONTRACTION = re.compile(
    r"(?:n['’]t|['’](?:re|ve|ll|m|d))$|^(?:it|that|there|here|what|who|where|he|she|let)['’]s$"
)
TRIAD = re.compile(r"\b\w+(?:[ -]\w+){0,2}, \w+(?:[ -]\w+){0,2},? (?:and|or) \w+(?:[ -]\w+){0,2}\b")
LEFTOVERS = [
    (
        re.compile(r"utm_source=(?:chatgpt|openai|claude|perplexity|copilot|gemini)", re.I),
        "AI-tool URL parameter",
    ),
    (
        re.compile(r"oaicite|contentReference\[|citeturn\d|\boai_citation\b"),
        "chatbot citation markup",
    ),
    (
        re.compile(
            r"(?<!\[)\[(?:needs|your|insert|add|placeholder|name of|todo)\b[^\]\n]{0,160}\]",
            re.I,
        ),
        "unfilled placeholder",
    ),
    (
        re.compile(r"\b(?:19|20)\d\d-XX-XX\b|\bTODO\b|\bTBD\b|\bFIXME\b|lorem ipsum", re.I),
        "unfilled placeholder",
    ),
]


@dataclass
class Unit:
    kind: str
    text: str
    starts: list
    bold: int = 0
    inline_header: bool = False
    quoted: str = ""

    def line_at(self, offset):
        line = self.starts[0][1]
        for start, number in self.starts:
            if start > offset:
                break
            line = number
        return line


@dataclass
class Finding:
    line: int
    category: str
    rule: str
    weight: int
    excerpt: str
    hint: str = ""


@dataclass
class Report:
    path: str
    format: str
    profile: str
    words: int = 0
    sentences: int = 0
    score: int = 0
    per_1000: float = 0.0
    band: str = ""
    rhythm: dict = field(default_factory=dict)
    dashes: dict = field(default_factory=dict)
    findings: list = field(default_factory=list)


FENCED_CODE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
CODE_SPAN = re.compile(r"`[^`\n]+`")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
HTML_TAG = re.compile(r"</?[a-zA-Z][^>\n]*>")


def blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def mask_quotes(text):
    """Quotations are protected, so their words are hidden while lengths and offsets stay put."""
    hide = lambda m: m.group(0)[0] + re.sub(r"\S", "q", m.group(0)[1:-1]) + m.group(0)[-1]
    return QUOTED.sub(hide, text)


def mask_code(text, fmt):
    if fmt == "markdown":
        text = FENCED_CODE.sub(blank, text)
        return CODE_SPAN.sub(blank, text)
    if fmt == "mediawiki":
        return re.sub(
            r"<(pre|source|syntaxhighlight|code|nowiki)[^>]*>.*?</\1>", blank, text, flags=re.S
        )
    return text


def guess_format(path, text):
    suffix = Path(path).suffix.lower()
    if suffix in (".md", ".markdown"):
        return "markdown"
    if suffix in (".wiki", ".mediawiki", ".mw"):
        return "mediawiki"
    if re.search(r"\{\{|'''|^=+ .+ =+\s*$", text, re.M):
        return "mediawiki"
    if re.search(r"^#{1,6} |\*\*\S|^```", text, re.M):
        return "markdown"
    return "text"


def strip_markdown(text):
    text = re.sub(r"\A(\+\+\+|---)\n.*?\n\1\s*\n", blank, text, flags=re.S)
    text = FENCED_CODE.sub(blank, text)
    text = HTML_COMMENT.sub(blank, text)
    text = re.sub(r"\{\{<.*?>\}\}|\{\{%.*?%\}\}", blank, text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = CODE_SPAN.sub("codespan", text)
    text = re.sub(r"<https?://[^>]+>|https?://\S+", "", text)
    return HTML_TAG.sub("", text)


def strip_mediawiki(text):
    text = HTML_COMMENT.sub(blank, text)
    text = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", blank, text, flags=re.S)
    text = re.sub(r"<(pre|source|syntaxhighlight|code)[^>]*>.*?</\1>", blank, text, flags=re.S)
    text = re.sub(r"^\{\|.*?^\|\}", blank, text, flags=re.S | re.M)
    while re.search(r"\{\{[^{}]*\}\}", text):
        text = re.sub(r"\{\{[^{}]*\}\}", blank, text)
    text = re.sub(r"\[\[(?:File|Image|Category|Media):[^\]]*\]\]", "", text, flags=re.I)
    text = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\]|https?://\S+", "", text)
    text = re.sub(r"</?nowiki>|__[A-Z]+__", "", text)
    return HTML_TAG.sub("", text)


def bold_spans(line, fmt):
    if fmt == "mediawiki":
        return re.findall(r"'''(?!')(.+?)'''", line)
    if fmt == "markdown":
        return re.findall(r"\*\*(.+?)\*\*|__(.+?)__", line)
    return []


def unmark(line, fmt):
    if fmt == "mediawiki":
        return re.sub(r"'{2,5}", "", line)
    if fmt == "markdown":
        return re.sub(r"\*\*|__|(?<!\w)[*_](?=\S)|(?<=\S)[*_](?!\w)", "", line)
    return line


def build_units(text, fmt):
    if fmt == "markdown":
        text = strip_markdown(text)
    elif fmt == "mediawiki":
        text = strip_mediawiki(text)
    heading = re.compile(r"^=+\s*(.*?)\s*=+\s*$" if fmt == "mediawiki" else r"^#{1,6}\s+(.*)$")
    list_item = re.compile(
        r"^\s*[*#:;]+\s*(.*)$" if fmt == "mediawiki" else r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$"
    )
    skip = re.compile(r"^\s*(?:\||>|-{3,}\s*$|\*{3,}\s*$|_{3,}\s*$)")
    units, para = [], None

    def close():
        nonlocal para
        if para and para.text.strip():
            units.append(para)
        para = None

    for number, raw in enumerate(text.split("\n"), start=1):
        if not raw.strip() or skip.match(raw):
            close()
            continue
        bolds = len(bold_spans(raw, fmt))
        if (m := heading.match(raw)) and fmt != "text":
            close()
            units.append(Unit("heading", unmark(m.group(1), fmt).strip(), [(0, number)]))
            continue
        if m := list_item.match(raw):
            close()
            body = m.group(1)
            header = bool(re.match(r"\s*('''|\*\*)[^'*]{1,40}?:?\s*\1\s*:?", body))
            units.append(Unit("list", unmark(body, fmt).strip(), [(0, number)], bolds, header))
            continue
        line = re.sub(r"\s+", " ", unmark(raw, fmt)).strip()
        if para is None:
            para = Unit("para", "", [])
        para.starts.append((len(para.text) + (1 if para.text else 0), number))
        para.text = f"{para.text} {line}" if para.text else line
        para.bold += bolds
    close()
    return units


def sentences(text):
    protected = ABBREV.sub(lambda m: m.group(0)[:-1] + "\x00", text)
    out, start = [], 0
    for m in SENT_SPLIT.finditer(protected):
        out.append((start, protected[start:m.start()].replace("\x00", ".")))
        start = m.end()
    if start < len(protected):
        out.append((start, protected[start:].replace("\x00", ".")))
    return [(offset, s.strip()) for offset, s in out if s.strip()]


def word_count(text):
    return len(WORD.findall(text))


def clip(text, start, end, pad=30):
    left = max(0, start - pad)
    right = min(len(text), end + pad)
    snippet = text[left:right].strip()
    return ("…" if left else "") + snippet + ("…" if right < len(text) else "")


class Scanner:
    def __init__(self, profile):
        self.profile = profile
        self.docs = profile in ("docs", "notes")
        self.findings = []

    def add(self, unit, offset, category, rule, weight, excerpt, hint=""):
        if self.profile == "author" and any(habit in rule for habit in AUTHOR_HABITS):
            weight, hint = INFO, "the author's own habit; keep it unless asked"
        self.findings.append(Finding(unit.line_at(offset), category, rule, weight, excerpt, hint))

    def pick(self, prose_weight, docs_weight):
        return docs_weight if self.docs and docs_weight is not None else prose_weight

    def lexical(self, unit):
        text = unit.text
        tells = set()
        for pattern, label, hint, docs_weight in TELL_WORDS:
            for m in re.finditer(rf"\b{pattern}\b", text, re.I):
                weight = self.pick(FINISH, docs_weight)
                self.add(
                    unit, m.start(), "lexical", f"tell word: {label}", weight,
                    clip(text, m.start(), m.end()), hint,
                )
                if weight:
                    tells.add(label)
        if len(tells) >= 3 and unit.kind == "para":
            self.add(
                unit, 0, "lexical", "tell-word cluster", REFLEX, ", ".join(sorted(tells)),
                "3+ distinct tell words in one paragraph",
            )

        for pattern, label, hint, docs_weight in CLARITY:
            for m in re.finditer(rf"\b{pattern}\b", text, re.I):
                self.add(
                    unit, m.start(), "clarity", label, self.pick(FINISH, docs_weight),
                    clip(text, m.start(), m.end()), hint,
                )

        hits = {}
        for pattern in CLUSTER_WORDS:
            if m := re.search(rf"\b{pattern}\b", text, re.I):
                hits.setdefault(m.group(0).lower(), m.start())
        if len(hits) >= 2:
            for word, offset in hits.items():
                self.add(
                    unit, offset, "lexical", f"cluster word: {word}", FINISH,
                    clip(text, offset, offset + len(word)),
                    f"{len(hits)} cluster words share this paragraph",
                )

    def phrases(self, unit, sents):
        for pattern, label, hint, weight, docs_weight in PHRASES:
            anchored = pattern.startswith("^")
            targets = sents if anchored else [(0, unit.text)]
            for offset, target in targets:
                for m in re.finditer(pattern if anchored else rf"\b{pattern}", target, re.I | re.M):
                    start = offset + m.start()
                    self.add(
                        unit, start, "phrase", label, self.pick(weight, docs_weight),
                        clip(unit.text, start, offset + m.end()), hint,
                    )

    def structure(self, unit, sents):
        text = unit.text
        for regex in NEG_PARALLEL:
            for m in regex.finditer(text):
                self.add(
                    unit, m.start(), "structure", "negative parallelism [core]", FLOOR,
                    clip(text, m.start(), m.end(), 10), "say the positive claim once",
                )

        for (offset, first), (_, second) in zip(sents, sents[1:]):
            if (
                SPLIT_NEG_FIRST.match(first)
                and word_count(first) <= 12
                and SPLIT_NEG_SECOND.match(second)
            ):
                self.add(
                    unit, offset, "structure", "negative parallelism, split [core]", FLOOR,
                    f"{first} {second}"[:120], "say the positive claim once",
                )

        for offset, sentence in sents:
            if TRAILING_ING.search(sentence):
                self.add(
                    unit, offset, "structure", "trailing -ing rider", self.pick(REFLEX, FINISH),
                    sentence[-90:], "cut the tail or make it its own claim",
                )
            if unit.kind != "list" and (m := COLON_REVEAL.match(sentence)):
                head, tail = m.group("head"), m.group("tail")
                if (
                    head.strip().lower() not in LABEL_WORDS
                    and word_count(head) <= 7
                    and word_count(tail) <= 6
                    and "codespan" not in tail
                ):
                    self.add(
                        unit, offset, "structure", "colon-then-reveal [core]", FLOOR,
                        sentence[:120], "say it as one plain sentence",
                    )

        if unit.kind == "para":
            self.rhythm_runs(unit, sents)
            triads = list(TRIAD.finditer(text))
            if len(triads) >= 2:
                self.add(
                    unit, triads[1].start(), "rhythm", "rule of three, repeated",
                    self.pick(FINISH, INFO), clip(text, triads[1].start(), triads[1].end(), 5),
                    f"{len(triads)} triads in one paragraph; keep three only when there are three",
                )
            if unit.bold > 3:
                self.add(
                    unit, 0, "format", "bold overuse", FINISH,
                    f"{unit.bold} bold spans in one paragraph",
                    "bold one thing per section at most",
                )

        for m in re.finditer(r"\"([^\"\n]{1,30})\"|“([^”\n]{1,30})”", unit.quoted):
            phrase = m.group(1) or m.group(2)
            if 1 <= word_count(phrase) <= 3:
                self.add(
                    unit, m.start(), "punctuation", "quoted phrase (scare quotes?) [core]", INFO,
                    m.group(0), "fine for a real quotation or UI label",
                )

    def rhythm_runs(self, unit, sents):
        lengths = [word_count(s) for _, s in sents]
        run = 0
        for i, n in enumerate(lengths):
            run = run + 1 if n <= 5 else 0
            if run == 3:
                self.add(
                    unit, sents[i - 2][0], "rhythm", "staccato run", self.pick(REFLEX, INFO),
                    " ".join(s for _, s in sents[i - 2:i + 1])[:120],
                    "3+ fragments in a row; join the ones that belong together",
                )

        openers = [(WORD.findall(s) or [""])[0].lower() for _, s in sents]
        for i in range(2, len(openers)):
            if (
                openers[i]
                and openers[i] == openers[i - 1] == openers[i - 2]
                and (i == 2 or openers[i - 3] != openers[i])
            ):
                self.add(
                    unit, sents[i - 2][0], "rhythm", "same opener x3", self.pick(FINISH, INFO),
                    f"three sentences open with '{openers[i]}'",
                    "vary it, unless the repetition is deliberate",
                )

    def headings_and_lists(self, units):
        run = []
        for unit in units + [Unit("end", "", [(0, 0)])]:
            if unit.kind == "list" and unit.inline_header:
                run.append(unit)
                continue
            if len(run) >= 3:
                self.add(
                    run[0], 0, "format", "inline-header list", self.pick(REFLEX, INFO),
                    f"{len(run)} bullets open with a bold label",
                    "fine for reference lists; in prose, write sentences",
                )
            run = []

        for unit in units:
            if unit.kind == "heading" and EMOJI.search(unit.text):
                self.add(
                    unit, 0, "format", "emoji in heading [core]", REFLEX, unit.text,
                    "drop the emoji",
                )
            if unit.kind == "list" and EMOJI.match(unit.text):
                self.add(
                    unit, 0, "format", "emoji as bullet [core]", FINISH, unit.text[:60],
                    "drop the emoji",
                )

    def dashes(self, units):
        counts = Counter()
        weight = INFO if self.profile == "notes" else FLOOR
        for unit in units:
            text = unit.text
            for m in re.finditer(r"—|―", text):
                counts["em"] += 1
                self.add(
                    unit, m.start(), "punctuation", "em dash [core]", weight,
                    clip(text, m.start(), m.end(), 25), "use a comma, a period or parentheses",
                )
            for m in re.finditer(r"–", text):
                before, after = text[:m.start()].rstrip()[-1:], text[m.end():].lstrip()[:1]
                if before.isdigit() and after.isdigit():
                    continue
                counts["en"] += 1
                self.add(
                    unit, m.start(), "punctuation", "en dash as a dash [core]", weight,
                    clip(text, m.start(), m.end(), 25), "use a comma, a period or parentheses",
                )
            for m in re.finditer(r"(?<=\w) ?--(?=[ \w])", text):
                counts["double hyphen"] += 1
                self.add(
                    unit, m.start(), "punctuation", "double hyphen as a dash [core]", weight,
                    clip(text, m.start(), m.end(), 25), "use a comma, a period or parentheses",
                )
            for m in re.finditer(r"(?<=[a-z,]) - (?=[a-z])", text):
                counts["spaced hyphen"] += 1
                self.add(
                    unit, m.start(), "punctuation", "spaced hyphen as a dash",
                    self.pick(FINISH, INFO), clip(text, m.start(), m.end(), 25),
                    "fine as a title separator; otherwise use a comma or period",
                )
        return counts


def rhythm_stats(lengths):
    if not lengths:
        return {}
    mean = statistics.fmean(lengths)
    stdev = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0
    return {
        "sentences": len(lengths),
        "mean": round(mean, 1),
        "stdev": round(stdev, 1),
        "cv": round(stdev / mean, 2) if mean else 0.0,
        "shortest": min(lengths),
        "longest": max(lengths),
        "short_share": round(sum(n < 10 for n in lengths) / len(lengths), 2),
        "long_share": round(sum(n > 25 for n in lengths) / len(lengths), 2),
    }


def suppressions(text):
    """Map line numbers to the rule keywords a slop-ignore comment silences there.

    A comment alone on its line covers the block below it, up to the next blank line;
    a trailing comment covers its own line. No keywords, or "all", silences everything.
    """
    lines = text.split("\n")
    covered = {}
    for number, raw in enumerate(lines, start=1):
        for m in IGNORE.finditer(raw):
            keys = [k.strip().lower() for k in re.split(r"[,;]", m.group("rules")) if k.strip()]
            keys = keys if keys and keys != ["all"] else [""]
            span = [number]
            if not IGNORE.sub("", raw).strip():
                below = number
                while below < len(lines) and lines[below].strip():
                    below += 1
                    span.append(below)
            for line in span:
                covered.setdefault(line, []).extend(keys)
    return covered


def apply_suppressions(findings, covered):
    for f in findings:
        keys = covered.get(f.line, [])
        if any(key in f.rule.lower() for key in keys):
            f.rule += " (suppressed)"
            f.weight = INFO


def scan(path, text, fmt, profile):
    fmt = guess_format(path, text) if fmt == "auto" else fmt
    report = Report(path, fmt, profile)
    scanner = Scanner(profile)
    for number, raw in enumerate(mask_code(text, fmt).split("\n"), start=1):
        for regex, label in LEFTOVERS:
            for m in regex.finditer(raw):
                scanner.findings.append(
                    Finding(
                        number, "leftover", label, FLOOR, clip(raw, m.start(), m.end()),
                        "fill it in or delete it",
                    )
                )
    units = build_units(text, fmt)
    para_lengths, para_counts = [], []
    for unit in units:
        unit.quoted, unit.text = unit.text, mask_quotes(unit.text)
        sents = sentences(unit.text) if unit.kind != "heading" else [(0, unit.text)]
        scanner.lexical(unit)
        scanner.phrases(unit, sents)
        if unit.kind != "heading":
            scanner.structure(unit, sents)
        if unit.kind == "para":
            para_lengths += [word_count(s) for _, s in sents]
            para_counts.append(len(sents))
    scanner.headings_and_lists(units)
    dash_counts = scanner.dashes(units)

    report.words = sum(word_count(u.text) for u in units)
    report.sentences = len(para_lengths)
    report.rhythm = rhythm_stats(para_lengths)
    first_para = next((u for u in units if u.kind == "para"), None)
    r = report.rhythm
    if r and r["sentences"] >= 5 and r["mean"] > 10 and r["cv"] < 0.25:
        scanner.add(
            first_para, 0, "rhythm", "metronomic sentence lengths", REFLEX,
            f"CV {r['cv']} across {r['sentences']} sentences (mean {r['mean']} words)",
            "mix short sentences with long ones",
        )
    full = [n for n in para_counts if n >= 2]
    if len(full) >= 4 and statistics.fmean(full) >= 3 and max(full) - min(full) <= 1:
        scanner.add(
            first_para, 0, "rhythm", "uniform paragraphs", FINISH,
            f"{len(full)} paragraphs of {min(full)} to {max(full)} sentences",
            "let the content set each paragraph's length",
        )
    headings = sum(u.kind == "heading" for u in units)
    if headings > 3 and report.words < 300:
        scanner.add(
            units[0], 0, "format", "heading density", scanner.pick(FINISH, INFO),
            f"{headings} headings in {report.words} words", "merge the stubs",
        )

    per_100 = round(100 * sum(dash_counts.values()) / report.words, 2) if report.words else 0.0
    report.dashes = {
        "counts": dict(dash_counts), "per_100_words": per_100,
        "house_limit": 0 if profile in ("prose", "docs") else None,
    }
    apply_suppressions(scanner.findings, suppressions(text))
    report.findings = sorted(scanner.findings, key=lambda f: (f.line, -f.weight))
    report.score = sum(f.weight for f in report.findings)
    report.per_1000 = round(report.score / max(1.0, report.words / 1000), 1)
    has_floor = any(f.weight >= FLOOR for f in report.findings)
    report.band = next((name for limit, name in BANDS if report.per_1000 <= limit), "rewrite")
    if has_floor and report.band == "clean":
        report.band = "light edit"
    return report


def voice_stats(path, text, fmt):
    fmt = guess_format(path, text) if fmt == "auto" else fmt
    raw_words = WORD.findall(text)
    units = build_units(text, fmt)
    paras = [u for u in units if u.kind == "para"]
    sents = [s for u in paras for _, s in sentences(u.text)]
    lengths = [word_count(s) for s in sents]
    words = sum(word_count(u.text) for u in units) or 1
    prose = " ".join(u.text for u in units)
    lower = [w.lower() for w in WORD.findall(prose)]
    openers = Counter((WORD.findall(s) or [""])[0] for s in sents)
    per_100 = lambda n: round(100 * n / words, 2)
    return {
        "path": path,
        "words": words,
        "paragraphs": len(paras),
        "sentences_per_paragraph": (
            round(statistics.fmean([len(sentences(u.text)) for u in paras]), 1) if paras else 0
        ),
        "rhythm": rhythm_stats(lengths),
        "per_100_words": {
            "contractions": per_100(sum(bool(CONTRACTION.search(w)) for w in lower)),
            "first_person_singular": per_100(
                sum(w in ("i", "i'm", "i've", "i'll", "i'd", "me", "my", "mine") for w in lower)
            ),
            "second_person": per_100(
                sum(w in ("you", "your", "you're", "you'll", "you've", "yours") for w in lower)
            ),
            "parentheses": per_100(prose.count("(")),
            "exclamations": per_100(prose.count("!")),
            "questions": per_100(prose.count("?")),
            "semicolons": per_100(prose.count(";")),
            "em_dashes": per_100(prose.count("—")),
            "ellipses": per_100(prose.count("…") + prose.count("...")),
        },
        "emoticons": dict(
            Counter(re.findall(r"(?<!\w)(?::3|<3|:\)|:D|;\)|xD|XD|:P|uwu|owo|>_<)", text))
        ),
        "emoji": len(EMOJI.findall(text)),
        "italic_spans": len(
            re.findall(r"(?<![*\w])\*(?!\s|\*)[^*\n]+?\*(?!\*)|(?<!')''(?!')[^'\n]+''(?!')", text)
        ),
        "bold_spans": len(re.findall(r"\*\*[^*\n]+\*\*|'''[^'\n]+'''", text)),
        "top_openers": openers.most_common(12),
        "raw_word_count": len(raw_words),
    }


def print_report(report):
    r, d = report.rhythm, report.dashes
    print(f"{report.path}  ({report.format}, {report.profile} profile)")
    print(f"  {report.words} words, {report.sentences} prose sentences")
    print(f"  Score {report.score} ({report.per_1000} per 1,000 words): {report.band}")
    if r:
        print(
            f"  Rhythm: mean {r['mean']} words, stdev {r['stdev']}, CV {r['cv']}, "
            f"range {r['shortest']} to {r['longest']}"
        )
    counts = ", ".join(f"{n} {k}" for k, n in d["counts"].items()) or "none"
    limit = (
        d["house_limit"]
        if d["house_limit"] is not None
        else f"none in the {report.profile} profile"
    )
    print(f"  Dashes: {counts} ({d['per_100_words']} per 100 words; house limit {limit})")
    suppressed = sum("(suppressed)" in f.rule for f in report.findings)
    if suppressed:
        print(
            f"  Suppressed on the record: {suppressed} finding(s); "
            "each one needs its reason in the change summary"
        )
    if not report.findings:
        print("  No findings.")
    for f in report.findings:
        weight = f"+{f.weight}" if f.weight else "info"
        hint = f"  ({f.hint})" if f.hint else ""
        print(f"  L{f.line:<4} {weight:>4}  {f.category}/{f.rule}: {f.excerpt}{hint}")
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Deterministic slop scan (writing-style Gate 2).")
    parser.add_argument("paths", nargs="*", help="files to scan; standard input when omitted")
    parser.add_argument(
        "--profile",
        choices=PROFILES,
        default="prose",
        help=(
            "prose (default), docs (READMEs, wiki, release notes), notes (dashes allowed) or "
            "author (the user's own writing; their deliberate habits are info only)"
        ),
    )
    parser.add_argument(
        "--format", choices=("auto", "text", "markdown", "mediawiki"), default="auto"
    )
    parser.add_argument("--json", action="store_true", help="print JSON instead of a report")
    parser.add_argument(
        "--fail-over", type=float, metavar="N",
        help="exit 1 when any file scores more than N per 1,000 words",
    )
    parser.add_argument(
        "--stats", action="store_true", help="print voice measurements instead of findings"
    )
    args = parser.parse_args(argv)

    inputs = (
        [(p, Path(p).read_text(encoding="utf-8")) for p in args.paths]
        or [("<stdin>", sys.stdin.read())]
    )
    if args.stats:
        print(json.dumps([voice_stats(p, t, args.format) for p, t in inputs], indent=2))
        return 0
    reports = [scan(p, t, args.format, args.profile) for p, t in inputs]
    if args.json:
        print(json.dumps([asdict(r) for r in reports], indent=2))
    else:
        for report in reports:
            print_report(report)
    if args.fail_over is not None and any(r.per_1000 > args.fail_over for r in reports):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
