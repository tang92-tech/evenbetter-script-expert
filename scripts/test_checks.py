import json
from pathlib import Path
import subprocess
import sys
import unittest
from check_scripts import check, body, count

class Checks(unittest.TestCase):
    def codes(self,text,target=45):
        return {x['code'] for x in check([{'text':text,'target_seconds':target}])['scripts'][0]['issues']}
    def test_meta_narration(self):
        for phrase in ['换个角度讲这个脚本', '从工厂事实转到采购决定', 'This script uses a writing technique.', 'I would move from that factory fact to the buying decision.']:
            self.assertIn('spoken_meta_narration', self.codes(phrase))
        self.assertNotIn('spoken_meta_narration', self.codes('Turn the pin to check the other side.'))
        self.assertNotIn('spoken_meta_narration', self.codes('## 口播稿\nCheck the pin.\n## 备注\n换个角度'))

    def test_bad_batch(self):
        t='A buyer asked me about pins. I cannot promise a fit. Send me the drawing.'
        r=check([{'id':str(i),'text':t} for i in range(3)])
        self.assertEqual({'repeated_opening','repeated_ending_action'}, {x['code'] for x in r['batch_issues']})
        self.assertIn('spoken_disclaimer',str(r))
    def test_one_disclaimer_is_error(self):
        for phrase in ['We do not know yet','These figures are only an example','not our prices','不冒称真实结果']:
            self.assertIn('spoken_disclaimer',self.codes(phrase))
    def test_notes_excluded(self):
        text='## 口播稿\nMeasure 8.125 mm.\n## 备注\nWe do not know yet.'
        self.assertEqual(body(text),'Measure 8.125 mm.')
        self.assertNotIn('spoken_disclaimer',self.codes(text))
    def test_under_duration(self):
        self.assertIn('under_duration',self.codes('Check the pin.'))
    def test_boundary(self):
        # 45 sec => 105 words, 85% is 89.25: 89 fails, 90 passes this rule.
        self.assertIn('under_duration',self.codes(' '.join(['pin']*89)))
        self.assertNotIn('under_duration',self.codes(' '.join(['pin']*90)))
    def test_over_duration(self):
        self.assertIn('over_duration',self.codes(' '.join(['pin']*106)))
    def test_short_english_no_long_sentence_error(self):
        self.assertNotIn('insufficient_long_sentences',self.codes('Pins fit well. Bushes fit well. Tools fit well.'))
        text=' '.join(['pin']*16)+'. '+' '.join(['bush']*16)+'.'
        self.assertNotIn('insufficient_long_sentences',self.codes(text))
    def test_short_ratio(self):
        self.assertIn('too_many_short_sentences',self.codes('Check this pin. Check this bush. Read that note.'))
    def test_chinese_proxy(self):
        text='这条完整的解释句需要把图纸要求和零件配合位置连在一起才能讲清原因。'*2
        self.assertNotIn('insufficient_long_sentences',self.codes(text))
    def test_ai_phrases_and_contractions(self):
        for text in ["Don't just order.", "We don’t just cut steel."]:
            self.assertEqual(count(text, 'not just'), 0)
        self.assertEqual(count("We are not just a supplier.", 'not just'), 1)
        for phrase in ['help narrow it down', 'in most shops', 'can end up',
                       'may lead to', 'feel free to reach out', '可以帮助您缩小范围',
                       '有可能会导致', '一般来说', '欢迎随时联系']:
            self.assertIn('phrase_hit', self.codes(phrase))

    def test_natural_closing_actions(self):
        for text in ['Use the link in our bio.', 'Try our bio link.',
                     'Leave it in the comments.', 'Drop your material below.',
                     'Comment your specs.']:
            self.assertNotIn('missing_contact_action', self.codes(text))
        self.assertIn('missing_contact_action', self.codes('The dropdown fits.'))

    def test_cli_exit_and_read_only(self):
        tool=Path(__file__).with_name('check_scripts.py')
        r=subprocess.run([sys.executable,str(tool),'-'],input=json.dumps(['We do not know yet.']),capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)['scripts'][0]['issues'][0]['code'],'spoken_disclaimer')
        r=subprocess.run([sys.executable,str(tool),'-'],input='[]',capture_output=True,text=True)
        self.assertEqual(r.returncode,2)

if __name__=='__main__':unittest.main()
