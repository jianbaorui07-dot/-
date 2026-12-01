# 普通话长句停连

长句先按听众要理解的关系分组，例如条件、动作和补充说明。把同一动作的动词与对象、定语与中心词放回完整语组里试读。边界可以由前一音节略收、音高重新起调或短暂留白体现。选择哪种处理，听一次整句后再定。 [普通话焦点、时值与韵律边界](https://discovery.ucl.ac.uk/id/eprint/1527641/)

## 做一轮长句同稿试音

练习稿是「等客户确认最终那版封面，我们再把带时间码的预览发给剪辑同事，免得他们接到两份不一样的文件。」两版固定台词、读法、声线设置与采样参数。项目已有声线时，两版一起使用同一份获准参考音和逐字稿。第二版只补关于条件、动作和原因的语组提示，把「带时间码的预览」及「发给剪辑同事」各自连着说。 [参考声线设置](cloud-handoff.md#云端第一轮)

从仓库根目录检查计划。本机 Breeze 服务可用时，第二条命令生成同稿试听。

```bash
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-prosody-audition.json --check
python -X utf8 skills/natural-speech-director/scripts/breeze-audition.py skills/natural-speech-director/assets/mandarin-prosody-audition.json --out-dir auditions/mandarin-prosody
```

等响后打乱顺序。先请听者复述什么时候发、发什么、发给谁。再回听「带时间码的预览」是否连贯，以及最后的原因是否像接着上一句交代。把听懂内容、听到多余留白和整体自然度各自记下来。若只有自动转写或低能量区间，就先标出要回听的词和时间。 [锁稿与听审记录](audition.md#听审与返工记录)

## 有标注的作者样音

Dai 等人的演示页按字格给出人工韵律标注，标签指向该字之后的边界。`PW`、`PPH` 和 `IPH` 分别对应韵律词、韵律短语和语调短语。本轮选取作者演示的 1、3、8、9 号，涵盖句内短边界、地点语组、短句和无逗号长句。每组有一条真人原音及三条同稿合成，对应作者的三种训练条件。四组的全部 16 条通过解码检查。 [作者演示](https://daisyqk.github.io/Automatic-Prosody-Annotation_w/) · [论文](https://doi.org/10.21437/Interspeech.2022-10005)

| 作者编号 | 复听点 | 真人原声最长句内低能量段 | 原音 |
| --- | --- | --- | --- |
| 1 | 人工 `PW` 落在「现金管理系统」后，回听主语和后文的衔接。 | 0 段达到检测条件 | [真人原音](https://raw.githubusercontent.com/daisyqk/Automatic-Prosody-Annotation_w/db4a3d025a37be6edaf83fdefd391e776375bc6f/ref/01001010012%25ref.wav) |
| 3 | 两处人工 `PPH` 分别跟在地点语组和「我总能遇到」之后。整句听完再核对各处语势。 | 2.55–2.90 秒 | [真人原音](https://raw.githubusercontent.com/daisyqk/Automatic-Prosody-Annotation_w/db4a3d025a37be6edaf83fdefd391e776375bc6f/ref/01001010281%25ref.wav) |
| 8 | 人工 `PPH` 落在「开心地」后，回听修饰语怎样带出动作。 | 0 段达到检测条件 | [真人原音](https://raw.githubusercontent.com/daisyqk/Automatic-Prosody-Annotation_w/db4a3d025a37be6edaf83fdefd391e776375bc6f/ref/01001020033%25ref.wav) |
| 9 | 无逗号的长句标了两处 `PPH`，分别复听原因和说到「脸蛋」后的转接。 | 2.78–3.05 秒 | [真人原音](https://raw.githubusercontent.com/daisyqk/Automatic-Prosody-Annotation_w/db4a3d025a37be6edaf83fdefd391e776375bc6f/ref/01001020067%25ref.wav) |

按现有节奏脚本以 0.14 秒为最短检测长度。1 号和 8 号原声都有人工边界，测到的句内低能量段各为 0。对应的人工标注合成版本分别测到 0.28 秒和 0.18 秒。先把标签当作语组线索，再用原音复听时值、语势和留白。时间区间由波形检测得到，词界从同一录音复听确认。 [节奏脚本](../scripts/delivery-profile.py)

索引保留每组的作者编号、逐字格位置、16 条固定版本原音或合成链接、解码时长和 SHA-256。 [停连语料索引](mandarin-prosody-corpus.json)

## 长段解说怎样接回开头

Emilia2 作者展示的三条中文真人参考，有两条面向听众的解说和一条谈话。发布版经过语音处理，演示页有全文或按说话人拆分的逐字稿。用发布方文字和本地自动转写定位下列窗口。 [作者试听](https://charlesnii.github.io/Emilia2-demo/#samples) · [来源版本与回听位置](mandarin-long-speech-corpus.json)

| 复听位置 | 这次说话做了什么 |
| --- | --- |
| 摩尔纹解说，0.00–24.75 秒 | 先问现象是什么，给听众一句短的安抚，再报定理和举例。6.53–6.99 秒附近从介绍难点转到安抚，8.82–9.35 秒附近结束安抚、回到定理。这两个时段是自动测出的低能量窗口。 |
| 同一解说，166.75–178.75 秒 | 讲了原理和例子之后，主动请听众回想开头的现象，再问具体是怎样解决的。用开头留下的问题带回同一件事。 |
| 内容创作解说，43.00–63.00 秒 | 从介绍资源转到第一种内容形式，再问这种形式为什么适合时间有限的人。开讲具体内容时，把下一小段要回答的问题说清楚。 |
| 力学谈话，4.75–12.25、19.80–30.55 秒 | 前一个人举出芯片，第二个人沿着这个词接话，后来在同一轮解释里穿插短的确认问句。练习时先让关键词接回对方，再说自己的解释。短问后先听其余人有没有接话，避免按标点机械分给新角色。 |

用「你看，杯子外面为什么有水？空气中的水汽碰到冷杯壁，就会变成小水珠。回头看这只杯子，外面的水珠就是这么来的。」练一次完整解说。第一遍照平常讲解说完。第二遍让听众沿着眼前的杯子理解，先把开头的问题问完整，讲清原理，再指回同一只杯子。一个人连着读完三句，让听众复述水珠在哪儿、怎么来的，再听首尾能不能接上。 [原创同稿计划](../assets/mandarin-explanation-callback-audition.json)
