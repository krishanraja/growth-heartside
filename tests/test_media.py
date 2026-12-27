import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import growth
from engine import assets, media
from tests.ui_fixtures import font_path


@unittest.skipUnless(importlib.util.find_spec('PIL') and shutil.which('ffmpeg') and shutil.which('ffprobe'),
                     'Pillow and FFmpeg are required for the media integration test')
class MediaTests(unittest.TestCase):
    def test_render_cache_checksums_and_failed_build_preserve_previous_output(self):
        from PIL import Image, ImageFont
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cache = root / 'local/assets/test'; cache.mkdir(parents=True)
            records = {}
            for role in (*assets.PRODUCT_IMAGES, 'logo'):
                path = cache / (role + '.png')
                Image.new('RGB', (700, 700), '#F0C0C0').save(path)
                records[role] = {'path': str(path.relative_to(root)), 'sha256': assets.sha256(path)}
            for role in ('display_font', 'body_font'):
                path = cache / (role + '.ttf')
                shutil.copyfile(font_path(), path)
                records[role] = {'path': str(path.relative_to(root)), 'sha256': assets.sha256(path)}
            source = {'heartside_sha': 'a' * 40, 'assets': records}
            spec = json.loads((Path(growth.HERE) / 'campaigns/waits-at-the-door.json').read_text())
            spec.pop('voiceover', None)
            for scene in spec['scenes']:
                scene['seconds'] = 1
            state = {'sha': 'a' * 40, 'rules_ok': True}
            with patch('engine.media.assets.prepare', return_value=source):
                pack, manifest = media.render(root, spec, state, growth.check_pack, day='2026-10-17')
                self.assertEqual(media.verify(root, pack['production'], pack), [])
                self.assertTrue(media.REQUIRED_ROLES <= manifest['files'].keys())
                self.assertEqual(manifest['duration_seconds'], 3)
                with patch('engine.media.subprocess.run', side_effect=AssertionError('cached render must not encode again')):
                    again, cached = media.render(root, spec, state, growth.check_pack, day='2026-10-17')
                self.assertEqual(pack, again)
                self.assertEqual(manifest, cached)
                from tests.test_offers import state as ready_state
                sale = copy.deepcopy(spec); sale['intent'] = 'buy'; sale['variation'] = 3
                sale['offers'] = [{'id':'blanket','quantity':1,'unit_price':'129.00'}]
                sale['destination'] = 'https://heartside.io/products/your-dogs-personality-blanket'
                for platform in ('instagram','facebook','tiktok'):
                    sale['captions'][platform] = "Your Dog's Personality Blanket, $129.00. {link}"
                state_ready = ready_state()
                bought, bought_manifest = media.render(root, sale, state_ready, growth.check_pack, day='2026-10-17', link_builder=growth.tracked)
                self.assertEqual(media.verify(root, bought['production'], bought), [])
                self.assertTrue(all(item['intent']=='buy' and item['offers']==sale['offers'] for item in bought['items']))
                self.assertTrue(all('utm_content='+item['creative_id'] in item['text'] for item in bought['items']))
                changed_offer = copy.deepcopy(bought); changed_offer['items'][0]['offers'][0]['quantity'] = 2
                self.assertTrue(media.verify(root, changed_offer['production'], changed_offer))
                blocked = ready_state(); blocked['store'] = []
                with self.assertRaises(ValueError):
                    media.render(root, sale, blocked, growth.check_pack, day='2026-10-17', link_builder=growth.tracked)
                wrong_sale = copy.deepcopy(sale); wrong_sale['offers'][0]['unit_price']='89.00'
                with self.assertRaises(ValueError):
                    media.render(root, wrong_sale, state_ready, growth.check_pack, day='2026-10-17', link_builder=growth.tracked)
                # A sale must be for a gift the film shows.
                mug_sale = copy.deepcopy(sale); mug_sale['offers'] = [{'id':'mug','quantity':1,'unit_price':'45.00'}]
                mug_sale['destination'] = 'https://heartside.io/products/your-dogs-illustrated-mug'
                with self.assertRaises(ValueError):
                    media.render(root, mug_sale, state_ready, growth.check_pack, day='2026-10-17', link_builder=growth.tracked)
                # A retired scene asset never renders.
                retired = copy.deepcopy(spec); retired['scenes'][0]['asset'] = 'biscuit'
                with self.assertRaises(ValueError):
                    media.render(root, retired, state, growth.check_pack, day='2026-10-17')
                wrong = {**pack, 'heartside_sha': 'b' * 40}
                self.assertTrue(media.verify(root, pack['production'], wrong))
                wrong = copy.deepcopy(pack); wrong['items'][0]['text'] = 'A different claim.'
                self.assertTrue(media.verify(root, pack['production'], wrong))
                wrong = copy.deepcopy(pack); wrong['items'][0]['alt_text'] = 'A different description.'
                self.assertTrue(media.verify(root, pack['production'], wrong))
                output = assets.local_path(root, manifest['files']['cover']['path'])
                original = output.read_bytes()
                output.write_bytes(original + b'changed')
                self.assertTrue(media.verify(root, pack['production'], pack))
                output.write_bytes(original)
                with patch('engine.media.subprocess.run', side_effect=subprocess.CalledProcessError(1, 'ffmpeg')):
                    changed = copy.deepcopy(spec); changed['variation'] = 2
                    with self.assertRaises(subprocess.CalledProcessError):
                        media.render(root, changed, state, growth.check_pack, day='2026-10-17')
                self.assertEqual(output.read_bytes(), original)
                self.assertEqual(media.verify(root, pack['production'], pack), [])

    def test_a_blank_template_is_not_a_painted_render(self):
        from PIL import Image
        import random
        with tempfile.TemporaryDirectory() as temporary:
            blank = Path(temporary) / 'blank.png'
            Image.new('RGB', (600, 800), '#F4F4F4').save(blank)
            self.assertFalse(assets.painted(blank))
            busy = Path(temporary) / 'busy.png'
            rng = random.Random(1)
            image = Image.new('RGB', (256, 256))
            image.putdata([(rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(256 * 256)])
            image.save(busy)
            self.assertTrue(assets.painted(busy))

    def test_an_approved_role_missing_from_the_live_gallery_stops(self):
        store = [{'title': "Your Dog's Portrait", 'url': 'https://heartside.io/products/your-dogs-portrait',
                  'images': [{'src': 'https://heartside.io/cdn/shop/files/checkout-tile-portrait.png?v=1'}]}]
        with self.assertRaises(ValueError):
            assets.product_image(store, 'portrait_black')
        with self.assertRaises(ValueError):
            assets.product_image(None, 'blanket')

    def test_generated_paths_cannot_escape_local(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaises(ValueError):
                assets.local_path(Path(temporary), '../outside.png')


HOME = Path(growth.HERE)


@unittest.skipUnless(importlib.util.find_spec('PIL'), 'Pillow is required to draw a card')
class CardLookTests(unittest.TestCase):
    """The card look Krish approved from pictures on 25 Dec 2026, drawn in the real Brygada 1918 file."""

    def setUp(self):
        from PIL import Image
        import random
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        root = self.root = Path(self.folder.name)
        (root / 'local').mkdir()
        rng = random.Random(7)
        self.source = {}
        for role in assets.PRODUCT_IMAGES:   # a 4:5 picture, the shape of the store's own gallery pictures
            picture = Image.new('RGB', (40, 50))
            picture.putdata([(rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(2000)])
            path = root / 'local' / (role + '.png')
            picture.resize((800, 1000), Image.Resampling.BICUBIC).save(path)
            self.source[role] = {'path': str(path.relative_to(root))}
        for role, (source, _) in assets.REPO_SOURCES.items():
            path = root / 'local' / (role + Path(source).suffix)
            shutil.copyfile(HOME / source, path)
            self.source[role] = {'path': str(path.relative_to(root))}

    def scenes(self):
        for path in sorted((HOME / 'campaigns').glob('*.json')):
            spec = json.loads(path.read_text())
            for scene in spec['scenes']:
                yield path.stem, scene
            for hook in (spec.get('native_hooks') or {}).values():
                yield path.stem, {**spec['scenes'][0], 'headline': hook}

    def layout(self, marks, size, zoom=1):
        from engine import creative_ui
        return {'profile': creative_ui.REVISION, 'canvas': list(size), 'duration': 0,
                'elements': [{'role': 'background', 'box': [0, 0, *size]}]
                + [{'role': role, 'box': [round(v, 1) for v in media.pushed(box, size, zoom)], **({'text': text} if text else {})}
                   for role, box, text in marks]}

    def test_the_brand_files_are_in_this_repository_with_their_licence(self):
        from PIL import ImageFont
        font = ImageFont.truetype(str(HOME / 'engine/fonts/Brygada1918-wght.ttf'), 40)
        self.assertEqual(font.getname()[0], 'Brygada 1918')
        self.assertEqual([(a['minimum'], a['maximum']) for a in font.get_variation_axes()], [(400, 700)])
        self.assertIn('SIL Open Font License, Version 1.1', (HOME / 'engine/fonts/OFL-Brygada1918.txt').read_text())
        with patch.object(assets, 'PRODUCT_IMAGES', {}):
            manifest = assets.prepare(self.root, 'a' * 40)
        self.assertEqual(set(manifest['assets']), {'logo', 'display_font', 'body_font'})
        for role, (source, rights) in assets.REPO_SOURCES.items():
            record = manifest['assets'][role]
            self.assertEqual(record['sha256'], assets.sha256(HOME / source))
            self.assertEqual((record['source'], record['rights']), (source, rights))
            self.assertEqual(assets.sha256(assets.local_path(self.root, record['path'])), record['sha256'])
        self.assertIn('SIL OFL 1.1', manifest['assets']['display_font']['rights'])

    def test_every_campaign_scene_fits_every_size_without_cutting_a_word(self):
        from engine import creative_ui
        seen = 0
        for name, scene in self.scenes():
            for size in ((1080, 1350), (1000, 1500), (1080, 1920)):
                with self.subTest(campaign=name, headline=scene['headline'], size=size):
                    marks = []
                    image = media.card(self.root, self.source, scene, size, record=marks)   # raises when copy does not fit
                    self.assertEqual(image.size, size)
                    drawn = {role: text for role, _, text in marks if text}
                    self.assertEqual(drawn, {'title': scene['headline'], 'text': scene['text']})
                    if size == (1080, 1920):   # every box inside its region, at the reel's full push-in too
                        for zoom in (1, media.PUSH):
                            self.assertEqual(creative_ui.layout_errors(self.layout(marks, size, zoom))[0], [])
                    else:
                        inset = creative_ui.FEED_INSET
                        for role, box, _ in marks:
                            if role != 'product':
                                self.assertTrue(creative_ui.inside(box, (inset, inset, size[0] - inset, size[1] - inset)), (role, box))
                        if size in creative_ui.FEED:
                            self.assertEqual(creative_ui.layout_errors(self.layout(marks, size))[0], [])
                    seen += 1
        self.assertGreaterEqual(seen, 60)

    def test_the_approved_feed_card_keeps_its_measures(self):
        from PIL import Image
        scene = {'headline': 'Your dog loves you too.', 'text': 'Terrible at shopping, though.', 'asset': 'portrait_white'}
        marks = []
        image = media.card(self.root, self.source, scene, (1080, 1350), record=marks)
        boxes = {role: box for role, box, _ in marks}
        self.assertEqual(boxes['logo'], (878, 70, 1010, 202))
        # The headline is two lines from the margin that stop short of the mark; the line under it is one line.
        self.assertEqual(round(boxes['title'][0]), 70)
        font = media.face(HOME / 'engine/fonts/Brygada1918-wght.ttf', 130)   # the approved break: "Your dog / loves you too."
        self.assertEqual(media.wrap_text(scene['headline'], font, 790, media.HEAD_TRACK, media.WORD_SPACE), ['Your dog', 'loves you too.'])
        self.assertLessEqual(boxes['title'][2], 860)
        self.assertGreater(boxes['title'][3] - boxes['title'][1], 230)
        self.assertLess(boxes['text'][3] - boxes['text'][1], 75)
        self.assertGreaterEqual(boxes['text'][1], boxes['title'][3])
        # Ink, burgundy and cream are the brand's own values.
        colors = {color for _, color in image.crop((0, 0, 870, 430)).getcolors(870 * 430)}
        self.assertTrue({(18, 16, 16), (158, 26, 69), (251, 246, 241)} <= colors)
        # The mark is the official icon, scaled only.
        master = Image.open(HOME / 'docs/brand/official/heartside-icon-master.png').convert('RGB')
        self.assertEqual(image.crop(boxes['logo']).tobytes(), master.resize((132, 132), Image.Resampling.LANCZOS).tobytes())
        # The picture fills the width from its own top edge, scaled evenly, and only its bottom runs off.
        left, top, right, bottom = boxes['product']
        self.assertEqual((left, right, bottom), (0, 1080, 1350))
        self.assertGreater(top, boxes['text'][3])
        whole = Image.open(assets.local_path(self.root, self.source['portrait_white']['path'])).convert('RGB')
        whole = whole.resize((1080, 1350), Image.Resampling.LANCZOS)
        self.assertEqual(image.crop(boxes['product']).tobytes(), whole.crop((0, 0, 1080, 1350 - top)).tobytes())

    def test_a_gift_the_bottom_edge_would_cut_is_shown_whole(self):
        # Until the review of 25 Dec a mug was always drawn whole and smaller: a 703 px panel inside the margins
        # unless its backdrop was one flat tone. That read as a picture pasted on a card, the old look. The mug's
        # place in its picture is now a band (top, bottom); the card shows that band across the full width when it
        # fits under the words, and falls back to a smaller picture only when it does not.
        from PIL import Image
        scene = {'headline': 'Your dog on the morning mug.', 'text': "Painted from your dog's photo.", 'asset': 'mug_black'}
        whole = Image.open(assets.local_path(self.root, self.source['mug_black']['path'])).convert('RGB')
        first, last = media.FEED_KEEP['mug_black']
        self.assertTrue(0 < first < .2 and .8 < last < 1)

        def product(scene, size=(1080, 1350)):
            marks = []
            image = media.card(self.root, self.source, scene, size, record=marks)
            return image, dict((role, box) for role, box, _ in marks)['product']

        long = {**scene, 'headline': 'Your dog loves you too.', 'text': 'A short note from the dog comes in the box.'}
        # A studio picture as the store frames its mugs: one flat backdrop, the gift between 20% and 80% of the way down.
        studio = Image.new('RGB', (800, 1000), (243, 238, 232))
        studio.paste(whole.crop((0, 0, 500, 600)), (150, 200))
        self.assertTrue(media.plain(studio, 0, first) and media.plain(studio, last, 1))
        self.assertFalse(media.plain(studio, 0, .25) or media.plain(studio, .75, 1))
        self.assertFalse(media.plain(whole, 0, first))
        studio.save(assets.local_path(self.root, self.source['mug_black']['path']))

        # The band fits: the picture fills the width, scaled evenly, and the window holds the whole gift.
        image, (left, top, right, bottom) = product(scene)
        self.assertEqual((left, right, bottom), (0, 1080, 1350))
        room = bottom - top
        self.assertGreaterEqual(room, (last - first) * 1350)
        start = round((first + last) * 1350 / 2 - room / 2)
        self.assertTrue(0 < start <= first * 1350 and last * 1350 <= start + room, (start, room))
        self.assertEqual(image.crop((left, top, right, bottom)).tobytes(),
                         studio.resize((1080, 1350), Image.Resampling.LANCZOS).crop((0, start, 1080, start + room)).tobytes())
        image, (left, top, right, bottom) = product(scene, (1000, 1500))   # a pin has the room too
        self.assertEqual((left, right, bottom), (0, 1000, 1500))

        # Longer words leave less room than the band: the picture's backdrop runs to the card's edges and the gift
        # is as large as the room holds its band, still untouched (one even scale and a crop).
        image, (left, top, right, bottom) = product(long)
        room = 1350 - top
        self.assertLess(room, (last - first) * 1350)
        tall = round(room / (last - first))
        self.assertEqual((top, bottom), (481, 1350))
        self.assertEqual(right - left, round(800 * tall / 1000))
        self.assertGreater(right - left, 940)   # the whole picture, contained, would be 695 px wide here
        self.assertLess(right - left, 1080)
        self.assertEqual(left, (1080 - (right - left)) // 2)
        scaled = studio.resize((right - left, tall), Image.Resampling.LANCZOS)
        self.assertEqual(image.crop((left, top, right, bottom)).tobytes(),
                         scaled.crop((0, round(first * tall), right - left, round(first * tall) + room)).tobytes())
        for point in ((4, top + 4), (1075, 1345), (left - 3, 900), (right + 2, 900)):
            self.assertEqual(image.getpixel(point), (243, 238, 232), point)
        self.assertEqual(image.getpixel((4, top - 4)), (251, 246, 241))   # cream above the picture's own top edge

        # A picture framed differently, with the gift outside the recorded band, is never cropped: it is shown
        # whole inside the margins, however much room there is.
        whole.save(assets.local_path(self.root, self.source['mug_black']['path']))
        self.assertIsNone(media.backdrop(whole))
        for words in (scene, long):
            image, (left, top, right, bottom) = product(words)
            self.assertTrue(70 <= left and right <= 1010 and bottom <= 1280)
            self.assertAlmostEqual((right - left) / (bottom - top), whole.width / whole.height, places=2)
            self.assertEqual(image.crop((left, top, right, bottom)).tobytes(),
                             whole.resize((right - left, bottom - top), Image.Resampling.LANCZOS).tobytes())
        # So is a studio picture whose gift reaches past the band: whole, on its own backdrop.
        tall_gift = Image.new('RGB', (800, 1000), (243, 238, 232))
        tall_gift.paste(whole.crop((0, 0, 500, 800)), (150, 100))
        tall_gift.save(assets.local_path(self.root, self.source['mug_black']['path']))
        image, (left, top, right, bottom) = product(scene)
        self.assertEqual(bottom, 1350)
        self.assertAlmostEqual((right - left) / (bottom - top), .8, places=2)
        self.assertEqual(image.crop((left, top, right, bottom)).tobytes(),
                         tall_gift.resize((right - left, bottom - top), Image.Resampling.LANCZOS).tobytes())

        # Two renders in one scene stay side by side, each whole, inside the margins.
        image, (left, top, right, bottom) = product({**scene, 'asset': ['mug_black', 'mug_pink']})
        self.assertTrue(70 <= left and right <= 1010 and bottom <= 1280)
        self.assertAlmostEqual((right - left) / (bottom - top), 2, places=1)

    def test_the_line_under_the_headline_never_ends_on_a_stub(self):
        # Greedy wrapping filled the first line and left "red." or "dog?" alone under it in 54 px burgundy, on five
        # feed cards and six story cards. The same words at the same size on the same number of lines are now
        # broken evenly (Krish, 2 Nov, on a lone word on its own line: "looks shitty").
        font = media.face(HOME / 'engine/fonts/Brygada1918-wght.ttf', 54)
        text = 'Black, dark blue, dark green, pink or red.'
        greedy = media.wrap_text(text, font, 937, media.TEXT_TRACK, media.WORD_SPACE)
        self.assertEqual(greedy, ['Black, dark blue, dark green, pink or', 'red.'])
        even = media.balanced(greedy, font, 937, media.TEXT_TRACK, media.WORD_SPACE)
        self.assertEqual(even, ['Black, dark blue, dark', 'green, pink or red.'])
        self.assertEqual(' '.join(even), text)
        self.assertEqual(media.balanced(['One line.'], font, 937), ['One line.'])
        self.assertEqual(media.balanced(['Two', 'words'], font, 937), ['Two', 'words'])
        width = lambda line, f: media.ink_width(line, f, media.TEXT_TRACK, media.WORD_SPACE)
        seen = wrapped = 0
        for name, scene in self.scenes():
            for size in ((1080, 1350), (1000, 1500), (1080, 1920)):
                calls = []
                real = media.lines_at
                with patch.object(media, 'lines_at', side_effect=lambda *a: (calls.append(a), real(*a))[1]):
                    media.card(self.root, self.source, scene, size)
                under = [a for a in calls if a[6] == media.BURGUNDY]
                self.assertEqual(len(under), 1)
                lines, used = under[0][1], under[0][5]
                self.assertEqual(' '.join(lines), scene['text'])
                seen += 1
                if len(lines) > 1:
                    wrapped += 1
                    with self.subTest(campaign=name, text=scene['text'], size=size):
                        self.assertGreaterEqual(width(lines[-1], used), .35 * width(lines[-2], used), lines)
                        self.assertGreater(len(lines[-1].split()), 1, lines)
                # The headline keeps its words too, and never ends on one stray word either ("Your dog loves you / too.").
                (head,) = [a for a in calls if a[6] == media.INK]
                self.assertEqual(' '.join(head[1]), scene['headline'])
                if len(head[1]) > 1 and len(scene['headline'].split()) > 2:
                    with self.subTest(campaign=name, headline=scene['headline'], size=size):
                        self.assertGreater(len(head[1][-1].split()), 1, head[1])
        self.assertGreaterEqual(seen, 60)
        self.assertGreaterEqual(wrapped, 10)

    def test_a_story_card_never_shows_the_gift_smaller_than_before_this_look(self):
        # Before 25 Dec every story card drew its 4:5 gift 246 px wide, in the box (352, 616, 598, 924). A 96 px
        # headline pushed the picture down and the gift shrank to 214 px on twelve cards. The two-line headline
        # stops at 74 px (64 before), so the picture never starts below y 616.
        narrowest = 10 ** 6
        for name, scene in self.scenes():
            with self.subTest(campaign=name, headline=scene['headline']):
                marks = []
                media.card(self.root, self.source, scene, (1080, 1920), record=marks)
                boxes = dict((role, box) for role, box, _ in marks)
                left, top, right, bottom = boxes['product']
                self.assertGreaterEqual(right - left, 246)
                self.assertLessEqual(top, 616)
                self.assertEqual(bottom, 924)
                title = boxes['title']
                self.assertGreater(title[3] - title[1], 64)   # still larger type than the 64 px it replaced
                narrowest = min(narrowest, right - left)
        self.assertLess(narrowest, 260)

    def test_copy_that_cannot_fit_stops_the_card_instead_of_losing_words(self):
        scene = {'headline': 'Your dog loves you too. ' * 6, 'text': 'Terrible at shopping, though.', 'asset': 'blanket'}
        for size in ((1080, 1350), (1080, 1920)):
            with self.assertRaisesRegex(ValueError, 'does not fit'):
                media.card(self.root, self.source, scene, size)
        with self.assertRaisesRegex(ValueError, 'does not fit'):
            media.card(self.root, self.source, {**scene, 'headline': 'Your dog loves you too.', 'text': scene['headline'] * 2}, (1080, 1350))

    def test_tracked_type_measures_what_it_draws(self):
        from PIL import Image, ImageDraw
        font = media.face(HOME / 'engine/fonts/Brygada1918-wght.ttf', 134)
        image = Image.new('L', (1080, 300), 0)
        box = media.tracked(ImageDraw.Draw(image), (60, 200), 'loves you too.', font, 255, media.HEAD_TRACK, media.WORD_SPACE)
        ink = image.getbbox()
        # The box it returns holds every drawn pixel, and is no more than a side bearing wider.
        self.assertTrue(box[0] <= ink[0] and box[1] <= ink[1] and box[2] >= ink[2] and box[3] >= ink[3], (ink, box))
        for drawn, measured in zip(ink, box):
            self.assertLessEqual(abs(drawn - measured), 5)
        # As wide as the browser drew the approved picture: ink from x 63 to 865 with the pen at 60.
        self.assertLessEqual(abs(ink[0] - 63), 2)
        self.assertLessEqual(abs(ink[2] - 865), 3)
        self.assertGreaterEqual(media.ink_width('loves you too.', font, media.HEAD_TRACK, media.WORD_SPACE), ink[2] - 60 - 1)
        # Tighter letters measure narrower; a font with no weight axis still draws.
        self.assertLess(media.measure('loves you', font, -.05), media.measure('loves you', font))
        plain = media.face(font_path(), 40)
        self.assertGreater(media.measure('loves you', plain), 0)


if __name__ == '__main__':
    unittest.main()
