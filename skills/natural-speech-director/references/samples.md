# 中文语料与试听成品

## 真人语料

| 来源 | 适合观察 | 发布方的使用说明 |
| --- | --- | --- |
| **EmotionTalk** | 23.6 小时中文即兴对话，约 19,250 句，有七种情绪标注和说话风格描述。按连续轮次找情绪的原因、转折和回应。 | 项目说明为学术用途。 [作者 GitHub](https://github.com/NKU-HLT/EmotionTalk) · [数据页](https://huggingface.co/datasets/BAAI/Emotiontalk) |
| MagicData-RAMC | 180 小时普通话自由对话。有转写，适合找接话、弱读、追问和停顿，用连续轮次看上下文。 | CC BY-NC-ND 4.0。按非商业研究用途处理。 [GitHub 发布者目录](https://github.com/magichub-opensource/Magichub-Awesome-Datasets-and-Competitions) · [录音与条款](https://www.openslr.org/123/) |
| ESD | 普通话演员用同一套句子呈现五种情绪。发布页并排放了同一位演员的不同版本，适合先听同稿的变化。 | 完整录音需按作者流程申请，限研究用途。 [ESD 官方仓库](https://github.com/HLTSingapore/Emotional-Speech-Data) · [公开样音](https://hltsingapore.github.io/ESD/download.html) |
| MCAE-SPPS | 普通话演员的平行录音。每条含原词、情绪类别、听者选择比例、情绪强度和时长，可按同人同句做对照。 | OSF 标注 CC BY-NC 4.0，供研究参照。 [数据项目](https://doi.org/10.17605/OSF.IO/9JYZC) · [作者条款](https://creativecommons.org/licenses/by-nc/4.0/) |
| WenetSpeech4TTS | 约 12,800 小时中文音频与文本，按音质分级。适合找解说、讲述等不同领域的参考。 | 资料卡有 CC BY 4.0 标签，作者访问条款把数据库限于非商业研究和教育，并注明原音频的版权仍归原所有者。 [GitHub 数据集目录](https://github.com/wenet-e2e/WenetSpeech-Family) · [作者访问条款](https://huggingface.co/datasets/Wenetspeech4TTS/WenetSpeech4TTS#terms-of-access) |

## 可以直接试听的成品

- **本 Skill 的双人普通话样音**。13 秒同事问答，含确认、意外消息和下一步交接。本轮用 Kokoro 两个内置声线合成并校对锁稿。 [合成 MP3](../assets/mandarin-dialogue-demo.mp3) · [台词与复现办法](mandarin-dialogue-demo.md)
- **本 Skill 的会议进度问答**。约 8 秒的双人合成，带先应答、再交代进度的同稿停连练习。 [合成 MP3](../assets/mandarin-meeting-demo.mp3) · [测量与复现](mandarin-turn-taking.md#同稿练习接过话轮)
- **IndexTTS2 中文情绪对照**。同一句、同一个音色提示有不同情绪权重的试听。适合比较哪些口气变化符合语境。 [GitHub](https://github.com/index-tts/index-tts) · [官方试听](https://index-tts.github.io/index-tts2.github.io/)

- **Breeze TTS 2 中文样例**。先听「Research & News」的克制解说。角色演绎可以听别的场景，再按用途挑对照。 [官方中文试听](https://breezeblue.ai/zh/breeze-tts-2)
- **Qwen3-TTS VoiceDesign**。可以在官方 Demo 输入同一段普通话，按描述生成一条对照。选定的 VoiceDesign 权重卡标为 Apache 2.0。 [GitHub](https://github.com/QwenLM/Qwen3-TTS) · [官方 Demo](https://huggingface.co/spaces/Qwen/Qwen3-TTS) · [模型卡](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign)
- **MOSS-TTS / MOSS-TTSD**。官方仓库有可播放的成品演示。TTSD 适合看双人的接话、抢话和语气衔接。官方 `moss-tts-voice` 是合成调用入口。 [GitHub 演示](https://github.com/OpenMOSS/MOSS-TTS#demo)

- **WeSCon 中文同声线情绪转折**。在页面的同一说话人对照中找中文句子，先看标出的情绪转点，再试听同一句在各合成方法里的衔接。重点听新信息出现时口气怎么变、声线怎么接着说。 [WeSCon 作者试听](https://wangtianrui.github.io/wescon/)
- **TED-TTS 中文连贯演绎试听**。作者把自然度和情绪表达交给听者分别评估。在论文的同一句多情绪任务中，这两项分数的排序有差别。用同样的听审办法分别记录「像在继续跟人说话」和「听到在哪句话转过来了」。 [TED-TTS 中文试听与作者听审结果](https://simon-leong.github.io/TED-TTS-DemoPage/)

## 参考音入选与清洗

企业介绍优先选一个人向观众解释事情的连续语段。对话选带铺垫和回应的相邻几轮。每条记录来源、许可用途、时间段、实际转写、说话人以及真人录音或合成。检查条目和源音是否重复。相同台词由不同人或不同情绪演绎时，保留各自的表演标签。

- **可作声线参考**。获准使用的单人干声，音色稳定，内容和实际转写相符，起音、尾字和气口完整。建立声线时，转写保留录音里实际说出的词、语气词和重复。
- **适合作语气参考**。有配乐、剪辑或多说话人的片段可观察轮次、转折和收句，记录混音和剪辑情况。遇到明显叠人声、断字或失真时，另选单人干声用于合成。
- **需要复听**。转写与音频对不上、标签可疑、头尾缺字或峰值接近满幅时，回到原轨核对。清洗用稿和样本记录时保留原始来源和时间点。

## 拿样本做试听

把听到的现象转成一条能试的改法。例如「第二句是在回答上一句」，就用同文同声线比较自然连读和有一条转折提示的版本。跨模型试听沿用同一文案并匹配响度，音色或参考样本差异单独标记。同一项目里只把实际听过的候选偏好写入用稿，供下一轮复用。

### 实测过的真人对照

用 ESD 发布页的四组普通话样音逐组检查。20 条均可解码。每组各比较五种标示情绪，悲伤版比同组平静版长、短的各有两组。可从第一组和第三组听两种节奏，保留话意和收句作为复听重点。带原文、明确同稿关系和听者标注的记录见 [同稿真人录音里的语速变化](mandarin-emotion.md#同稿真人录音里的语速变化)。 [ESD 公开普通话样音](https://hltsingapore.github.io/ESD/download.html)

### 旁白和对白样音

Fun-CineForge 的九段中文片子和一段英语片子有作者配套原声、说话人和时间字段。另收录 Blender 的三部开放电影以及一段带逐句标注的中文电影混音。可对着上文复听换人应声、同一角色跨镜头、短答纠正误会和留给对方的反应时间。 [看片位置与原创同稿练习](mandarin-screen-dialogue.md)

TMCSPEECH 作者展示页已有十七条带角色与文字的影视原声收录。可回听角色开口的重复、同一场景涉及的不同年份，以及同一个人交代方法、目的和时限的方式。 [一句台词的演法](mandarin-screen-line-reading.md)

DRAMA-Eval 作者展示的五条中文参照提供角色和逐句时间。用影视对白练重复、劝说和接住顾虑，用新闻连线与评论区分发布时统一留白和项目里的接话时间。 [影视演法](mandarin-screen-line-reading.md#情绪起来时把正在说的事留住) · [统一留白的核对](mandarin-turn-taking.md#先核对发布版的固定留白)

MSU-Bench 的《大明王朝1566》影像及两条其他中文电影原声有角色段落或参考音频。用于回看追问所指的信息如何改变、短声何时让话轮过渡到实质回应。 [追问、短声和回应](mandarin-screen-dialogue.md#追问里被问到的究竟是哪件事)

Emilia2 作者展示的三条普通话真人参照带整段转写，涵盖技术解说和两人谈话。回听讲解如何请观众回想开头的问题，以及谈话另一方如何接回原词。 [长段解说的回听与同稿练习](mandarin-prosody.md#长段解说怎样接回开头)

StoryTTS 的第二部分第四组同时有叙述和角色的多轮接话。作者为同一目标台词提供真人原声经声码器重建的参照，以及不同训练配置下的合成。用本 Skill 在四条样音上测到下面的回听窗口。 [StoryTTS 作者试听](https://goarsenal.github.io/StoryTTS/)

| 同一稿件的版本 | 全段时长 | 最长低能量区间 |
| --- | --- | --- |
| 真人原声重建 | 8.22 秒 | 1.96–3.05 秒 |
| 基础合成 | 6.32 秒 | 3.81–4.54 秒 |
| 加入场景标注 | 6.96 秒 | 1.67–2.61 秒 |
| 合用五类表达标注 | 7.59 秒 | 1.61–2.79 秒 |

回听时把区间对回目标词句，再标注是叙述转进对白、人物换话，还是句内气口。另一组从叙述转到「当心呐」的样音也能用来做这项练习。作者另请 20 位普通话母语听者评价样音。在作者的评测中，基础模型均分 3.88，仅加入场景标注的模型 3.90，五类表达标注合用后是 4.09。各配置分别训练，试听说明里可沿用「交代谁在说、在做什么、接住哪句话」这一做法，再重新核对实际引擎的反应。 [StoryTTS 论文第四节](https://arxiv.org/html/2404.14946#S4)

CEAEval 作者页面的第二个案例提供对话上文与真人目标音频，原研究的语境贴合度为 4.0/5。试着在听前先看人物怎样开口安慰对方，再判断目标句如何接住上文。 [CEAEval 作者案例](https://wangtianrui.github.io/ceaeval/)

另核验了该页第一和第三个案例的真人目标音频。先看下一句在回应对方的反应，还是沿着上一句追问同一个词。 [语境、评分与复听位置](mandarin-emotion.md#先确认问句接住了哪件事)

### 中文语气词和气口样音

Emilia-NV 公开页有普通话录音的标注和模型识别结果。作者的换气例有三处标注，其中一个识别结果只报了两处。另一个录音的最后一声咳嗽被某个识别结果写成了笑。用原录音和标注核对发生了什么，再根据前后词判断它在帮听众做什么。 [Emilia-NV 作者样音与标注](https://nvspeech170k.github.io/)

复测了该页三条普通话录音和六条合成。对同一条短句换气示例，三种合成的低能量区间分别是 CV2@Emilia-NV 2.56–3.36 秒、CV@Emilia-NV 1.16–1.42 秒、Ints 1.26–1.68 秒。把相邻词一起回听，再在对应时刻确认听到的是吸气、留白或句尾的弱音。样音及标签用作研究听审参照。

### 多音字的中文标注与样音

作者修订后的 CPP 测试文件共有 8,935 条，其中「还、行、得、重」各有 20 条。还的标注为 hai2 19 条、huan2 1 条。行的标注为 hang2 2 条、xing2 18 条。得的标注为 de2 17 条、de5 3 条。重的标注为 chong2 7 条、zhong4 13 条。在这 80 条里，如果每个字一律选它最多的标注，只能对 67 条，比如会错过「归还」和「银行」的读法。CVTE-Poly 训练文件另能查到「同行」的 hang2 和 xing2 标注。用词义选择读法，再用 [同句两读的中文试题](mandarin-delivery.md#听同一句里两种读音) 检查。 [中文多音字训练和测试数据](https://github.com/NewZsh/polyphone)

M5-TTS 作者的普通话停连示例 196 的目标稿里有括号内的补充说明和「重新启动」。M5-TTS 与 MOSS-TTS-Nano 的两条样音均已解码，时长分别约 5.88 秒和 6.00 秒。听完整语组时留意设备定语、括号说明和「重新启动」的衔接。样音用于听辨练习。 [M5-TTS 中文样例](https://aslp-lab.github.io/M5-TTS-Demo-Page/#chinese)

### 中英混读的原录音和合成对照

DOTA-ME-CS 的 12 条真人朗读可按原稿编号回听，涵盖英文缩写、品牌名和句内多次换语。M5-TTS 演示里的 092 和 093 各有两条同稿合成，可用来练习定位不同版本的停连。全部 16 条通过解码检查。 [样音、出处和复听位置](mandarin-mixed-delivery.md#样音的复听位置)

### 有人工语组标注的普通话样音

Dai 等人的试音页有真人原录音、逐字韵律标注和三种条件的同稿合成。选了四组并核验 16 条录音，用于观察长定语、逗号和无逗号长句中的语组边界。 [复听位置与固定版本索引](mandarin-prosody.md#有标注的作者样音)

### 真人对话里的换人、短应与重叠

SmoothConv 公开示例的两段闲聊和一段教学对话均已解码为双通道音频。按作者人工标注和字幕核对了七个窗口，涵盖问答、短笑、同说、抢答和承接答句的追问。 [原音位置与接话练习](mandarin-turn-taking.md#作者样例的回听位置)

MS-Bench 示例 1 和 8 来自 AISHELL-4 和 AliMeeting 现场会议录音。按原音和作者逐句标注核对了三个窗口，能听到请人开口、问题中途短应和多条话题并行。 [会议回听位置](mandarin-turn-taking.md#会议里的短应和接过话轮)

MS-Bench 的车内闲聊、电影播客和直播谈话带有逐人标注，可复听说出旧判断后怎样改口、短应之后谁继续讲，以及怎样接住刚引入的新对象。 [三种现场会话的复听位置](mandarin-turn-taking.md#真实聊天里的改口和换话题)

WenetSpeech-Chuan 和 WenetSpeech-Yue 的作者页共解码核对 34 条四川话和粤语原录音，选取 9 条带转写的片段供复听。练习包含直播重复、影视评述、有声书转述及同一位讲解者的两段话。 [方言回听与锁稿](regional-delivery.md)

### 同稿问句的语境与标点

结合真人对话中的确认请求标注和作者的同字词试音，核对问意、句尾声调和停连。201、202 两个示例的参考音校验值一致，合成音频的低能量区间可按索引回听。 [问句样音与测量](mandarin-question-intent.md#作者样音与停连)

### 实测过的成品对照

用本 Skill 的节奏脚本检查了两条 Breeze 官网普通话样例。「Research & News」在 10.21–11.44 秒测得约 1.23 秒的低能量间隔。「Web & Periodical」的宝库守护者演绎，在 20.15–22.21 秒测得约 2.06 秒。这两条的文案、角色和表演目标各自不同。遇到长间隔，回到对应的语句检查它承接了什么。等待回应、转场留白和说到一半突然断开的处理方法各不相同。 [样例与稿件](https://breezeblue.ai/zh/breeze-tts-2)
