"""Render a Momir token slip as a 1-bit image, 384 dots wide.

Layout (top to bottom): name + mana cost, dithered art, type line, rules text,
P/T, back face for transform/flip cards, then the footer: the card's original
set and rarity, and the artist / copyright credit that Scryfall asks for
whenever art crops are shown.

Slips are a fixed 88 mm (704 dots at 8 dots/mm), the long edge of a real card,
so they stack and shuffle evenly. If a card does not fit, the layout reflows:
drop reminder text first, then shrink text, then drop the art. Rules text is
never cut; a card that still does not fit simply prints longer.
"""

from __future__ import annotations

import getpass
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from .art import PRINT_WIDTH
from .paths import ART_DIR, FONTS_DIR
from .pool import first_printed_text
from .status import mdns_name

W = PRINT_WIDTH
SLIP_ROWS = 704          # 88 mm at 203 dpi
MARGIN = 6
GAP = 6
INK, PAPER = 0, 255

FONT_CANDIDATES = {
    False: [
        FONTS_DIR / "regular.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),           # Raspberry Pi OS
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),             # macOS
        Path("C:/Windows/Fonts/arial.ttf"),
    ],
    True: [
        FONTS_DIR / "bold.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
    ],
}


@lru_cache(maxsize=None)
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES[bold]:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)  # Pillow >= 10.1 bundles a scalable font


# --------------------------------------------------------------------------- rich text

SYMBOL_RE = re.compile(r"\{([^}]+)\}")
# Reminder text is parenthesised words. Parentheses with no letters in them are
# real content, e.g. Loopy Lobster's "Stage 1 — (1/4)" stats, and are kept.
REMINDER_RE = re.compile(r"\s*\((?=[^()]*[A-Za-z])[^()]*\)")


def _pieces(chunk: str) -> List[Tuple[str, str]]:
    """Split a whitespace-free chunk into ('sym', 'W') and ('txt', '...') pieces."""
    out, pos = [], 0
    for m in SYMBOL_RE.finditer(chunk):
        if m.start() > pos:
            out.append(("txt", chunk[pos:m.start()]))
        out.append(("sym", m.group(1)))
        pos = m.end()
    if pos < len(chunk):
        out.append(("txt", chunk[pos:]))
    return out


def _sym_size(f: ImageFont.FreeTypeFont) -> int:
    return max(10, round(f.size * 0.92))


def _piece_width(kind: str, text: str, f) -> int:
    if kind == "sym":
        return _sym_size(f) + 1
    return round(f.getlength(text))


def _draw_symbol(draw: ImageDraw.ImageDraw, x: int, y: int, label: str, f) -> None:
    d = _sym_size(f)
    ascent, _ = f.getmetrics()
    top = y + max(0, ascent - d) + round(d * 0.08)
    draw.ellipse((x, top, x + d - 1, top + d - 1), fill=INK)
    if label.endswith("/P"):                       # Phyrexian mana: {G/P} -> GΦ, {C/P} -> CΦ
        label = label[:-2].replace("/", "") + "Φ"
    label = label.replace("/", "")[:3] if len(label) > 2 else label
    size = round(d * (0.72 if len(label) == 1 else 0.5 if len(label) == 2 else 0.38))
    sf = font(max(6, size), True)
    draw.text((x + d / 2, top + d / 2), label, font=sf, fill=PAPER, anchor="mm")


def wrap(text: str, f, width: int) -> List[List[Tuple[str, str]]]:
    """Greedy word wrap. Returns lines; each line is a list of pieces incl. spaces."""
    lines: List[List[Tuple[str, str]]] = []
    space = f.getlength(" ")
    for para in text.split("\n"):
        line: List[Tuple[str, str]] = []
        lw = 0.0
        for chunk in para.split():
            pcs = _pieces(chunk)
            cw = sum(_piece_width(k, t, f) for k, t in pcs)
            if line and lw + space + cw > width:
                lines.append(line)
                line, lw = [], 0.0
            if line:
                line.append(("txt", " "))
                lw += space
            line.extend(pcs)
            lw += cw
        lines.append(line)
    return lines


def _draw_lines(draw, lines, f, x0: int, y: int, line_h: int, align: str = "left", width: int = W - 2 * MARGIN) -> None:
    for line in lines:
        lw = sum(_piece_width(k, t, f) for k, t in line)
        x = x0 + (width - lw if align == "right" else (width - lw) // 2 if align == "center" else 0)
        for kind, t in line:
            if kind == "sym":
                _draw_symbol(draw, round(x), y, t, f)
            else:
                draw.text((x, y), t, font=f, fill=INK)
            x += _piece_width(kind, t, f)
        y += line_h


# --------------------------------------------------------------------------- blocks

Block = Tuple[int, Callable[[Image.Image, ImageDraw.ImageDraw, int], None]]


def _line_h(f, extra: float = 0.12) -> int:
    a, d = f.getmetrics()
    return round((a + d) * (1 + extra))


def text_block(text: str, size: int, bold: bool = False, align: str = "left",
               width: int = W - 2 * MARGIN, x0: int = MARGIN) -> Block:
    f = font(size, bold)
    lh = _line_h(f)
    paras = [p for p in text.split("\n") if p.strip()]
    para_lines = [wrap(p, f, width) for p in paras]
    para_gap = round(size * 0.35)
    h = sum(len(pl) * lh for pl in para_lines) + para_gap * max(0, len(paras) - 1)

    def draw_fn(img, draw, y):
        for pl in para_lines:
            _draw_lines(draw, pl, f, x0, y, lh, align, width)
            y += len(pl) * lh + para_gap
    return h, draw_fn


NAME_MIN_W = 140  # narrower than this beside the cost, and the cost moves below the name


def header_block(name: str, cost: str, size: int) -> Block:
    full = W - 2 * MARGIN
    cost_pcs = _pieces(cost.replace(" ", "")) if cost else []

    def cost_width(f) -> int:
        return sum(_piece_width(k, t, f) for k, t in cost_pcs)

    cf = font(size, True)
    cost_w = cost_width(cf)
    # A huge cost (B.F.M.'s fifteen {B}) gets its own line, shrunk to fit.
    stacked = cost_w > full - NAME_MIN_W
    if stacked:
        cs = size
        while cs > 12 and cost_width(font(cs, True)) > full:
            cs -= 1
        cf = font(cs, True)
    avail = full if stacked else full - cost_w - (8 if cost_w else 0)
    s = size
    while s > 18 and font(s, True).getlength(name) > avail:
        s -= 1
    nf = font(s, True)
    lh = _line_h(nf, 0.05)
    lines = wrap(name, nf, avail)
    cost_lh = _line_h(cf, 0.05)
    h = len(lines) * lh + cost_lh if stacked else max(len(lines) * lh, cost_lh)

    def draw_fn(img, draw, y):
        if stacked:
            _draw_lines(draw, lines, nf, MARGIN, y, lh)
            _draw_lines(draw, [cost_pcs], cf, MARGIN, y + len(lines) * lh, cost_lh, align="right")
            return
        _draw_lines(draw, lines, nf, MARGIN, y + max(0, (cost_lh - lh) // 2), lh)
        if cost:
            _draw_lines(draw, [cost_pcs], cf, MARGIN, y, lh, align="right")
    return h, draw_fn


def rule_block(thickness: int = 2, dashed: bool = False) -> Block:
    def draw_fn(img, draw, y):
        if dashed:
            for x in range(MARGIN, W - MARGIN, 12):
                draw.rectangle((x, y, min(x + 6, W - MARGIN), y + thickness - 1), fill=INK)
        else:
            draw.rectangle((MARGIN, y, W - MARGIN - 1, y + thickness - 1), fill=INK)
    return thickness, draw_fn


def image_block(im: Image.Image) -> Block:
    def draw_fn(img, draw, y):
        img.paste(im.convert("L"), ((W - im.width) // 2, y))
    return im.height, draw_fn


def pt_block(face: dict, size: int) -> Optional[Block]:
    if "power" in face and "toughness" in face:
        label = f"{face['power']}/{face['toughness']}"
    elif "loyalty" in face:
        label = f"Loyalty {face['loyalty']}"
    elif "defense" in face:
        label = f"Defense {face['defense']}"
    else:
        return None
    f = font(size, True)
    tw = round(f.getlength(label))
    a, d = f.getmetrics()
    pad = 5
    bw, bh = tw + 2 * pad, a + d + 2

    def draw_fn(img, draw, y):
        x1 = W - MARGIN - 1
        draw.rectangle((x1 - bw, y, x1, y + bh), outline=INK, width=2)
        draw.text((x1 - bw / 2, y + bh / 2 + 1), label, font=f, fill=INK, anchor="mm")
    return bh + 1, draw_fn


def spacer(h: int) -> Block:
    return h, lambda img, draw, y: None


def compose(blocks: List[Block], min_height: int = 0, footer: Optional[List[Block]] = None) -> Image.Image:
    footer = footer or []
    body_h = sum(h for h, _ in blocks)
    foot_h = sum(h for h, _ in footer)
    total = max(min_height, body_h + foot_h)
    img = Image.new("L", (W, total), PAPER)
    draw = ImageDraw.Draw(img)
    y = 0
    for h, fn in blocks:
        fn(img, draw, y)
        y += h
    y = total - foot_h
    for h, fn in footer:
        fn(img, draw, y)
        y += h
    return img.point(lambda v: PAPER if v >= 150 else INK).convert("1", dither=Image.Dither.NONE)


# --------------------------------------------------------------------------- slips


@dataclass(frozen=True)
class Layout:
    body: int = 20
    art: bool = True
    reminder: bool = True


REFLOW = [
    Layout(20, True, True), Layout(20, True, False), Layout(18, True, False), Layout(16, True, False),
    Layout(20, False, False), Layout(18, False, False), Layout(16, False, False),
]


def _strip_reminder(text: str) -> str:
    lines = [REMINDER_RE.sub("", l).strip() for l in text.split("\n")]
    return "\n".join(l for l in lines if l)


def _face_blocks(face: dict, lay: Layout, back: bool = False) -> List[Block]:
    blocks: List[Block] = []
    if back:
        blocks += [spacer(GAP), rule_block(2, dashed=True), spacer(GAP),
                   text_block(face.get("label", ""), 14, True, align="center"), spacer(2),
                   header_block(face["name"], face.get("mana_cost", ""), lay.body + 4)]
    if "type_line" in face:
        blocks += [spacer(4), text_block(face["type_line"], lay.body - 2, True)]
    text = face.get("oracle_text", "")
    if text and not lay.reminder:
        text = _strip_reminder(text)
    if text:
        blocks += [spacer(GAP), text_block(text, lay.body)]
    if face.get("flavor"):                          # only for cards whose rules refer to it
        blocks += [spacer(GAP), text_block(f"Flavor text: “{face['flavor']}”", lay.body - 3)]
    if face.get("details"):                         # watermark / collector number / border
        blocks += [spacer(GAP), text_block(face["details"], lay.body - 3, True)]
    pt = pt_block(face, lay.body + 4)
    if pt:
        blocks += [spacer(GAP), pt]
    return blocks


def footer_lines(card: dict, pool_size: Optional[int]) -> List[str]:
    lines = []
    first = first_printed_text(card)
    if first:
        lines.append(f"First printed: {first}")
    credit = "™ & © Wizards of the Coast"
    if card.get("artist"):
        credit = f"Illus. {card['artist']} · {credit}"
    tail = f"MOMIR TOKEN · MV {card['mv']}"
    if pool_size:
        tail += f" · 1 of {pool_size:,}"
    return lines + [credit, tail]


def _footer(card: dict, pool_size: Optional[int]) -> List[Block]:
    text = "\n".join(footer_lines(card, pool_size))
    return [spacer(GAP), rule_block(1), spacer(3), text_block(text, 13), spacer(4)]


def load_art(oracle_id: str, art_dir: Path = ART_DIR) -> Optional[Image.Image]:
    p = art_dir / f"{oracle_id}.png"
    if p.exists():
        with Image.open(p) as im:
            return im.copy()
    return None


def render_card(card: dict, art: Optional[Image.Image] = None, pool_size: Optional[int] = None,
                fixed_length: bool = True) -> Image.Image:
    faces = card["faces"]
    if not card.get("artist"):
        # Text-only playtest cards (Unknown Event, Prismatic Pride) have no
        # illustration; Scryfall's "art crop" is just a slice of their text.
        art = None
    footer = _footer(card, pool_size)
    best = None
    for lay in REFLOW:
        if not lay.art and art is None and best is not None:
            continue  # dropping art changes nothing if there is none
        blocks: List[Block] = [spacer(4), header_block(faces[0]["name"], faces[0].get("mana_cost", ""), lay.body + 8)]
        if lay.art and art is not None:
            blocks += [spacer(GAP), image_block(art)]
        else:
            blocks += [spacer(2), rule_block(2)]
        for i, face in enumerate(faces):
            if i > 0 and card["layout"] == "split":
                blocks += [spacer(GAP), rule_block(1, dashed=True), spacer(GAP),
                           header_block(face["name"], face.get("mana_cost", ""), lay.body + 4)]
                blocks += _face_blocks(face, lay)
            else:
                blocks += _face_blocks(face, lay, back=i > 0)
        if card.get("note"):                        # fixes.py: how this card works as a Momir token
            blocks += [spacer(GAP), rule_block(1, dashed=True), spacer(4),
                       text_block(f"Momir: {card['note']}", lay.body - 3, True)]
        h = sum(b[0] for b in blocks) + sum(b[0] for b in footer)
        best = blocks
        if h <= SLIP_ROWS:
            break
    return compose(best, SLIP_ROWS if fixed_length else 0, footer)


def render_no_creature(mv: int, fixed_length: bool = True) -> Image.Image:
    blocks = [
        spacer(40),
        text_block(f"X = {mv}", 56, True, align="center"),
        spacer(GAP * 2), rule_block(2), spacer(GAP * 2),
        text_block(f"No creature card has mana value {mv}.", 22, True, align="center"),
        spacer(GAP),
        text_block("The ability resolves and creates nothing. Your mana and discarded card are spent.",
                   18, align="center"),
    ]
    footer = [spacer(GAP), rule_block(1), spacer(3), text_block("MOMIR VIG PRINTER", 13, align="center"), spacer(4)]
    return compose(blocks, SLIP_ROWS if fixed_length else 0, footer)


STATUS_KEY_W = 110


def _row_block(key: str, value: str, size: int) -> Block:
    kh, kdraw = text_block(key, size, True, width=STATUS_KEY_W, x0=MARGIN)
    vh, vdraw = text_block(value, size, width=W - 2 * MARGIN - STATUS_KEY_W - 6, x0=MARGIN + STATUS_KEY_W + 6)

    def draw_fn(img, draw, y):
        kdraw(img, draw, y)
        vdraw(img, draw, y)
    return max(kh, vh), draw_fn


def render_status(clock: str, sections) -> Image.Image:
    """The box's health report (status.gather) as a text slip, as long as it needs."""
    blocks: List[Block] = [spacer(4), text_block("MOMIR STATUS", 30, True, align="center"),
                           text_block(clock, 16, align="center")]
    for title, rows in sections:
        blocks += [spacer(GAP), rule_block(2), spacer(4), text_block(title, 18, True), spacer(2)]
        for key, value in rows:
            blocks += [_row_block(key, value, 17), spacer(2)]
    footer = [spacer(GAP), rule_block(1), spacer(3),
              text_block(f"Help: docs/troubleshooting.md · ssh {getpass.getuser()}@{mdns_name()}",
                         13, align="center"), spacer(4)]
    return compose(blocks, 0, footer)


def preview(img: Image.Image, scale: int = 2) -> Image.Image:
    """Upscale a slip for viewing on screen (nearest-neighbour keeps dots crisp)."""
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)
