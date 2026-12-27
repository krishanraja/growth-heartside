"""The reel factory's display face is the file this repository commits, never one from the asset library.

The library is outside git, and every library built before 25 Dec 2026 holds Fraunces.ttf and no Brygada file. If
factory/common.py opened the display face from it, build.py, splice.py and repair_ui.py would stop on import for
every reel kind, chat and caption reels included, until someone rebuilt the library by hand.
"""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1]
FONT = HOME / 'engine/fonts/Brygada1918-wght.ttf'
PROBE = """
import json, sys
sys.path.insert(0, 'factory'); sys.path.insert(0, '.')
import common, build
from PIL import ImageFont
plain = ImageFont.truetype(common.DISPLAY_FONT, 80)
print(json.dumps({'font': common.DISPLAY_FONT, 'name': common.SUPER.getname()[0], 'size': common.SUPER.size,
                  'heavier': common.SUPER.getlength('Your dog') > plain.getlength('Your dog'),
                  'answer': common.display(88).size, 'build': build.display is common.display}))
"""


@unittest.skipUnless(importlib.util.find_spec('PIL'), 'Pillow is required to load the factory')
class FactoryFontTests(unittest.TestCase):
    def test_the_factory_imports_against_a_library_with_no_display_font(self):
        with tempfile.TemporaryDirectory() as folder:
            fonts = Path(folder) / 'fonts'
            fonts.mkdir()
            # A library as it stood before the change: the screen and caption faces, the old display face, no Brygada.
            # The stand-in bytes do not matter here; only the names the factory opens from the library do.
            for name in ('Karla.ttf', 'CourierPrime.ttf', 'Anton.ttf', 'NotoColorEmoji.ttf', 'Fraunces.ttf'):
                shutil.copyfile(FONT, fonts / name)
            for sub in ('renders', 'frames', 'audio'):
                (Path(folder) / sub).mkdir()
            self.assertFalse(list(fonts.glob('Brygada*')))
            run = subprocess.run([sys.executable, '-c', PROBE], cwd=HOME, capture_output=True, text=True,
                                 env={**os.environ, 'HEARTSIDE_ASSETS': folder, 'HEARTSIDE_OUT': folder})
            self.assertEqual(run.returncode, 0, run.stderr[-800:])
            seen = json.loads(run.stdout.strip().splitlines()[-1])
        self.assertEqual(Path(seen['font']), FONT)
        self.assertEqual((seen['name'], seen['size'], seen['answer']), ('Brygada 1918', 80, 88))
        self.assertTrue(seen['heavier'], 'the display line is set at weight 650, heavier than the file opens at')
        self.assertTrue(seen['build'], 'build.py draws the search answer with the same committed face')

    def test_no_factory_file_reads_the_display_face_from_the_library(self):
        for path in sorted((HOME / 'factory').glob('*.py')):
            source = path.read_text(encoding='utf-8')
            self.assertIsNone(re.search(r"F\(\s*['\"](Brygada|Fraunces)", source), path.name)
            self.assertIsNone(re.search(r"LIB[^\n]*fonts[^\n]*(Brygada|Fraunces)", source), path.name)
        sources = json.loads((HOME / 'factory/bank/library-sources.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(sources['fonts']), ['Anton.ttf', 'CourierPrime.ttf', 'Karla.ttf'])
        # The note reel's page loads the face by this name, and hf.py copies the committed file to it.
        page = (HOME / 'factory/hyperframes/note/index.html').read_text(encoding='utf-8')
        self.assertIn('url("assets/fonts/Brygada1918.ttf")', page)
        self.assertIn("os.path.join(ROOT, 'engine', 'fonts', 'Brygada1918-wght.ttf'), os.path.join(build, 'assets', 'fonts', 'Brygada1918.ttf')",
                      (HOME / 'factory/hf.py').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
