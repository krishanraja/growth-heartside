"""The end card for Heartside's films.

Krish, 18 Nov: "the final frame just needs to be a lot more premium and have the heartside icon on it with a
'your dog's gifts for you, link in bio' type CTA". Krish, 25 Dec, on the rendered picture of this layout: "The
rest you can upgrade".

The film's own painted picture across the full width, pixels untouched (one even scale, a crop and a 1.00 to
1.04 push-in, nothing else), over a flat slab of the brand's burgundy (the official icon's own colour). On the
slab: the headline and "Link in bio" in Brygada 1918, and the official icon unaltered (scaled only). The words
and the mark never move or scale; only the picture pushes in.

Two layouts:
  safe      the default. The picture he approved, with the slab lifted so the headline, "Link in bio" and the
            mark all sit inside the critical box (120, 330, 820, 1180), clear of the app's buttons and caption.
  pictured  exactly the picture he approved. Its words and mark sit at y 1180 to 1602, below the critical box,
            where the apps draw over them. Kept so the two can be shown side by side; not for a release until
            he chooses it.
(The card this replaces claimed the critical box too, but drew its words at y 1214 and 1322, below it.)

usage: python endcard.py [--pictured] <film id> [<film id> ...]
Reads local/media/studio/<id>/build.json and writes <id>_vo_card.mp4 beside <id>_vo.mp4. Its `end` holds:
  render    the store's painted render the film ends on (cut.py writes it)
  hold      the seconds that render is held (cut.py writes it)
  focus     [x, y], where the dog's face is in the picture the card shows, as fractions of that picture. The card
            never guesses it: without it nothing is built.
  painting  optional: the film's own painting from the approved examples, shown instead of the render.
The card always follows the film's own held shot of the real gift (at least 3 seconds, floor `endings-land`) for
`card_hold` seconds (3 to 4, default 3); it never takes that shot's place. The card crops its picture to the top
750 px, which keeps about half the height of a 4:5 render: on the card alone a mug loses its rim and base and a
framed portrait its top and bottom, so the whole gift has to be on screen just before it. The film's sound must
run through the card.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from engine import media   # the cards' own type: Brygada 1918, set letter by letter  # noqa: E402

W, H, FPS = 1080, 1920, 30
BG = (158, 26, 69)          # sampled from heartside-icon-master.png
CREAM = (250, 243, 235)
ICON = ROOT / 'docs/brand/official/heartside-icon-master.png'
FONT = ROOT / 'engine/fonts/Brygada1918-wght.ttf'
CRITICAL = (120, 330, 820, 1180)   # engine/creative_ui.py
HEAD = ("Your dog’s", "gift for you.")
CTA = 'Link in bio'
PUSH = 0.04                 # the picture's push-in over the hold
LAYOUTS = {
    # split: where the picture ends and the slab begins. aim: where the dog's face is put, if the picture reaches.
    'safe': {'split': 750, 'zoom': 1160 / 1080, 'aim': (540, 350), 'head': (128, 120, 895, 1020), 'cta': (54, 123, 1126),
             'mark': (696, 1054, 124)},
    'pictured': {'split': 1130, 'zoom': 1160 / 1080, 'aim': (540, 265), 'head': (148, 80, 1290, 1435), 'cta': (60, 84, 1543),
                 'mark': (846, 1452, 150)},
}


def placed(size, focus, layout, push=0.0):
    """Where the picture goes: (scaled size, offset). It covers the area above the slab at one even scale, with
    the dog's face as near the layout's aim as the picture reaches, and the face inside the critical box."""
    if (not isinstance(focus, (list, tuple)) or len(focus) != 2
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1 for v in focus)):
        raise ValueError("the end card needs end.focus, [x, y] as fractions of its picture, for where the dog's face is; it never guesses")
    L = LAYOUTS[layout]
    cover = max(W / size[0], L['split'] / size[1])
    box = (CRITICAL[0], CRITICAL[1], CRITICAL[2], min(CRITICAL[3], L['split']))
    for step in range(0, 26):   # as pictured first; a closer crop, up to a quarter, only to bring the face into the box
        scale = cover * (L['zoom'] + step / 100) * (1 + push)
        w, h = round(size[0] * scale), round(size[1] * scale)
        x = min(0, max(W - w, round(L['aim'][0] - focus[0] * w)))
        y = min(0, max(L['split'] - h, round(L['aim'][1] - focus[1] * h)))
        fx, fy = x + focus[0] * w, y + focus[1] * h
        if box[0] <= fx <= box[2] and box[1] <= fy <= box[3]:
            return (w, h), (x, y)
        if layout == 'pictured':
            return (w, h), (x, y)   # the approved picture as it is: its face sits above the box
    raise ValueError(f"the dog's face cannot be brought inside the critical box {box} with this picture: choose another")


def words(layout='safe'):
    """The words and the mark on a clear layer, and the box each occupies: (layer, {'title', 'text', 'logo'})."""
    L = LAYOUTS[layout]
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    size, left, *baselines = L['head']
    font = media.face(FONT, size)
    boxes = [media.tracked(draw, (left, b), line, font, CREAM, media.HEAD_TRACK, media.WORD_SPACE) for line, b in zip(HEAD, baselines)]
    title = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    size, left, baseline = L['cta']
    text = media.tracked(draw, (left, baseline), CTA, media.face(FONT, size, 600), CREAM, media.TEXT_TRACK, media.WORD_SPACE)
    x, y, side = L['mark']
    layer.paste(Image.open(ICON).convert('RGB').resize((side, side), Image.LANCZOS), (x, y))
    return layer, {'title': title, 'text': text, 'logo': (x, y, x + side, y + side)}


def frame(src, focus, layout='safe', push=0.0, show=1.0, over=None):
    """One frame: the picture at its push-in, the flat slab, then the words and mark at `show` (0 to 1)."""
    L = LAYOUTS[layout]
    (w, h), at = placed(src.size, focus, layout, push)
    out = Image.new('RGB', (W, H), BG)
    out.paste(src.resize((w, h), Image.LANCZOS).crop((-at[0], -at[1], W - at[0], L['split'] - at[1])), (0, 0))
    if show > 0:
        layer = over or words(layout)[0]
        if show < 1:
            layer = layer.copy()
            layer.putalpha(layer.getchannel('A').point(lambda v: int(v * show)))
        out.paste(layer, (0, 0), layer)
    return out


def frames(picture, hold, focus, layout='safe'):
    """The card's frames over `hold` seconds: the picture pushes in from 1.00 to 1.04, the words and the mark
    fade up in its first second and then stay exactly where they are."""
    src = Image.open(picture).convert('RGB')
    over = words(layout)[0]
    n = round(hold * FPS)
    for k in range(n):
        show = min(1.0, max(0.0, (k / FPS - 0.15) / 0.5))
        yield frame(src, focus, layout, PUSH * k / max(n - 1, 1), show, over)


def seconds(path, stream=None):
    args = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)]
    if stream:
        args[3:3] = ['-select_streams', stream]
        args[args.index('format=duration')] = 'stream=duration'
    return float(subprocess.run(args, capture_output=True, text=True).stdout.split()[0])


def plan(end, duration, sound):
    """What the card shows and where it goes in the film: (picture, focus, body seconds, card seconds). The whole
    film stays, held gift shot included, and the card comes after it: the card shows its picture cropped, a render
    as much as a painting, so it is never the shot that shows the gift whole."""
    hold = end['hold']
    card = end.get('card_hold', 3.0)
    if hold < 3:
        raise ValueError(f'the card crops its picture: the film must hold the real gift, whole, for at least 3 seconds before the card, and holds it {hold}')
    if not 3 <= card <= 4:
        raise ValueError('the card is held for 3 to 4 seconds')
    if sound < duration + card - 0.05:
        raise ValueError(f'the sound stops {duration + card - sound:.1f} seconds before the card ends: mix the track through the card, never a silent outro')
    return end.get('painting') or end['render'], end.get('focus'), round(duration, 3), card


def build(fid, layout='safe'):
    d = ROOT / 'local/media/studio' / fid
    b = json.loads((d / 'build.json').read_text(encoding='utf-8'))
    vo = d / f'{fid}_vo.mp4'
    picture, focus, body, hold = plan(b['end'], seconds(vo, 'v:0'), seconds(vo, 'a:0'))
    placed(Image.open(ROOT / picture).size, focus, layout)   # refuse before encoding anything
    end = d / 'work' / 'end-premium.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264',
                          '-preset', 'medium', '-crf', '10', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-colorspace', 'bt709', str(end)], stdin=subprocess.PIPE)
    last = None
    for fr in frames(ROOT / picture, hold, focus, layout):
        p.stdin.write(fr.tobytes())
        last = fr
    p.stdin.close()
    p.wait()
    last.save(d / 'work' / 'end-premium.png')
    out = d / f'{fid}_vo_card.mp4'
    g = (f'[0:v]trim=end={body},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[a];'
         f'[1:v]setsar=1,fps={FPS},format=yuv420p[e];[a][e]concat=n=2:v=1:a=0,'
         'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]')
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(vo), '-i', str(end), '-filter_complex', g,
                        '-map', '[v]', '-map', '0:a', '-t', str(round(body + hold, 3)), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                        '-c:a', 'copy', '-movflags', '+faststart', str(out)], capture_output=True, text=True)
    print(fid, 'body', body, 'hold', hold, 'ok' if r.returncode == 0 else r.stderr[-500:])


if __name__ == '__main__':
    args = sys.argv[1:]
    chosen = 'pictured' if '--pictured' in args else 'safe'
    for fid in (a for a in args if a != '--pictured'):
        build(fid, chosen)
