# 中文语料与试听成品

## 真人语料

| 来源 | 适合观察 | 发布方的使用说明 |
| --- | --- | --- |
| **EmotionTalk** | 23.6 小时中文即兴对话，约 19,250 句，有七种情绪标注和说话风格描述。按连续轮次找情绪的原因、转折和回应。 | 项目说明为学术用途。 [作者 GitHub](https://github.com/NKU-HLT/EmotionTalk) · [数据页](https://huggingface.co/datasets/BAAI/Emotiontalk) |
| MagicData-RAMC | 180 小时普通话自由对话。有转写，适合找接话、弱读、追问和停顿，用连续轮次看上下文。 | CC BY-NC-ND 4.0。按非商业研究用途处理。 [GitHub 发布者目录](https://github.com/magichub-opensource/Magichub-Awesome-Datasets-and-Competitions) · [录音与条款](https://www.openslr.org/123/) |
| ESD | 选其中普通话真人用同一套句子表演的五种情绪。适合比较同一内容的情绪与轻重，录音是有台词的表演。 | GitHub 仓库为 MIT，音频需按作者要求申请研究许可。 [ESD 官方仓库](https://github.com/HLTSingapore/Emotional-Speech-Data) |
| WenetSpeech4TTS | 约 12,800 小时中文音频与文本，按音质分级。适合找解说、讲述等不同领域的参考。 | 资料卡有 CC BY 4.0 标签，作者访问条款把数据库限于非商业研究和教育，并注明原音频的版权仍归原所有者。 [GitHub 数据集目录](https://github.com/wenet-e2e/WenetSpeech-Family) · [作者访问条款](https://huggingface.co/datasets/Wenetspeech4TTS/WenetSpeech4TTS#terms-of-access) |

## 可以直接试听的成品

- **IndexTTS2 中文情绪对照**。同一句、同一个音色提示有不同情绪权重的试听。适合比较哪些口气变化符合语境。 [GitHub](https://github.com/index-tts/index-tts) · [官方试听](https://index-tts.github.io/index-tts2.github.io/)

- **Breeze TTS 2 中文样例**。先听「Research & News」的克制解说。角色演绎可以听别的场景，再按用途挑对照。 [官方中文试听](https://breezeblue.ai/zh/breeze-tts-2)
- **Qwen3-TTS VoiceDesign**。可以在官方 Demo 输入同一段普通话，按描述生成一条对照。选定的 VoiceDesign 权重卡标为 Apache 2.0。 [GitHub](https://github.com/QwenLM/Qwen3-TTS) · [官方 Demo](https://huggingface.co/spaces/Qwen/Qwen3-TTS) · [模型卡](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign)
- **MOSS-TTS / MOSS-TTSD**。官方仓库有可播放的成品演示。TTSD 适合看双人的接话、抢话和语气衔接。官方 `moss-tts-voice` 是合成调用入口。 [GitHub 演示](https://github.com/OpenMOSS/MOSS-TTS#demo)

## 拿样本做试听

把一个任务的来源限制在真正有帮助的短片段。企业介绍选一个人跟观众解释事情的连续语段。对话选含铺垫和回应的相邻几轮。每条记下来源、时间段、真人录音或合成、说话对象、语义转折与原始使用条款。原始配乐、剪辑和混音情况也一并记录。

把听到的现象转成一条能试的改法。例如「第二句是在回答上一句」，就用同文同声线比较自然连读和有一条转折提示的版本。跨模型试听沿用同一文案并匹配响度，音色或参考样本差异单独标记。同一项目里只把实际听过的候选偏好写入用稿，供下一轮复用。

### 实测过的成品对照

用本 Skill 的节奏脚本检查了两条 Breeze 官网普通话样例。「Research & News」在 10.21–11.44 秒测得约 1.23 秒的低能量间隔。「Web & Periodical」的宝库守护者演绎，在 20.15–22.21 秒测得约 2.06 秒。这两条的文案、角色和表演目标各自不同。遇到长间隔，回到对应的语句检查它承接了什么。等待回应、转场留白和说到一半突然断开的处理方法各不相同。 [样例与稿件](https://breezeblue.ai/zh/breeze-tts-2)
