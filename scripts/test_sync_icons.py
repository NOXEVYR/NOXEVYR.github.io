import importlib.util
import io
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from PIL import Image

spec = importlib.util.spec_from_file_location('icons', Path(__file__).with_name('sync-icons.py'))
icons = importlib.util.module_from_spec(spec)
spec.loader.exec_module(icons)

def image_bytes(color, format='PNG'):
    output = io.BytesIO()
    Image.new('RGBA', (256, 256), color).save(output, format=format)
    return output.getvalue()

class IconSyncTests(unittest.TestCase):
    def fixture(self, folder):
        root = Path(folder)
        (root / 'content').mkdir()
        (root / 'content/projects.json').write_text(json.dumps({'projects': [{'id': 'one', 'icon': 'old.png'}, {'id': 'two', 'icon': 'old2.png'}]}))
        (root / 'content/icon-sources.json').write_text(json.dumps({'one': {'path': 'app.ico'}, 'two': {'path': 'brand.png'}}))
        return root

    def test_largest_ico_frame_and_transparency_survive(self):
        raw = icons.png_bytes(image_bytes((10, 20, 30, 128), 'ICO'))
        with Image.open(io.BytesIO(raw)) as result:
            self.assertEqual(result.size, (256, 256))
            self.assertEqual(result.getpixel((128, 128)), (10, 20, 30, 128))

    def test_pending_icon_is_preserved_without_fetch_or_source_registration(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.fixture(folder)
            path = root / 'content/projects.json'
            data = json.loads(path.read_text())
            pending = {'id': 'unpublished', 'pending': True, 'icon': 'assets/icons/local.svg'}
            data['projects'].append(pending)
            path.write_text(json.dumps(data))
            fetched = []
            def fetch(repo, source):
                fetched.append(repo)
                return image_bytes('blue')
            icons.sync_icons(root, fetch)
            self.assertEqual(fetched, ['one', 'two'])
            self.assertEqual(json.loads(path.read_text())['projects'][-1], pending)

    def test_manual_public_binary_icon_stays_local_without_private_source_fetch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.fixture(folder)
            path = root / 'content/projects.json'
            data = json.loads(path.read_text())
            project = {'id': 'zhiqun', 'closedSource': True, 'releaseSync': 'manual', 'icon': 'assets/icons/zhiqun.png'}
            data['projects'].append(project)
            path.write_text(json.dumps(data))
            fetched = []
            def fetch(repo, source):
                fetched.append(repo)
                return image_bytes('blue')
            icons.sync_icons(root, fetch)
            self.assertEqual(fetched, ['one', 'two'])
            self.assertEqual(json.loads(path.read_text())['projects'][-1], project)

    def test_failed_download_preserves_catalog_and_assets(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.fixture(folder)
            before = (root / 'content/projects.json').read_bytes()
            def fetch(repo, path):
                if repo == 'two':
                    raise OSError('source unavailable')
                return image_bytes('red')
            with self.assertRaises(OSError):
                icons.sync_icons(root, fetch)
            self.assertEqual((root / 'content/projects.json').read_bytes(), before)
            self.assertFalse((root / 'public').exists())

    def test_reviewed_brand_uses_original_vector_during_release_sync(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.fixture(folder)
            raw = b'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"/>'
            digest = hashlib.sha256(raw).hexdigest()
            icon = f'assets/icons/one-{digest[:12]}.svg'
            asset = root / 'public' / icon
            asset.parent.mkdir(parents=True)
            asset.write_bytes(raw)
            sources = root / 'content/icon-sources.json'
            items = json.loads(sources.read_text())
            items['one'] = {'brandAsset': {'sha256': digest}}
            sources.write_text(json.dumps(items))
            fetched = []

            def fetch(repo, path):
                fetched.append((repo, path))
                return image_bytes('red')

            icons.sync_icons(root, fetch)
            catalog = root / 'content/projects.json'
            saved = catalog.read_bytes()
            self.assertEqual(json.loads(saved)['projects'][0]['icon'], icon)
            self.assertEqual(asset.read_bytes(), raw)
            self.assertEqual(fetched, [('two', 'brand.png')])
            asset.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'brand icon'):
                icons.sync_icons(root, fetch)
            self.assertEqual(catalog.read_bytes(), saved)

    def test_changed_art_gets_new_url_and_unchanged_art_is_stable(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.fixture(folder)
            def run(color):
                icons.sync_icons(root, lambda repo, path: image_bytes(color if repo == 'one' else 'blue'))
                return json.loads((root / 'content/projects.json').read_text())['projects']
            first, repeat, changed = run('red'), run('red'), run('green')
            self.assertEqual(first, repeat)
            self.assertNotEqual(first[0]['icon'], changed[0]['icon'])
            self.assertEqual(first[1]['icon'], changed[1]['icon'])
            self.assertTrue((root / 'public' / changed[0]['icon']).is_file())

if __name__ == '__main__':
    unittest.main()
