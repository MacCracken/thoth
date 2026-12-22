"""glyphs — find text in a picture of thoth's window (stdlib only).

The window draws an 8x16 font at any pixel, so its text is not on a grid: `Frame.find("Enter: send")` looks for the string's own
ink, one colour at a time, in the font the window draws from (src/vendor/kashi.cyr). Used by setu-drive.py and agnos-gui.py.
"""
import array
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pngtool                                                  # noqa: E402

FONT = {}


def font():
    if FONT: return FONT
    src = open(os.path.join(HERE, "..", "..", "src", "vendor", "kashi.cyr"), encoding="utf-8").read()
    for m in re.finditer(r"^    kashi_fset16\((0x[0-9A-F]+), (0x[0-9A-F]+), (0x[0-9A-F]+)\);", src, re.M):
        cell, hi, lo = (int(x, 16) for x in m.groups())
        if cell < 0x7F: FONT[chr(cell)] = hi.to_bytes(8, "big") + lo.to_bytes(8, "big")
    if len(FONT) < 90: raise SystemExit("the font did not parse: nothing can be read")
    return FONT


class Frame:
    def __init__(self, w, h, px):
        """px: w*h colours, 0xRRGGBB."""
        self.w, self.h, self.px = w, h, px
        self._plane = None

    @classmethod
    def bgrx(cls, w, h, raw):
        a = array.array("I")
        a.frombytes(raw[:w * h * 4])
        return cls(w, h, [p & 0xFFFFFF for p in a])

    @classmethod
    def ppm(cls, raw):
        head = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", raw)
        w, h = int(head.group(1)), int(head.group(2))
        d = raw[head.end():]
        return cls(w, h, [r << 16 | g << 8 | b for r, g, b in zip(d[0::3], d[1::3], d[2::3])])

    def pixel(self, x, y): return self.px[y * self.w + x]

    def _planes(self):
        if self._plane is None:
            count = {}
            for p in self.px: count[p] = count.get(p, 0) + 1
            top = sorted((c for c in count if count[c] >= 6), key=lambda c: count[c])[-254:]
            idx = {c: i for i, c in enumerate(top)}
            self._plane = bytes(map(lambda p: idx.get(p, 255), self.px))
            self._colours = top
        return self._plane

    def find(self, text):
        """The (x, y) of the first place `text` is drawn in one colour, or None."""
        f = font()
        rows = [bytes((f[ch][r] >> (7 - b)) & 1 for ch in text for b in range(8)) for r in range(16)]
        n = len(text) * 8
        key = max(range(16), key=lambda r: sum(rows[r]))
        plane = self._planes()
        for i in range(len(self._colours)):
            mask = plane.translate(bytes(1 if k == i else 0 for k in range(256)))
            at = mask.find(rows[key])
            while at >= 0:
                x, y = at % self.w, at // self.w - key
                if x + n <= self.w and y >= 0 and y + 16 <= self.h:
                    if all(mask[(y + r) * self.w + x:(y + r) * self.w + x + n] == rows[r] for r in range(16)): return x, y
                at = mask.find(rows[key], at + 1)
        return None

    def png(self, path):
        rows = []
        for y in range(self.h):
            row = bytearray()
            for p in self.px[y * self.w:(y + 1) * self.w]: row += p.to_bytes(3, "big")
            rows.append(bytes(row))
        pngtool.write_png(path, self.w, self.h, rows)
