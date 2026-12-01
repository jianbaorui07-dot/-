# 普通话里的英文词怎么念顺

遇到英文缩写、品牌名、技术词或一句英文引语时，先确定听众需要听清哪个词，再把它放回中文语组里复听。企业介绍优先保证术语能被听众复述。对白还要听英文词说完后，口气能不能接住后面的中文。

## 确认读法和语组

1. **先定怎么念。** 从原稿标出要复听的完整词组。逐字母读的缩写可记作「API 读 A、P、I」。作为一个词念的缩写、品牌名或人名，核对项目给的读音或品牌自有录音。英文短语整体确认，数字和型号按在句中的用途确认。把约定写进读音备注，锁稿字幕保留原写法。 [字幕写法和口播读法](mandarin-delivery.md#字幕写法和口播读法)
2. **按意思连着说。** 「把 Figma 链接发我」是一件事。先试把品牌名和前后的中文一起说。「等 Wi-Fi 稳定了」在交代条件，可以整组说完再转到下一步。英文引语可以随引述意图有一个自然的起落，重点听说完后怎么回到叙述。句内有多个英文词时，分别听每次回到中文的地方。
3. **把可疑处回听到词。** 在完整语组中核对缩写有没有漏字母、专名的重音、后面的助词或否定词有没有丢，以及英文两侧的语气是否接得上。自动转写中的拼写、大小写和分词差异用于定位。回原音确认发音，再决定是否重录整个语组。 [锁稿校对](audition.md#锁稿校对)

## 做一轮同稿试音

练习稿是「请先把 Figma 链接发我。等 Wi-Fi 稳定了，我们再测 API 能不能连上。」两条保留同一份读法及声线描述，第二条只加语组连读的导演提示。要锁定已有声线时，在计划里给两条共用同一份获准参考音和逐字稿。 [云端服务与参考音设置](cloud-handoff.md#云端第一轮)

在仓库根目录检查计划。Breeze 已在本机启动时，用第二条命令生成试听。

```bash
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-mixed-audition.json --check
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-mixed-audition.json --out-dir auditions/mandarin-mixed
```

两条等响并打乱顺序。先听完整段落，请听者复述三个词及对应的动作。再记录哪一处出现多余停顿、字母不清或切回中文时口气断开。听者能辨明信息后，以整段听感决定是否保留连读提示。 [盲听前校准响度](audition.md#盲听前校准响度)

### 咳声过后把英文和接回的中文说完整

Emilia-NV 的英语原始识别输入 `03` 在首句前标了咳声，自动词位约 0.36–0.42 秒已给出第一个词，没有单独报咳声。Emilia2 的中英混用片段 `eb310bc5b8476537_191_000` 把咳声标在没说完整的一次起头和后续陈述之间，约 1.32–1.40 秒有继续说的词位。事件附近的局部识别容易只有一个杂音或标点。先听事件后谁接着说，复核整句再标气口。 [英语原音](https://nvspeech170k.github.io/#asr-demo) · [混用预览](https://charlesnii.github.io/Emilia2-demo/#preview) · [标注和局部量测](mandarin-nonverbal-corpus.json)

用「你等我一下。I can explain. 我先把刚才的顺序说清楚。」练。保留一个短咳的位置变化，在英文起头前用 `(cough)`，或在说完英文回到中文前用 `[咳嗽]`。两条仍是同一份原稿。用发声标记模式核对位置和字，用普通模式复查转写有没有把咳声识别成要念的词。让听者复述英文句及后面的行动，再指出听到的声音是在开口前还是说完后。 [原创同稿](../assets/mandarin-mixed-cough-around-the-english-line-audition.json) · [发声标记校对](mandarin-delivery.md#同稿试音里只加一个声音)

## 样音的复听位置

从 DOTA-ME-CS 采集了 12 条以普通话为主的真人朗读，覆盖五组录音编号，解码合计约 57 秒。每条通过编号对应作者的录制稿，筛选时核过作者的增强样本清单。下面几条可以直接起练。录音用于观察换语位置和听感，数据页保留作者发布的入口。 [论文与录制方法](https://doi.org/10.1007/s12652-026-05119-x) · [原稿表](https://github.com/zifanwei/asr-code-switch/blob/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/recorded_text/short_audio.csv)

| 原稿编号 | 要回听的地方 | 作者原音 |
| --- | --- | --- |
| `VOICE_46` | `DNA replication` 的字母和单词如何接起来，以及说完怎么回到「的报告」。 | [原音](https://raw.githubusercontent.com/zifanwei/asr-code-switch/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/audio/1-100_ID02/VOICE_46.mp3) |
| `VOICE_143` | 同句里先后出现两个英文词组，听两次回到中文时句子是否接着走。 | [原音](https://raw.githubusercontent.com/zifanwei/asr-code-switch/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/audio/100-200_ID01/143.m4a) |
| `VOICE_1103` | 连着前后的中文听 `DJ` 的两字母和整个问句的收尾。 | [原音](https://raw.githubusercontent.com/zifanwei/asr-code-switch/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/audio/1101-1200_ID07/1103.m4a) |
| `VOICE_1222` | 听 `PowerPoint` 和后面的「演示」，再听转折落在什么位置。 | [原音](https://raw.githubusercontent.com/zifanwei/asr-code-switch/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/audio/1201-1300_ID10/VOICE_1222.mp3) |

M5-TTS 的公开示例 092 和 093 各有 M5-TTS、MOSS-TTS-Nano 两条同目标稿的合成。作者给两条使用相同的声线参考，参考录音对应页面上的参考文本。092 复听 `take your time` 和随后中文的衔接，093 逐个复听 `Wi-Fi`、`browser`、`proxy`。 [作者演示](https://aslp-lab.github.io/M5-TTS-Demo-Page/#chinese)

093 的两条成品分别长 6.12 秒和 7.68 秒，最长句内低能量段分别在 3.47–3.81 秒和 4.03–5.18 秒。把单声道试听副本按各自固定增益对齐后，两组内的响度差都在 0.01 LU 以内。先听整段，再从测到的位置回查前后词。这里的时长和低能量段用于定位，具体词界和听感用原音判断。

12 条朗读和 4 条合成的源文件路径、版本、解码时长及 SHA-256 都可回查。朗读的录制稿用 `script_line` 在固定版本的原稿表定位，`focus` 保留复听的原文词组。 [中英混读语料索引](mandarin-mixed-corpus.json)

### 两个英文词组之间怎样把中文接起来

DOTA-ME-CS 的同版录制稿另核对五条真人样音，约 25.63 秒，覆盖四个作者编号组。样本号先对原稿和增强清单，再用自动、指定中文和指定英语三种转写寻找语组位置。 [作者录制稿](https://github.com/zifanwei/asr-code-switch/blob/ab774a8c0dad05e742680b93a63a3d03fbb4444e/data/recorded_text/short_audio.csv) · [样本出处和对照](mandarin-mixed-corpus.json)

| 样音 | 回听的词和后续 |
| --- | --- |
| `VOICE_669` | `board meeting` 约 2.94 秒进入，约 3.78 秒接中文「后的」，约 4.86 秒再到 `action plan`。前一个词组属于条件，后一个词组说明要做的东西。 |
| `VOICE_28`、`VOICE_97` | 两条同编号组的朗读分别用英语说明工具和培训方式。第一条约 1.08 秒出现工具，识别器把品牌写成常见近音词，原稿的工具拼写用来核对。第二条约 2.52 秒用「对」接回要问的影响。 |
| `VOICE_180`、`VOICE_544` | 这两条在英语句子中穿插中文。`180` 用指定中文模式定位「物业管理」全词，后面约 3.60 秒仍接 `meeting`。`544` 的中文对象在三个版本里都出现近音或省写，原稿明确是「中国历史」。 |

练「Board Meeting 结束后，先打开 Action Plan，再把负责人填上。」。第一次交代给熟悉两处名称的同事，第二次交代给第一次要找文件的人。先听完整步骤，再请听者复述什么时机才能打开文件、打开哪一份，以及接下来填哪一栏。 [原创同稿计划](../assets/mandarin-mixed-meeting-and-action-plan-audition.json)

## 英文词进了对话以后是在做什么

先听它是一句里面的一部分、整句的开场，还是单独答了对方一声。三个位置都可以自然出现。用作者转写和完整前后句回查，尤其注意方言自动转写会把外语词写成近音的汉字。以下是已解码的粤语、普通话原录音和影视普通话轨，时间从各样音开头算。 [话里位置与测量](mandarin-mixed-corpus.json)

| 原录音与回听位置 | 排中文时怎么接 |
| --- | --- |
| HKCanCor 闲聊 `d1`，17.00–22.57 秒。约 20.02 秒附近，转写把英语词 `dealer` 写在介绍店铺的一组话里。低能量测量未找到 0.14 秒以上内部间隔。 | 英文词前面已经交代是谁，后面还要说它做什么。按完整信息组保住前后词。 |
| HKCanCor 独白 `m`。约 8.96 秒说同行者时用 `partner`。约 34.16 秒说 `friend`，附近有 33.63–33.91 和 34.87–35.06 秒的低能量段。 | 同一个人说两次英文词时，周围节奏可以不同。听他说完朋友还要解释哪个特点，再处理这个词接住的是哪组信息。 |
| HKCanCor 电台 `r1`，34.45–43.00 秒。先把两种音乐放在一个比较里，再问到由哪支乐队和什么类型来演奏。 | 留住语组里的「邊隊」和 `band`，后句继续问类型。排双人讨论时要听清问的缺口变了没有。 |
| Emilia2 中文节目 `1ed3448d4764381f_D0000`，0.00–4.20 秒。一位开始用 `Hello`，约 0.36 秒已接上中文招呼，约 2.22 秒由另一位接话。 | 先完整招呼同一群听众，再交给下一位介绍自己。让中英连接和实际换人在听感上各有依据。 |
| 《暗色天堂》普通话轨，24.60–32.40 秒。`OK` 在约 24.90 秒，接下来约 27.84 秒起一整句确认的话。 | 先让简短应声确实接到上一句，再打开需要问清的内容。回听谁给了应声、谁接过之后的话。 |

同稿「OK。你把 demo 发到群里，我看完再回你。」用在同伴刚问怎样交文件的场合。第一条依次说出应声、发法和之后会回复。第二条让应声先确认听见，再把「把 demo 发到群里」作为一组清楚交代。回听者应能复述发什么、发在哪里、何时会有回复。用锁稿复查 `OK` 和 `demo`，对批准稿里的拼写和实际念法分别核对。 [原创同稿](../assets/mandarin-mixed-acknowledgment-audition.json) · [锁稿校对](audition.md#锁稿校对)
