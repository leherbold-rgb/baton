#!/usr/bin/env python3
"""Render a recording of `baton try --fast` (asciicast v2, from record.py) as an animated SVG for the README.

    python3 docs/demo/render.py                  # try.cast -> try.svg
    python3 docs/demo/render.py --at 12          # a still of second 12, for checking by eye

Stdlib only, no JavaScript and no external fonts (GitHub shows README SVGs as <img>, where CSS animations run but
scripts and web fonts don't). Light or dark follows prefers-color-scheme. The output is the recording's text,
unchanged (long lines wrap at a space); only the pace is slowed so it can be read: the real run takes about 4 seconds, and lines that arrived
together still stream in together, with a pause after each burst.
"""
import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT, CW, LH = 14, 8.43, 19          # font size, monospace advance (0.602em), line height
ROWS = 24                            # visible terminal rows
PAD, BAR = 16, 34                    # inner padding, title bar height
TYPE = 1.4                           # seconds to type the command
STREAM = 0.11                        # seconds between lines that arrived in the same burst
END_HOLD = 5.0                       # pause on the last screen before looping

THEME = """
.bg{fill:#ffffff}.bar{fill:#f6f8fa}.edge{stroke:#d0d7de}.t{fill:#1f2328}.d{fill:#656d76}.g{fill:#1a7f37}
.y{fill:#9a6700}.b{fill:#0969da}.r{fill:#cf222e}.h{fill:#1f2328;font-weight:700}
@media (prefers-color-scheme:dark){
.bg{fill:#0d1117}.bar{fill:#161b22}.edge{stroke:#30363d}.t{fill:#e6edf3}.d{fill:#8b949e}.g{fill:#3fb950}
.y{fill:#d29922}.b{fill:#58a6ff}.r{fill:#ff7b72}.h{fill:#f0f6fc}}
"""


def read_cast(path):
    """[(seconds, line)] for every line the recording printed, timed by when its chunk arrived."""
    rows = path.read_text(encoding="utf-8").splitlines()
    head = json.loads(rows[0])
    out, buf = [], ""
    for row in rows[1:]:
        t, kind, data = json.loads(row)
        if kind != "o":
            continue
        buf += re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", data).replace("\r", "")
        *done, buf = buf.split("\n")
        out += [(t, line.rstrip()) for line in done]
    if buf.strip():
        out.append((t, buf.rstrip()))
    return head, out


def pace(lines):
    """When each line shows up in the animation: typing first, then bursts streamed at STREAM per line, with a
    pause after each burst that grows with how much it printed."""
    shown, t, prev, burst = [], 0.4, None, 0
    for i, (real, _) in enumerate(lines):
        if i == 0:
            shown.append(0.3)                  # the prompt, typed from 0.4s on
            t, prev = 0.4 + TYPE, real
            continue
        elif real - prev < 0.05:
            t += STREAM
            burst += 1
        else:
            t += max(real - prev, 0.6 + 0.07 * burst)
            burst = 0
        shown.append(round(t, 2))
        prev = real
    return shown


MARK = {"✓": "g", "!": "y", "✗": "r", "→": "b", "↺": "b"}


def spans(line, first):
    """[(text, class)] for one printed line."""
    if first:
        return [("$ ", "d"), (line[2:], "h")]
    m = re.match(r"^(\d/5)(  )(.*)$", line)
    if m:
        return [(m.group(1), "b"), (m.group(2), "t"), (m.group(3), "h")]
    m = re.match(r"^(\s*)(baton(?: try)? ▸)(.*)$", line)
    if m:
        return [(m.group(1), "t"), (m.group(2), "h"), (m.group(3), "t")]
    m = re.match(r"^(\s*)(\$ )(.*)$", line)
    if m:
        return [(m.group(1), "t"), (m.group(2), "d"), (m.group(3), "h")]
    m = re.match(r"^(\s*)(checked)(.*)$", line)
    if m:
        bad = "NO" in m.group(3).split() or "unexpected" in m.group(3)
        return [(m.group(1), "t"), (m.group(2), "r" if bad else "g"), (m.group(3), "t")]
    m = re.match(r"^(\s*)([✓!✗→↺])( .*)$", line)
    if m:
        return [(m.group(1), "t"), (m.group(2), MARK[m.group(2)]), (m.group(3), "t")]
    if re.match(r"^\s*(\(.*\)|they'd type .*|You'd type .*)$", line) or "──" in line:
        return [(line, "d")]
    if re.match(r"^\s*## ", line):
        return [(line, "h")]
    return [(line, "t")]


def wrap(parts, cols):
    """Cut a line's spans into rows of at most `cols` characters, at spaces where it can, continuing under the
    line's own indent (a plain terminal would cut mid-word, which reads badly at this size)."""
    text = "".join(s for s, _ in parts)
    if len(text) <= cols:
        return [parts]
    cls = [c for s, c in parts for _ in s]               # the class of every character
    indent = len(text) - len(text.lstrip()) + 2
    rows, start = [], 0
    while start < len(text):
        room = cols - (indent if rows else 0)
        end = start + room
        if end < len(text):
            cut = text.rfind(" ", start + 1, end + 1)
            end = cut + 1 if cut > start else end
        row, i = ([(" " * indent, "t")] if rows else []), start
        while i < min(end, len(text)):
            j = i
            while j < min(end, len(text)) and cls[j] == cls[i]:
                j += 1
            row.append((text[i:j], cls[i]))
            i = j
        rows.append(row)
        start = end
    return rows


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(cast, at=None):
    head, lines = read_cast(cast)
    cols = head["width"]
    times = pace(lines)
    real = lines[-1][0]
    rows = []                                  # (reveal time, spans)
    for i, ((_, line), t) in enumerate(zip(lines, times)):
        for r in wrap(spans(line, i == 0), cols):
            rows.append((t, r))
    total = times[-1] + END_HOLD
    pct = lambda s: "%.2f%%" % (100.0 * s / total)
    w = round(2 * PAD + cols * CW)
    h = BAR + 10 + ROWS * LH + 6 + 12
    css, body = [], []

    # Lines: one group per reveal time, fading in at that moment and out at the loop's end.
    groups = {}
    for i, (t, r) in enumerate(rows):
        groups.setdefault(t, []).append((i, r))
    for k, (t, members) in enumerate(sorted(groups.items())):
        css.append("@keyframes a%d{0%%,%s{opacity:0}%s,97%%{opacity:1}99%%,100%%{opacity:0}}.a%d{animation:a%d %.2fs "
                   "linear infinite}" % (k, pct(t), pct(t + 0.12), k, k, total))
        body.append('<g class="a%d">' % k)
        for i, r in members:
            y = FONT + 2 + i * LH
            tsp = "".join('<tspan class="%s">%s</tspan>' % (c, esc(s)) for s, c in r if s)
            body.append('<text y="%d">%s</text>' % (y, tsp))
        body.append("</g>")

    # Scrolling: once the screen is full, each new row moves everything up, quickly.
    stops, prev = ["0%{transform:translateY(0)}"], 0
    for i, (t, _) in enumerate(rows):
        off = max(0, i + 1 - ROWS) * LH
        if off != prev:
            stops.append("%s{transform:translateY(-%dpx)}%s{transform:translateY(-%dpx)}" % (
                pct(t), prev, pct(t + 0.1), off))
            prev = off
    stops.append("99%%{transform:translateY(-%dpx)}100%%{transform:translateY(0)}" % prev)
    css.append("@keyframes scroll{%s}.scroll{animation:scroll %.2fs linear infinite}" % ("".join(stops), total))

    # The command is typed: a cover in the background colour steps off it, one character at a time.
    cmd_len = len(lines[0][1]) - 2
    css.append("@keyframes type{0%%,%s{transform:translateX(0)}%s,100%%{transform:translateX(%.1fpx)}}"
               ".type{animation:type %.2fs steps(%d,end) infinite;animation-timing-function:linear}" % (
                   pct(0.4), pct(0.4 + TYPE), cmd_len * CW, total, cmd_len))
    css.append("@keyframes type1{0%%,%s{opacity:1}%s,100%%{opacity:0}}.type1{animation:type1 %.2fs linear infinite}"
               % (pct(0.4 + TYPE), pct(0.4 + TYPE + 0.01), total))

    if at is not None:      # a still: every animation frozen at second `at`
        css.append("*{animation-play-state:paused!important;animation-delay:-%.2fs!important}" % at)

    title = "baton try --fast   (a real run, %.0f seconds, slowed down to read)" % real
    x0 = PAD
    first_y = FONT + 2
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
        'aria-label="Recording of baton try: a handoff to a pretend teammate and back, in a sandbox">' % (w, h, w, h),
        "<title>baton try --fast: push, inbox, pickup, hand-back, all in a throwaway sandbox</title>",
        "<style>%s\ntext{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;"
        "font-size:%dpx;white-space:pre}\n%s</style>" % (THEME, FONT, "\n".join(css)),
        '<rect class="bg edge" x="0.5" y="0.5" width="%d" height="%d" rx="8"/>' % (w - 1, h - 1),
        '<path class="bar" d="M8.5 0.5h%dq8 0 8 8v%dh-%dv-%dq0-8 8-8z"/>' % (w - 17, BAR - 8, w - 1, BAR - 8),
        '<path class="edge" d="M0.5 %d.5h%d"/>' % (BAR, w - 1),
        '<circle cx="20" cy="%d" r="6" fill="#ff5f57"/><circle cx="40" cy="%d" r="6" fill="#febc2e"/>'
        '<circle cx="60" cy="%d" r="6" fill="#28c840"/>' % ((BAR // 2,) * 3),
        '<text class="d" x="%d" y="%d" text-anchor="middle" style="font-size:12px">%s</text>' % (
            w // 2, BAR // 2 + 4, esc(title)),
        '<svg x="%d" y="%d" width="%d" height="%d"><g class="scroll">' % (
            x0, BAR + 10, w - 2 * PAD, ROWS * LH + 6),
    ]
    svg += [b.replace("<text ", '<text x="0" ', 1) for b in body]
    svg.append("</g>")
    # cover for typing (sits over the command on row 0), and a cursor while typing
    svg.append('<g class="type1"><rect class="bg type" x="%.1f" y="%d" width="%.1f" height="%d"/></g>' % (
        2 * CW, first_y - FONT, cmd_len * CW + CW, LH))
    svg.append("</svg></svg>")
    return "\n".join(svg) + "\n", total, real


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cast", nargs="?", default=str(HERE / "try.cast"))
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--at", type=float, default=None, help="write a still of this second instead")
    a = ap.parse_args()
    out = Path(a.out or (HERE / ("try.svg" if a.at is None else "still-%g.svg" % a.at)))
    svg, total, real = render(Path(a.cast), a.at)
    out.write_text(svg, encoding="utf-8")
    print("wrote %s: %.1f KB, loops every %.1fs (real run %.1fs)" % (out, len(svg.encode()) / 1024.0, total, real))


if __name__ == "__main__":
    main()
