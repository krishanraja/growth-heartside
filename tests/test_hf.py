"""The HyperFrames note template's static side: what lock.py sees in a note spec, and the pins that keep renders
reproducible. The render itself needs Node and Chrome and is proved by `python3 factory/hf.py`
(docs/audits/2026-11-15-hyperframes-and-claude-ads.md)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'factory'))
import lock  # noqa: E402

SPEC = json.loads((ROOT / 'factory/hyperframes/example-note.json').read_text())


class NoteTemplate(unittest.TestCase):
    def test_lock_sees_the_line_and_the_render(self):
        lines, renders = lock.uses(SPEC)
        self.assertEqual(lines, [('F06.fr6', 'golden')])
        self.assertEqual(renders, [('golden-sentimental-portrait.jpg', 'golden')])

    def test_the_line_is_a_slot_and_the_template_is_not(self):
        skeleton = lock.skeleton(SPEC)
        self.assertEqual(skeleton['line'], 'role:roast.soft')
        self.assertEqual(skeleton['end']['renders'], ['product:portrait'])
        variant = dict(SPEC, line='F06.kda3', breed='frenchie', end={'renders': ['frenchie-hilarious-portrait.jpg']})
        self.assertEqual(lock.fingerprint(variant), lock.fingerprint(SPEC))

    def test_an_unapproved_line_is_held(self):
        retired = next(l['id'] for l in lock.BANK['lines'] if l['status'] == 'retired')
        problems, _ = lock.check(dict(SPEC, line=retired))
        self.assertTrue(any('not approved by Krish' in p for p in problems))

    def test_the_template_carries_no_copy_and_fetches_nothing(self):
        html = (ROOT / 'factory/hyperframes/note/index.html').read_text()
        self.assertNotIn('https://', html.split('-->', 1)[1])   # GSAP and fonts are local files
        self.assertIn('[line from the bank]', html)

    def test_versions_are_pinned_exactly(self):
        pkg = json.loads((ROOT / 'factory/hyperframes/package.json').read_text())
        lock_file = json.loads((ROOT / 'factory/hyperframes/package-lock.json').read_text())['packages']
        for name, version in pkg['dependencies'].items():
            self.assertRegex(version, r'^\d+\.\d+\.\d+$')
            self.assertEqual(lock_file[f'node_modules/{name}']['version'], version)

    def test_the_driver_switches_telemetry_off(self):
        source = (ROOT / 'factory/hf.py').read_text()
        for switch in ('HYPERFRAMES_NO_TELEMETRY', 'DO_NOT_TRACK', 'HYPERFRAMES_NO_UPDATE_CHECK', 'HYPERFRAMES_NO_AUTO_INSTALL',
                       'HYPERFRAMES_SKIP_SKILLS', "'telemetry', 'disable'", "'png-sequence'"):
            self.assertIn(switch, source)

    def test_the_note_card_is_measured_from_the_frame_never_typed_in(self):
        # The card's height follows its line and its type, so a fixed box lies as soon as either changes: Brygada
        # 1918 sets some notes on one more line than the face before it, and the old record stopped 114 px short.
        import importlib.util
        if not importlib.util.find_spec('PIL'):
            self.skipTest('Pillow is required to read a frame')
        import tempfile
        from PIL import Image, ImageDraw, ImageFilter
        import hf
        from engine.creative_ui import CRITICAL, inside
        with tempfile.TemporaryDirectory() as folder:
            def frame(name, card):
                im = Image.new('RGB', (1080, 1920), hf.GROUND)
                if card:
                    shadow = Image.new('L', im.size, 0)
                    ImageDraw.Draw(shadow).rectangle((card[0], card[1] + 18, card[2], card[3] + 18), fill=60)
                    im.paste((200, 190, 175), mask=shadow.filter(ImageFilter.GaussianBlur(20)))   # darker than the cream
                    draw = ImageDraw.Draw(im)
                    draw.rectangle(card, fill=hf.PAPER)
                    draw.rectangle((card[0] + 44, card[1] + 44, card[2] - 120, card[1] + 110), fill=(36, 32, 27))   # ink
                path = str(Path(folder) / name)
                im.save(path)
                return path
            five, six = (150, 391, 819, 1013), (150, 391, 821, 1093)
            self.assertEqual(hf.paper_box(frame('five.png', five)), [150, 391, 820, 1014])
            self.assertTrue(inside(hf.paper_box(frame('five.png', five)), CRITICAL))
            self.assertEqual(hf.paper_box(frame('six.png', six)), [150, 391, 822, 1094])
            self.assertFalse(inside(hf.paper_box(frame('six.png', six)), CRITICAL))   # two pixels past the box: held
            with self.assertRaises(SystemExit):
                hf.paper_box(frame('bare.png', None))
        source = (ROOT / 'factory/hf.py').read_text()
        self.assertIn("label_box = paper_box(os.path.join(frames, pngs[round(note_s * FPS) - 1]))", source)
        self.assertIn('if not inside(label_box, CRITICAL) and not preview:', source)
        self.assertNotIn('[150, 380, 820, 980]', source)
        self.assertEqual(len(hf.TEMPLATES['note']), 4)   # no label box is carried with the template any more


if __name__ == '__main__':
    unittest.main()
