# 真人对话怎么接话

先听到对方的话意在哪里收住，再判断下一句是在回应、表示听见，还是主动发起一个新话轮。短促的「对」和笑声可以叠在对方正在说的话里。对方继续说时保留他那句的收尾。完整回复需要让听者听清自己在接哪件事，语气和起音跟着前一句走。 [SmoothConv 的轮次标注说明](https://huggingface.co/datasets/qualialabsAI/SmoothConv)

## 做一轮接话试音

用同一段原声或获准生成的问句「这版封面你已经确认了吗？」作前一句。回复固定为「嗯，确认了。你把带时间码的预览发给小周吧。」同一引擎、声线和采样设置下，第二版加上刚听到的问题和回应意图。 [参考声线和生成入口](cloud-handoff.md#云端第一轮)

```bash
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-turn-audition.json --check
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-turn-audition.json --out-dir auditions/mandarin-turn
```

两条回复等响后接在同一句问话的同一位置。听者先复述说话人确认了什么、下一步交给谁，再回听「嗯，确认了」像不像顺着问题说的。要排查时间窗时，固定选中的回复音频，只移动起点，听前句尾音是否完整。原片里的笑声和同时发声可留在各自的音轨，分别复听关键信息是否清楚。 [听审与对齐](audition.md#听审与返工记录)

## 作者样例的回听位置

从 SmoothConv 发布方的闲聊示例收录两段各 45 秒的双通道原视频。下面的时间相对每段视频开头，按画面里人工标注条的位置读到约 0.1 秒。每行回听点已对照该时刻的字幕和轮次标签。两段均检查了音频解码和通道，供非商业研究及训练参考。 [作者试听](https://qualialabsai.github.io/SmoothConv-DuplexConv/) · [使用条款](https://huggingface.co/datasets/qualialabsAI/SmoothConv#license)

| 作者样例 | 复听位置 | 听什么 |
| --- | --- | --- |
| 闲聊 2 | 0.5–4.2、6.2–8.7、10.2–13.9 秒 | 先听 Ch0 提问及后面的补充，再听 Ch1 以「还好吧」开头的回应。回听整小段，问题与回答之间还有其他标注段。 |
| 闲聊 2 | Ch0 19.2–25.5 秒，Ch1 20.2–22.1 秒 | 两个说话段都标作 `complete`，在这段时间内相互重叠。复听两人的收尾及哪些信息仍能听清。 |
| 闲聊 2 | 25.2–26.9、27.0–27.6、27.9–33.7 秒 | Ch1 说完「我忘放了」，Ch0 短笑应了一声，随后才起一个新的完整话轮。 |
| 闲聊 2 | Ch0 36.5–41.4 秒，Ch1 37.3–37.5 秒 | Ch1 的「对」标作 `backchannel`，落在 Ch0 仍在说话的时间里。 |
| 闲聊 1 | Ch0 27.3–32.3 秒，Ch1 27.5–27.8 和 30.9–31.7 秒 | 同一段话里有两次短笑应声。听 Ch0 在这些声音出现时如何继续说。 |

时间窗供定位，上述片段给导演提示提供语境和节奏参照。每次对照保留前后两句，先让听者理解句意，再处理应声、留白或重叠。索引保留固定版本原视频、SHA-256、通道、标注条位置和字幕回查时间。 [接话语料索引](mandarin-turn-corpus.json)
