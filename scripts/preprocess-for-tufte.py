#!/usr/bin/env python3
"""Preprocess markdown for Tufte-book PDF conversion via pdflatex.

- Ensure blank lines before ATX headers (pandoc requirement)
- Replace emoji with text equivalents (pdflatex can't render them)
- Strip standalone URLs (not useful in print)
- Strip variation selectors
"""

import re
import sys

EMOJI_MAP = {
    '\u26A0\uFE0F': '[!]',     # ⚠️
    '\u26A0': '[!]',            # ⚠
    '\U0001F4A1': '[*]',        # 💡
    '\u2192': '->',             # →
    '\u2713': '[v]',            # ✓
    '\u2714': '[v]',            # ✔
    '\u2716': '[x]',            # ✖
    '\u2718': '[x]',            # ✘
    '\U0001F527': '[wrench]',   # 🔧
    '\U0001F4CB': '[clipboard]',# 📋
    '\U0001F6E0\uFE0F': '[tools]', # 🛠️
    '\U0001F6E0': '[tools]',    # 🛠
    '\u2705': '[ok]',           # ✅
    '\u270D': '[note]',         # ✍
    '\u26A1': '[!]',            # ⚡
    '\u2610': '[ ]',            # ☐
    '\U0001F534': '(red)',      # 🔴
    '\U0001F7E1': '(yellow)',   # 🟡
    '\U0001F7E2': '(green)',    # 🟢
    '\U0001F9E0': '[brain]',    # 🧠
    '\U0001F4E6': '[box]',      # 📦
    '\U0001F4DD': '[memo]',     # 📝
    '\U0001F680': '[rocket]',   # 🚀
    '\U0001F50D': '[search]',   # 🔍
    '\U0001F4AC': '[chat]',     # 💬
    '\u2728': '[*]',            # ✨
    '\U0001F4A5': '[!]',        # 💥
    '\U0001F44D': '[+1]',       # 👍
    '\U0001F44E': '[-1]',       # 👎
}


def process(text):
    lines = text.split('\n')
    out = []

    for line in lines:
        stripped = line.strip()

        # Strip standalone URLs (not useful in PDF)
        if re.match(r'^https?://\S+$', stripped):
            out.append('')
            continue

        # Replace emoji with text equivalents for pdflatex
        for emoji, replacement in EMOJI_MAP.items():
            line = line.replace(emoji, replacement)

        # Strip any remaining variation selectors
        line = line.replace('\uFE0F', '')
        line = line.replace('\uFE0E', '')

        # Strip any remaining high Unicode that pdflatex can't handle
        # (keeps Latin-1, extended Latin, common punctuation)
        cleaned = []
        for ch in line:
            cp = ord(ch)
            if cp < 0x2000 or (0x2010 <= cp <= 0x206F) or (0x2200 <= cp <= 0x22FF):
                # Basic multilingual, general punctuation, math operators
                cleaned.append(ch)
            elif cp >= 0x10000:
                # Supplementary plane (emoji etc) - replace with [?]
                cleaned.append('[?]')
            else:
                cleaned.append(ch)
        line = ''.join(cleaned)

        # Ensure blank line before ATX headers (pandoc requires it)
        if re.match(r'^#{1,6}\s', line) and out and out[-1].strip() != '':
            out.append('')

        out.append(line)

    return '\n'.join(out)


def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <input.md> <output.md>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], 'r') as f:
        text = f.read()

    result = process(text)

    with open(sys.argv[2], 'w') as f:
        f.write(result)

    print(f"Preprocessed: {sys.argv[1]} -> {sys.argv[2]}")


if __name__ == '__main__':
    main()
