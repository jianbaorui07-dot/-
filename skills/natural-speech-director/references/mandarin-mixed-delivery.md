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
