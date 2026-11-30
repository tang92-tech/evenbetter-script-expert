"""Synthetic bookkeeping tests only; no customer interview acceptance."""
from pathlib import Path
import tempfile
import unittest
from register_interview import register


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ledger = self.root / 'speaker' / 'index.json'
        self.a = self.root / 'a.txt'
        self.a.write_text('bookkeeping fixture A')
        self.b = self.root / 'b.txt'
        self.b.write_text('bookkeeping fixture B')

    def test_threshold_update_and_no_auto_generation(self):
        self.assertFalse(register(self.ledger, 'test', self.a, 300)['needs_voice_update'])
        self.assertTrue(register(self.ledger, 'test', self.b, 300)['needs_voice_update'])
        self.assertFalse((self.ledger.parent / 'voice-card.md').exists())
        with self.assertRaises(ValueError):
            register(self.ledger, 'test', self.b, mark_updated=True)
        (self.ledger.parent / 'voice-card.md').write_text('test card')
        self.assertFalse(register(self.ledger, 'test', self.b, mark_updated=True)['needs_voice_update'])
        self.b.write_text('bookkeeping fixture B revised')
        self.assertTrue(register(self.ledger, 'test', self.b)['needs_voice_update'])

    def test_copy_and_revision_dont_double_count(self):
        register(self.ledger, 'test', self.a, 300, 'one-recording')
        copy = self.root / 'copy.txt'
        copy.write_bytes(self.a.read_bytes())
        self.assertEqual(register(self.ledger, 'test', copy, 300)['verified_speaking_seconds'], 300)
        self.a.write_text('revised transcript')
        self.assertEqual(register(self.ledger, 'test', self.a, 300, 'one-recording')['verified_speaking_seconds'], 300)

    def test_unknown_duration_and_speaker_isolation(self):
        r = register(self.ledger, 'test', self.a)
        self.assertEqual(r['unknown_duration_recordings'], 1)
        self.assertFalse(r['needs_voice_update'])
        with self.assertRaises(ValueError):
            register(self.ledger, 'someone-else', self.b, 600)

    def test_invalid_duration_does_not_write(self):
        for duration in (-1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                register(self.ledger, 'test', self.a, duration)
        self.assertFalse(self.ledger.exists())


if __name__ == '__main__':
    unittest.main()
