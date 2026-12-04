import unittest
from check_scripts import check
from stamp_script import units

class Packaging(unittest.TestCase):
    def sample(self):
        return dict(mode='interview',text='先查间隙。她说这次先查看冲针断面，再核对板厚和模具配合位置。收藏这份清单。',hooks=['先查间隙。','先别换料。','崩刃先查哪？'],hook='先查间隙。',closing_action='收藏这份清单。',evidence=['她说这次先查看冲针断面，再核对板厚和模具配合位置'])
    def codes(self,x):
        return {i['code'] for i in check([x])['scripts'][0]['issues']}
    def test_present(self):
        self.assertFalse({'missing_hook','missing_closing_action','missing_concrete_evidence'} & self.codes(self.sample()))
    def test_missing(self):
        for field,code in [('hook','missing_hook'),('closing_action','missing_closing_action'),('evidence','missing_concrete_evidence')]:
            x=self.sample();x.pop(field);self.assertIn(code,self.codes(x))
    def test_notes_cannot_supply_evidence(self):
        x=self.sample();x['evidence']=['备注中的具体例子'];self.assertIn('missing_concrete_evidence',self.codes(x))
    def test_wrong_position(self):
        x=self.sample();x['hook']='先别换料。';self.assertIn('missing_hook',self.codes(x))
        x=self.sample();x['closing_action']='私信我。';self.assertIn('missing_closing_action',self.codes(x))
    def test_microcopy_unaffected(self):
        x=self.sample();x.update(check_scope='microcopy');x.pop('evidence');self.assertNotIn('missing_concrete_evidence',self.codes(x))
    def test_stamp_does_not_bypass(self):
        for x in units('## 中文口播稿\n一条空泛稿。\n## 英文念稿\nAn empty claim.', 'interview',30):
            self.assertTrue({'missing_hook','missing_closing_action','missing_concrete_evidence'} <= self.codes(x))

if __name__=='__main__':unittest.main()
