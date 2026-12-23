#!/usr/bin/env python3
"""
wiki_flavor.py -- the renderer's one platform seam. Item #271.

The renderer never read the wiki system from config: page naming and every
cross-page link were written for Gollum, the GitHub wiki engine. Roughly forty
wikilink sites and five naming helpers assumed its conventions, so porting to
any other platform meant editing all of them.

The seam is deliberately two things, and only two:

    link(page, text=None) -> the platform's cross-page link syntax
    sanitize(name)        -> what the platform allows in a page name

A second platform is a new class in FLAVORS, not a rewrite.

The design point that keeps it small: `[[Page]]` is treated as the renderer's
CANONICAL link notation, not as Gollum output. Every prose string in
ia_render.py keeps writing `[[Index-Releases]]` -- readable, greppable,
unchanged -- and render_links() translates the whole page once at the output
boundary. So a second platform implements one method instead of editing forty
call sites, and Gollum stays byte-identical because for Gollum the
translation is the identity.

The ticket that asked for this set its own limit: doing the seam without a
second consumer is only worth it if it stays small, and if it grows past a
naming/link interface, stop and wait for a real second platform. So there is
no page-layout hook, no frontmatter hook, no directory-structure hook, and no
`filename()` -- those would be guesses about a platform nobody has asked for.
Only ONE flavor ships, because only one platform has a user
(`wiki.system: github-wiki`).
"""
import os
import re

CONFIG = ".work/config.yml"

# Gollum's own syntax, reused as the canonical notation: [[Page]] or the
# piped [[Display|Page]] -- display FIRST, which is the order that bites
# people, and the reason translation lives in one place.
CANONICAL_LINK = re.compile(r"\[\[([^\[\]|]+?)(?:\|([^\[\]|]+?))?\]\]")


class Gollum:
    """GitHub wiki. Flat namespace, `[[Page]]` links, spaces become dashes."""

    name = "github-wiki"

    def link(self, page, text=None):
        return "[[%s|%s]]" % (text, page) if text else "[[%s]]" % page

    def sanitize(self, name):
        # Gollum maps spaces to dashes in URLs; writing the dash keeps a page
        # name and its published URL identical.
        return name.replace(" ", "-")


FLAVORS = {f.name: f for f in (Gollum,)}
DEFAULT = Gollum.name


def render_links(text, flavor):
    """Translate canonical [[...]] notation in `text` into `flavor` syntax."""
    def one(m):
        first, second = m.group(1), m.group(2)
        # [[Page]] -> page only; [[Display|Page]] -> display first (Gollum).
        return flavor.link(second, first) if second else flavor.link(first)
    return CANONICAL_LINK.sub(one, text)


def configured_system(path=CONFIG):
    """`wiki.system` from .work/config.yml, or None.

    A targeted read rather than a YAML dependency: this needs one value from
    one known block, and the installer already reads config.yml the same way
    with awk. Anything malformed reads as "not configured", which falls back
    to the default rather than failing a render.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None
    in_wiki = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line[0].isspace():
            in_wiki = line.strip().startswith("wiki:")
            continue
        if in_wiki:
            m = re.match(r"\s+system:\s*(\S+)", line)
            if m:
                return m.group(1).strip("\"'")
    return None


class ConfigError(ValueError):
    """`wiki.hand_written` is there, or may be, and cannot be read."""


_QUOTED = r""""(?:[^"\\]|\\.)*"|'(?:[^']|'')*'"""
# A quote opens a string only at the start of a value, so the one in "Rick's"
# does not. A # starts a comment only after a space or at the line's start.
_COMMENT = re.compile(r"(?<![^\s\[{,:])(%s)|(?:^|(?<=\s))#.*" % _QUOTED)
_FLOW = re.compile(r"\s*(%s|[\[\]{},]|:(?=[\s,\[\]{}\"']|$)"
                   r"|(?:[^,\[\]{}:]|:(?=[^\s,\[\]{}]))+)" % _QUOTED)
_PLAIN_KEY = re.compile(r"[\w./][\w./@+#:-]*")


def _unquote(token):
    """One YAML scalar as text. Escapes are refused, not guessed at."""
    if re.fullmatch(_QUOTED, token) and "\n" not in token:
        if token[0] == "'":
            return token[1:-1].replace("''", "'")
        if "\\" not in token:
            return token[1:-1]
    elif _PLAIN_KEY.fullmatch(token) and not token.endswith(":"):
        return token
    raise ConfigError("cannot read %r; put a page's key in single quotes"
                      % token)


def _flow(text):
    """A YAML value in brackets or braces, as lists and dicts of raw tokens."""
    tokens = [t.strip() for t in _FLOW.findall(text) if t.strip()]
    tokens.reverse()

    def take(*wanted):
        if not tokens or (wanted and tokens[-1] not in wanted):
            raise ConfigError("the brackets or commas do not match")
        return tokens.pop()

    def value():
        token = take()
        if token == "[":
            out = []
            while tokens and tokens[-1] != "]":
                out.append(value())
                if tokens and tokens[-1] != "]":
                    take(",")
            take("]")
            return out
        if token == "{":
            out = {}
            while tokens and tokens[-1] != "}":
                name = take().strip("\"'")
                if name in out:
                    raise ConfigError("%s is there twice" % name)
                out[name] = ""
                if tokens and tokens[-1] == ":":
                    take(":")
                    if tokens and tokens[-1] not in (",", "}"):
                        out[name] = value()
                if tokens and tokens[-1] != "}":
                    take(",")
            take("}")
            return out
        if token in ("]", "}", ",", ":"):
            raise ConfigError("the brackets or commas do not match")
        return token

    result = value()
    if tokens:
        raise ConfigError("there is text after the closing bracket")
    return result


def _page_keys(value):
    """The page keys in the value of `hand_written`: text, or what _flow gave."""
    if isinstance(value, str):
        value = value.strip()
        if value in ("", "~", "null"):
            return []
        if value[0] == "[":
            value = _flow(value)
        elif re.match(r"-(\s|$)", value):
            value = [re.sub(r"^\s*-(\s+|$)", "", line)
                     if re.match(r"\s*-(\s|$)", line) else "\n" + line
                     for line in value.splitlines()]
        else:
            value = [value]
    if not isinstance(value, list):
        raise ConfigError("it is not a list of page keys")
    if not all(isinstance(key, str) for key in value):
        raise ConfigError("it holds a list or a block inside the list")
    return [_unquote(key.rstrip()) for key in value]


def _indent(line):
    return len(line) - len(line.lstrip())


def _field(name, line):
    """The text after `name:` when `line` sets that key, else None."""
    m = re.match(r"\s*([\"']?)%s\1\s*:(?:\s+(.*)|$)" % name, line)
    return (m.group(2) or "") if m else None


def _blocks(name, lines, indent):
    """Every value of the key `name` at `indent`: its own line's text, then
    the lines below that belong to it."""
    found, current = [], None
    for line in lines:
        if _indent(line) == indent and not re.match(r"\s*(-(\s|$)|[\]}])", line):
            rest = _field(name, line)
            current = None if rest is None else [rest]
            if current:
                found.append(current)
        elif current:
            current.append(line)
    if len(found) > 1:
        raise ConfigError("%s is there twice" % name)
    return found[0] if found else None


def hand_written_pages(path=CONFIG):
    """`wiki.hand_written` from .work/config.yml: the wiki keys of the pages
    that people write on the wiki itself.

    Reads one key, a list in either YAML form, and a wiki block in braces.
    No file and no setting mean []. Everything else raises ConfigError: a
    page that is dropped here without a word gets overwritten on the wiki.
    """
    if not os.path.lexists(path):
        return []
    try:
        with open(path, encoding="utf-8-sig") as fh:
            lines = [_COMMENT.sub(lambda m: m.group(1) or "", raw).rstrip()
                     for raw in fh]
    except (OSError, UnicodeDecodeError) as e:
        raise ConfigError("cannot read the file: %s" % e) from e
    lines = [line for line in lines
             if line and not re.match(r"---$|%", line)]
    if any("hand_written" in line for line in lines) and (
            lines[0][0].isspace()
            or any(re.match(r"[{?]|---\s", line) for line in lines)):
        raise ConfigError("the file is not a list of plain top-level keys")
    wiki = _blocks("wiki", lines, 0)
    if wiki is None:
        return []
    text = "\n".join(wiki).strip()
    if text[:1] == "{":
        block = _flow(text)
        if "hand_written" not in block and re.search("hand_written|<<", text):
            raise ConfigError("hand_written is not a key of the wiki block")
        return _page_keys(block.get("hand_written", ""))
    if wiki[0]:
        if wiki[0][0] in "&*!" or any("hand_written" in line for line in wiki):
            raise ConfigError("the wiki block is not a plain block")
        return []
    children = wiki[1:]
    if not children:
        return []
    indent = _indent(children[0])
    value = _blocks("hand_written", children, indent)
    if value is not None:
        return _page_keys("\n".join(value))
    if any(re.match(r"\W*hand_written\b|\s*<<", line) for line in children):
        raise ConfigError("hand_written is not a plain key of the wiki block")
    return []


def get(system=None, path=CONFIG):
    """The flavor to render with.

    An unknown system is NOT an error: the config legitimately carries
    `other` and `none`, and a repo naming a platform nobody has implemented
    should still render its docs in the one format that exists rather than
    refusing to build.
    """
    system = (system or os.environ.get("WORKLOG_WIKI_SYSTEM")
              or configured_system(path) or DEFAULT)
    return FLAVORS.get(system, FLAVORS[DEFAULT])()
