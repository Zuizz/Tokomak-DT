"""Inspection safety and representative real-file checks; no generated data."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from inspect_archives import crc32, safe_target
from inspect_hdf5 import inspect_file


class InspectionTests(unittest.TestCase):
    def test_rejects_archive_path_escape(self):
        for name in ['../outside', '/absolute', 'C:/outside', 'x:stream', '..\\outside']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_target(ROOT / 'data/raw', name)

    def test_regular_member_stays_within_root(self):
        root = ROOT / 'data/raw'
        self.assertTrue(safe_target(root, 'machine/shot.hdf5').is_relative_to(root.resolve()))

    def test_real_shot_schemas(self):
        for machine in ['jtext', 'hl2a', 'cmod']:
            with self.subTest(machine=machine):
                files = sorted(p for p in (ROOT / 'data/raw' / machine).rglob('*.hdf5')
                               if not p.name.startswith('._'))
                self.assertTrue(files, f'Real dataset missing: {machine}')
                record = inspect_file(files[0], ROOT)
                self.assertEqual(record['shot_id'], files[0].stem)
                self.assertFalse(record['issues'])
                self.assertIn('meta/IsDisrupt', record['datasets'])
                self.assertTrue(any(n.startswith('data/') for n in record['datasets']))

    def test_extracted_file_crc_matches_source_manifest(self):
        manifest = json.loads((ROOT / 'artifacts/inventory/cmod_archive.json').read_text())
        member = next(m for m in manifest['members']
                      if m['name'].endswith('.hdf5') and '__MACOSX' not in m['name'])
        self.assertEqual(crc32(ROOT / 'data/raw/cmod' / member['name']), member['crc32'])

    def test_missing_file_fails_without_fallback(self):
        with self.assertRaises(FileNotFoundError):
            inspect_file(ROOT / 'data/raw/missing-shot.hdf5', ROOT)


if __name__ == '__main__':
    unittest.main()
