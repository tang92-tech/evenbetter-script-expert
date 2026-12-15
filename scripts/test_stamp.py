import json
import tempfile
from pathlib import Path
import unittest
from stamp_script import stamp, verify
from check_scripts import check

class StampTests(unittest.TestCase):
    def test_microcopy_retains_errors_but_not_long_speech_rules(self):
        good=check([{'text':'Check the shoulder first.','target_seconds':3,'check_scope':'microcopy'}])
        self.assertFalse(good['scripts'][0]['issues'])
        bad=check([{'text':'We do not know yet.','target_seconds':3,'check_scope':'microcopy'}])
        self.assertIn('spoken_disclaimer',str(bad))
    def test_stamp_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/'script.md'
            file.write_text('# Script\n生成工具：Codex（实际使用技能）\n## 口播稿\nWe do not know yet.\n## 备注\nNo spoken material here.\n')
            report=stamp(file,'new',45)
            self.assertGreater(report['error_count'],0)
            self.assertIn('1.5.0', json.dumps(report))
            self.assertEqual(verify(file)['script_sha256'],report['script_sha256'])
            stamp(file,'new',45)
            self.assertEqual(file.read_text().count('<!-- script-expert-stamp -->'),1)
            file.write_text(file.read_text()+'changed')
            with self.assertRaises(ValueError):verify(file)
    def test_portable_draft_cannot_receive_skill_stamp(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/'script.md'
            file.write_text('# Script\n生成工具：Gemini\n标准版（未经程序检查）\n## 口播稿\nCheck the part.')
            with self.assertRaises(ValueError):stamp(file,'new')
            self.assertNotIn('script-expert-stamp',file.read_text())

    def test_bad_mode_sections_fail_before_stamp(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/'script.md';file.write_text('# Script\n## 备注\nNo body.')
            with self.assertRaises(ValueError):stamp(file,'old-video')
            self.assertNotIn('script-expert-stamp',file.read_text())

if __name__=='__main__':unittest.main()
