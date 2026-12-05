import json, subprocess, sys
from pathlib import Path
script = Path(__file__).with_name('check_scripts.py')
good = "你有没有遇到过：新换的冲针没冲几下就崩了，整条线停下来等配件？尺寸都量过，明明是合格的。问题多半出在热处理，针看着好好的，一受力就裂。我是小王，我们做冲针二十多年，每一批都留试样打硬度。你的冲针也老崩？把图纸发给我，我帮你找原因。"
choppy = "热处理坏。外观看不出。尺寸能量出来。问题藏在里面。受力就崩刃。内应力没释放。回火不充分。金相有问题。"
data = [{"id": "good", "text": good, "target_seconds": 30}, {"id": "choppy", "text": choppy, "target_seconds": 15}]
out = subprocess.run([sys.executable, str(script), '-'], input=json.dumps(data, ensure_ascii=False), capture_output=True, text=True)
rows = {r['id']: {i['code'] for i in r['issues']} for r in json.loads(out.stdout)['scripts']}
for code in ('choppy_chinese_sentences', 'missing_identity_line', 'too_much_jargon_may_attract_peers', 'missing_contact_action'):
    assert code in rows['choppy'], code
for code in ('choppy_chinese_sentences', 'missing_identity_line', 'too_much_jargon_may_attract_peers', 'missing_contact_action'):
    assert code not in rows['good'], code
print('marketing checks ok')
