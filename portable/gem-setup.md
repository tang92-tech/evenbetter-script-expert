# 在 Gemini 建一个自己的写稿助手（一页就能上手）

不用 Codex 时，可以直接在个人 Gemini 里建一个专用助手，把 [写作标准 v1.6](writing-standard.md) 放进去就能写同水准的稿子。

1. 电脑打开 https://gemini.google.com 并登录自己的账号。
   - 看到 **Skills** 入口的：点侧边栏 `Customize / 自定义 → Skills → Create → Create manually`。
   - 还是旧版 **Gems** 入口的：点 `设置 → Gems → New Gem / 新建 Gem`。
2. 名字填“工厂脚本专家”，在说明框里把 [便携写作标准（v1.6）](writing-standard.md) 整篇贴进去（原样粘贴，保留事实底线和 3 刀口播润色）。
3. 如果只给自己一家公司用，可以在知识库/附件里上传自家脱敏后的 `company.md`、`markets.md`、`voice.md`、`customer-questions.md`；**如果助手要给多家公司共用，不要把任何客户资料传进公开助手**，每次写稿把这家公司的材料贴在当次任务单里即可。
4. 点保存。先贴一份任务单试跑一次，检查三件事：
   - 开头有没有写“生成工具：Gemini”和“标准版（未经程序检查）”（不能冒充跑过技能印章）；
   - 念起来像不像真老板在车间说话，有没有夹带 `in most shops`、`help narrow it down`、“一般来说”这类客服腔；
   - 公司数字和案例有没有瞎编。
5. 正式用的时候，把 WorkBuddy 备好的任务单整段贴进去；拿到 `脚本.md` 后交回 WorkBuddy 做收稿核对，不让 Gemini 直接发帖或写进知识库。

> Google 官方说明：个人账号的 Gems 自 2026 年 11 月起逐步迁为 Skills，工作/学校账号界面可能略不同，以实际页面为准。
> 参考：[使用 Gems](https://support.google.com/gemini/answer/15146780?co=GENIE.Platform%3DDesktop&hl=en)、[迁移到 Skills 说明](https://support.google.com/gemini/answer/18560919)。
