# evenbetter-script-expert（脚本专家）

为外贸工厂做老视频文字包装、采访改稿、短视频选题和中英文口播。版本v1.1.1。老视频可交越南语、西班牙语包装；采访可交中文重录稿、英文字幕、英文念稿与原片可剪候选。

## 三步流程
1. WorkBuddy读营销智脑与账号规划，备料输出可整段复制的[写稿任务单](references/task-brief.md)。
2. 将任务单贴给Codex，用`$evenbetter-script-expert`执行，交脚本.md及真实程序检查印章；也可交给Gemini按便携标准写。
3. WorkBuddy读脚本.md，核对事实与禁用词，列问题，用户确认后写“视频提纲”并记录写稿工具。

## 安装
把[一次装好七个技能的描述词](installation.md)整段复制给Codex，脚本专家是第7个：
`https://github.com/tang92-tech/evenbetter-script-expert`，文件夹名`evenbetter-script-expert`。
也可只对Codex说：“从这个公开仓库安装evenbetter-script-expert，已有同名技能先备份，不动其他技能，检查文件夹最外层有SKILL.md。”用户技能目录通常为`~/.codex/skills/`。需要Python3；检查、印章、采访记账仅用标准库，无第三方运行依赖。安装后下一轮对话调用`$evenbetter-script-expert`。

## WorkBuddy与Gemini
两段客户版描述词在[workbuddy/prompts.md](workbuddy/prompts.md)，将公司简称、出镜人、自己的营销智脑及账号规划链接填进去即可。
写作标准在陪跑知识库公共资料[写作标准（脚本专家 v1.1）](https://evenbetter.feishu.cn/wiki/O94xwVo5aiQpZ1kZ2DscXILanib)；WorkBuddy读这一页，再把标准全文放进任务单，不要求WorkBuddy读仓库，也没有“装写作标准”步骤。该知识库按原有陪跑资料授权阅读；读不到先说明缺项，不开启匿名公开链接代替授权。
Codex装好技能后直接接任务单。Gemini路由以后用[说明](portable/gem-setup.md)补测，稿子标“标准版（未经程序检查）”，不冒充技能印章。

## 文件与检查
[三种脚本模板](templates/)有统一收稿元信息；[采访题库](references/interview-questions.md)含六式各4题；[采访流程](references/interview-rewrite.md)规定忠实原话、事实核验与600秒声音卡门槛；[老视频规则](references/old-video-refresh.md)限定只改文字包装。
运行`python3 scripts/check_scripts.py draft.json --target-seconds 45`检查正文；用`python3 scripts/stamp_script.py 脚本.md --mode new --target-seconds 45`实际检查并盖章。采访用interview，老视频用old-video。退出0为无error（仍可能有warning），1为有error，2为输入失败。印章是带正文哈希和报告的来源线索，不是密码学认证，也不替代公司事实或翻译审查。
中文4字/秒、英文140词/分，完整念稿不足85%、超时、英文两句长句不足、口播免责或元叙述均报错；英文短句比例高、中文单句超过30字提示。中文超过25字主动拆开，一句一层意思，不再要求两句长句。老视频短包装免整篇长句/最低时长门槛，但开头仍查3秒上限。越/西语可读性与翻译须另核，不把词表检查当母语审校。
客户资料、任务单、验收稿与本人声音卡保存在各自工作目录，不进入通用仓库。模拟采访只验证流程，不生成真人经历或真实声音卡。

## 默认声音与许可
默认“工厂老板·实在派”声音卡来自汤九两的公开口播，经授权保留说话方式；英文为新写示范，不是其英文录音。不携带个人课程、业绩或客户经历。自己的采访满10分钟后优先生成和使用本人声音卡。
本项目MIT；第三方借鉴的来源、固定版本、借鉴范围见[NOTICE](NOTICE)，原始MIT许可在third_party。公开默认卡不等于对客户采访或第三方视频全文作再授权。

老视频改造必须先收到人给的口播原话或画面描述，不能只凭链接、标题或封面猜。

## v1.1.0
采访内容层忠实原话，包装层补3个短钩子、相关且有凭证的实力证明和1个动作库结尾。正文缺钩子、缺动作、缺具体实力或原话例子均报错。无相关公司证据只备注，不硬塞；已有原话具体例子可以满足证据检查。程序核对申报片段是否实际位于正文，不能鉴定事实、论证相关性或吸引力；需人工审稿。JSON与Markdown字段见SKILL.md及采访模板。

## v1.1.1
采访实力优先使用出镜人本题原话，没讲到才补公司表有凭证的相关事实；保留原话条件，不把特定订单能力扩为全量承诺。中文一句一层意思，超过25字拆开，保留本人原有口头语气；单句超过30字程序提示。中文长句下限与短句占比提示取消，英文原规则保留。
