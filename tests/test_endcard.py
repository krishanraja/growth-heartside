"""The films' end card: the layout Krish approved from a picture on 25 Dec 2026, lifted into the critical box."""
import importlib.util
from pathlib import Path
import unittest

import growth
from engine import creative_ui

HOME = Path(growth.HERE)
PAINTING = HOME / 'assets/heartside-examples-2026-10-29/paintings/doodle-over_the_top-portrait.png'
FOCUS = (0.5, 0.227)   # the dog's face in that painting


def load():
    spec = importlib.util.spec_from_file_location('endcard', HOME / 'docs/briefs/2026-11-18-influencer/endcard.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(importlib.util.find_spec('PIL'), 'Pillow is required to draw the end card')
class EndCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PIL import Image
        cls.card = load()
        cls.painting = Image.open(PAINTING).convert('RGB')

    def test_the_words_are_the_approved_ones(self):
        self.assertEqual(self.card.HEAD, ('Your dog\u2019s', 'gift for you.'))
        self.assertEqual(self.card.CTA, 'Link in bio')
        self.assertEqual(self.card.CRITICAL, creative_ui.CRITICAL)

    def test_the_default_card_keeps_its_words_and_mark_inside_the_critical_box(self):
        from PIL import Image
        _, boxes = self.card.words()
        self.assertEqual(set(boxes), {'title', 'text', 'logo'})
        for role, box in boxes.items():
            self.assertTrue(creative_ui.inside(box, creative_ui.CRITICAL), (role, box))
        # Nothing drawn on the slab touches anything else, and all of it sits on the slab, under the picture.
        layout = {'profile': creative_ui.REVISION, 'canvas': [1080, 1920], 'duration': 0,
                  'elements': [{'role': 'background', 'box': [0, 0, 1080, 1920]}]
                  + [{'role': role, 'box': [round(v, 1) for v in box], **({'text': 'x'} if role != 'logo' else {})}
                     for role, box in boxes.items() if role != 'logo']}
        self.assertEqual(creative_ui.layout_errors(layout)[0], [])
        names = sorted(boxes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                x, y = boxes[a], boxes[b]
                self.assertFalse(x[0] < y[2] and y[0] < x[2] and x[1] < y[3] and y[1] < x[3], (a, b))
        split = self.card.LAYOUTS['safe']['split']
        self.assertTrue(all(box[1] >= split for box in boxes.values()))
        frame = self.card.frame(self.painting, FOCUS)
        self.assertEqual(frame.size, (1080, 1920))
        # The slab is the icon's own burgundy, flat to the bottom edge: no glow, vignette or ring.
        for point in ((540, 1700), (20, split + 4), (1060, 1900), (900, 1200)):
            self.assertEqual(frame.getpixel(point), (158, 26, 69), point)
        # The mark is the official icon, scaled only.
        master = Image.open(HOME / 'docs/brand/official/heartside-icon-master.png').convert('RGB')
        side = boxes['logo'][2] - boxes['logo'][0]
        self.assertEqual(frame.crop(boxes['logo']).tobytes(), master.resize((side, side), Image.Resampling.LANCZOS).tobytes())

    def test_the_picture_is_only_scaled_evenly_and_cropped_with_the_face_in_the_box(self):
        from PIL import Image
        split = self.card.LAYOUTS['safe']['split']
        (w, h), (x, y) = self.card.placed(self.painting.size, FOCUS, 'safe')
        self.assertAlmostEqual(w / h, self.painting.width / self.painting.height, places=2)
        self.assertTrue(x <= 0 and y <= 0 and x + w >= 1080 and y + h >= split)   # it covers its whole area
        face = (x + FOCUS[0] * w, y + FOCUS[1] * h)
        self.assertTrue(120 <= face[0] <= 820 and 330 <= face[1] <= split, face)
        frame = self.card.frame(self.painting, FOCUS)
        whole = self.painting.resize((w, h), Image.Resampling.LANCZOS)
        self.assertEqual(frame.crop((0, 0, 1080, split)).tobytes(), whole.crop((-x, -y, 1080 - x, split - y)).tobytes())

    def test_only_the_picture_pushes_in(self):
        split = self.card.LAYOUTS['safe']['split']
        start, end = self.card.frame(self.painting, FOCUS), self.card.frame(self.painting, FOCUS, push=self.card.PUSH)
        self.assertEqual(start.crop((0, split, 1080, 1920)).tobytes(), end.crop((0, split, 1080, 1920)).tobytes())
        self.assertNotEqual(start.crop((0, 0, 1080, split)).tobytes(), end.crop((0, 0, 1080, split)).tobytes())
        self.assertAlmostEqual(self.card.PUSH, 0.04)
        (w0, _), _ = self.card.placed(self.painting.size, FOCUS, 'safe')
        (w1, _), at = self.card.placed(self.painting.size, FOCUS, 'safe', self.card.PUSH)
        self.assertAlmostEqual(w1 / w0, 1.04, places=2)
        # The words fade up and are then whole; a frame with none of them is still the picture on the slab.
        bare = self.card.frame(self.painting, FOCUS, show=0)
        self.assertEqual({color for _, color in bare.crop((0, split, 1080, 1920)).getcolors(1080 * 1170)}, {(158, 26, 69)})

    def test_it_never_guesses_where_the_face_is(self):
        for focus in (None, [], [0.5], (2, 0.2), ('0.5', '0.2'), (True, 0.2)):
            with self.assertRaisesRegex(ValueError, 'focus'):
                self.card.placed(self.painting.size, focus, 'safe')
        with self.assertRaisesRegex(ValueError, 'critical box'):   # a face at the very foot of a tall picture cannot be brought up
            self.card.placed((1000, 4000), (0.5, 0.01), 'safe')

    def test_the_pictured_layout_sits_below_the_critical_box_so_it_is_not_the_default(self):
        _, boxes = self.card.words('pictured')
        self.assertFalse(any(creative_ui.inside(box, creative_ui.CRITICAL) for box in boxes.values()))
        self.assertEqual(self.card.build.__defaults__, ('safe',))
        self.assertEqual(self.card.frame.__defaults__[0], 'safe')

    def test_a_painting_never_takes_the_place_of_the_real_gift(self):
        # Until 25 Dec's review a card that showed the store's render took the place of the film's held gift shot
        # (plan(render, 20.0, 20.0) gave body 16.5, card 3.5). The card crops its picture to the top 750 px, so a
        # mug lost its rim and base and a framed portrait its top and bottom in the only shot that held the gift.
        # A render is now treated like a painting: the held shot stays whole and the card follows it.
        plan = self.card.plan
        render = {'render': 'local/render.png', 'hold': 3.5, 'focus': [0.5, 0.3]}
        self.assertEqual(plan(render, 20.0, 23.0), ('local/render.png', [0.5, 0.3], 20.0, 3.0))
        painting = {**render, 'painting': 'assets/painting.png'}
        self.assertEqual(plan(painting, 20.0, 23.0), ('assets/painting.png', [0.5, 0.3], 20.0, 3.0))   # the gift's hold stays
        for end in (render, painting):
            with self.assertRaisesRegex(ValueError, 'at least 3 seconds'):
                plan({**end, 'hold': 2.0}, 20.0, 23.0)
            with self.assertRaisesRegex(ValueError, 'silent outro'):
                plan(end, 20.0, 20.0)
            with self.assertRaisesRegex(ValueError, '3 to 4 seconds'):
                plan({**end, 'card_hold': 6}, 20.0, 30.0)
            # No path shortens the film's own held shot of the gift: the body is always the whole film.
            for duration, card in ((12.0, 3.0), (20.0, 3.5), (31.3, 4.0)):
                picture, _, body, held = plan({**end, 'card_hold': card}, duration, duration + card)
                self.assertEqual((body, held), (duration, card), end)

    def test_the_card_alone_never_shows_a_4_by_5_gift_whole(self):
        # Why the rule above holds for a render too: the picture area is 1080 x 750, and a 4:5 picture that fills
        # the width is 1350 px tall or more, so at most 56% of its height is ever on the card.
        split = self.card.LAYOUTS['safe']['split']
        for size in ((1080, 1350), (2000, 2500), (800, 1000)):
            (w, h), _ = self.card.placed(size, (0.5, 0.5), 'safe')
            self.assertGreaterEqual(w, 1080)
            self.assertLess(split / h, 0.56, size)

if __name__ == '__main__':
    unittest.main()
