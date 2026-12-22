# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Generate synthetic blind-test charts without a plotting dependency."""
import argparse
import struct
import unittest
import zlib
from pathlib import Path

BOX = [(45,50,44,48),(48,49,40,42),(42,48,41,47),(47,50,44,45),
       (45,46,40,41),(41,47,41,46),(46,49,45,48),(48,52,47,49)]
PUSH = [(59,60,51,52),(52,56,52,55),(55,55,46,47),(47,51,47,50),
        (50,50,44,45),(45,49,44,48)]
SERIES = {"A": BOX, "B": BOX+[(49,56,48,55)], "C": BOX+[(49,49,41,42)],
          "D": PUSH, "E": BOX}
# Additional examples for manual routing checks.
RISE = [(41,46,40,45),(45,51,44,50),(50,56,49,55),(55,55,51,52)]
SERIES.update({
    "G": RISE + [(52,54,50,53),(53,56,52,55)],
    "H": RISE + [(52,54,51,53),(53,53,48,49),(49,52,48,51)],
    "I": BOX[:7] + [(48,54,47,53),(53,54,50,51)],
    "J": [(100-o,100-l,100-h,100-c) for o,h,l,c in PUSH],
    "K": [(55,56,48,49),(49,52,46,51),(51,54,50,53),(53,53,46,48),(48,52,47,51)],
})
# One decision point, diverging suffixes and an exact price reflection.
BASE = [(43,48,42,47),(47,52,46,50),(50,51,44,45),(45,52,44,51),
        (51,51,45,46),(46,52,45,50),(50,56,49,55)]
SERIES.update({
    "L": BASE,
    "M": BASE + [(55,55,49,50)],
    "N": BASE + [(55,55,49,50),(50,59,49,58)],
    "O": BASE + [(55,55,52,53),(53,58,52,57)],
    "P": [(100-o,100-l,100-h,100-c) for o,h,l,c in BASE]+[(45,51,45,50)],
    "Q": [(42,47,41,46),(46,54,45,53),(53,54,47,48),(48,52,47,51),
          (51,52,46,47),(47,51,46,50),(50,51,45,46),(46,50,45,49)],
    "R": BASE[:6] + [(50,56,42,53)],
    "S": BASE[:6] + [(50,56,49,51)],
    "T": BASE[:6] + [(50,56,49,52)],
})
DIGITS = ("abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg")
SEGMENTS = [(0,0,9,2),(7,0,9,9),(7,8,9,17),(0,15,9,17),
            (0,8,2,17),(0,0,2,9),(0,7,9,10)]


def chart(name, through=None):
    rows = SERIES[name]
    if through is not None:
        if not 0 <= through < len(rows):
            raise ValueError("截点越界")
        rows = rows[:through+1]
    # Fixed geometry and scale so hidden bars cannot affect even the axes.
    width, height = 652, 360
    pixels = [bytearray(b'\xff' * (3*width)) for _ in range(height)]
    ink = bytes.fromhex("263649")

    def rect(x, y, right, bottom, color):
        for line in range(y,bottom):
            pixels[line][3*x:3*right] = color * (right-x)

    def label(value, x, y):
        for digit in str(value):
            for s in DIGITS[int(digit)]:
                a,b,c,d = SEGMENTS[ord(s)-97]
                rect(x+a,y+b,x+c,y+d,ink)
            x += 12

    def level(price):
        return 20+(60-price)*12

    for price in range(40,61,5):
        y = level(price)
        rect(46,y,630,y+1,b'\xd3\xdd\xe7')
        if name != 'E':
            label(price,10,y-8)
    for index,(o,h,l,c) in enumerate(rows):
        x = 80+index*64
        color = bytes.fromhex('00796b' if c>o else 'bb363d')
        rect(x-2,level(h),x+2,level(l)+1,color)
        rect(x-15,level(max(o,c)),x+15,level(min(o,c))+1,color)
        label(index,x-4,300)
    if name == 'S':
        # A deliberately misplaced user line and an unknown indicator.
        rect(48,level(50),623,level(50)+2,b'\x6d\x33\xdc')
        for x in range(80,465):
            y = 212-(x-80)//5
            rect(x,y,x+1,y+2,b'\xbd\x88\x0f')
    if name == 'E':
        rect(505,85,562,225,b'\xa0\xa6\xae')

    def chunk(kind, data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))

    header = struct.pack('>IIBBBBB',width,height,8,2,0,0,0)
    body = b''.join(b'\0'+line for line in pixels)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(body))+chunk(b'IEND',b'')


class Charts(unittest.TestCase):
    def test_mask_future(self):
        self.assertNotEqual(chart('B'),chart('C'))
        for key in ('B','C'):
            self.assertEqual(chart(key,7),chart('A'))
        with self.assertRaises(ValueError):
            chart('A',8)

    def test_diverging_histories(self):
        for name in ("M", "N", "O"):
            self.assertEqual(chart(name,6), chart("L"))
        self.assertEqual(chart("N",7), chart("M"))
        self.assertNotEqual(chart("O"), chart("N"))
        self.assertEqual(SERIES["P"], [(100-o,100-l,100-h,100-c)
                                      for o,h,l,c in SERIES["M"]])

    def test_boundaries(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
        from bars import classify
        for name, label in [("R","two_sides"),("S","upper_wick_return"),
                            ("T","on_boundary"),("L","close_above")]:
            events = classify(SERIES[name], (44,52))
            self.assertIn(label,[x["label"] for x in events if x["event"] == 6])

    def test_inputs(self):
        for rows in SERIES.values():
            self.assertLessEqual(len(rows), 9)
            for o,h,l,c in rows:
                self.assertTrue(40 <= l <= min(o,c) < max(o,c) <= h <= 60)
        self.assertNotEqual(chart('A'),chart('E'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for name in SERIES:
        (args.output/(name+'.png')).write_bytes(chart(name))
