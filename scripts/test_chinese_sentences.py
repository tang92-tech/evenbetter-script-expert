# coding: utf-8
import json
from pathlib import Path
import subprocess
import sys
import unittest
from check_scripts import check

class ChineseSentences(unittest.TestCase):
    def issues(self, text):
        return check([{'text':text,'target_seconds':20}])['scripts'][0]['issues']
    def test_boundary(self):
        for count, expected in [(25,False),(30,False),(31,True)]:
            with self.subTest(count=count):
                hits=[x for x in self.issues('针'*count+'。') if x['code']=='chinese_sentence_too_long']
                self.assertEqual(bool(hits),expected)
                if hits:self.assertEqual(hits[0]['severity'],'warning')
    def test_commas_and_newlines_do_not_split(self):
        for separator in ['，','；','\n']:
            self.assertIn('chinese_sentence_too_long',{x['code'] for x in self.issues('针'*16+separator+'料'*15+'。')})
    def test_end_punctuation_splits(self):
        for separator in ['。','？','！']:
            self.assertNotIn('chinese_sentence_too_long',{x['code'] for x in self.issues('针'*16+separator+'料'*15+'。')})
    def test_notes_excluded(self):
        self.assertNotIn('chinese_sentence_too_long',{x['code'] for x in self.issues('## 口播稿\n先看断口。\n## 备注\n'+'针'*31)})
    def test_no_chinese_minimum_long_sentences_or_short_ratio(self):
        codes={x['code'] for x in self.issues('先看断口。再量间隙。把图纸发来。')}
        self.assertFalse({'insufficient_long_sentences','too_many_short_sentences'} & codes)
    def test_english_short_warning_only(self):
        codes={x['code'] for x in self.issues('Check the punch. Look at it. Send the drawing.')}
        self.assertIn('too_many_short_sentences', codes)
        self.assertNotIn('insufficient_long_sentences', codes)
        self.assertTrue(all(x.get('severity') == 'warning' for x in self.issues('Check the punch. Look at it. Send the drawing.') if x['code']=='too_many_short_sentences'))
    def test_warning_cli_exit_zero(self):
        result=subprocess.run([sys.executable,str(Path(__file__).with_name('check_scripts.py')),'-','--target-seconds','8'],input=json.dumps(['针'*31+'。']),capture_output=True,text=True)
        self.assertEqual(result.returncode,0)
        self.assertEqual(json.loads(result.stdout)['scripts'][0]['issues'][0]['severity'],'warning')

if __name__=='__main__':unittest.main()
