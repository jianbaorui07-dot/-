---
license: apache-2.0
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*
dataset_info:
  features:
  - name: image
    dtype: image
  - name: prompt
    dtype: string
  - name: region
    dtype: string
  - name: category
    dtype: string
  - name: topic
    dtype: string
  splits:
  - name: train
    num_bytes: 2953317713
    num_examples: 2000
  download_size: 2970387971
  dataset_size: 2953317713
task_categories:
- text-to-image
tags:
- art
- image-generation
- diffusion
- aesthetic
size_categories:
- 1K<n<10K
---

# Dataset Card for Moonworks Lunara Aesthetic Dataset

## Sample Images

<table>
  <tr>
    <td><img src="1087_26c5b1c5074d_final.png" width="160"/></td>
    <td><img src="8121_40d16b8ae803_final.png" width="160"/></td>
    <td><img src="2983_51dc2ffd4a33_final.png" width="160"/></td>
    <td><img src="3478_738df647579b_final.png" width="160"/></td>
  </tr>
  <tr>
    <td><img src="3708_a29d1ed22204_final.png" width="160"/></td>
    <td><img src="3753_b392ab836485_final.png" width="160"/></td>
    <td><img src="380_970c896ecd5b_final.png" width="160"/></td>
    <td><img src="4986_7917bbf4703b_final.png" width="160"/></td>
  </tr>
</table>

## Dataset Summary

**paper:** https://arxiv.org/abs/2601.07941

The **Lunara Aesthetic Dataset** is a curated collection of **2,000 high-quality image–prompt pairs** designed for controlled research on **prompt grounding**, **style conditioning**, and **aesthetic alignment** in text-to-image generation.

All images are generated using the **Moonworks Lunara**, a sub-10B parameter model at inference with a novel diffusion mixture architecture and trained with Moonworks CAT method.

The images are paired with **human-refined prompts** and structured labels. The dataset prioritizes **clarity, consistency, and licensing transparency** over scale.

---

<table  
  <tr>
    <td><img src="6349_fe1fd0386a2f_final.png" width="160"/></td>
    <td><img src="6591_6484c34de94f_final.png" width="160"/></td>
    <td><img src="6702_a948aab240a8_final.png" width="160"/></td>
    <td><img src="6721_6fdcc829bf82_final.png" width="160"/></td>
  </tr>
  <tr>
    <td><img src="6733_8279f391438a_final.png" width="160"/></td>
    <td><img src="6768_51f6c97a14e3_final.png" width="160"/></td>
    <td><img src="7120_e4224195d514_final.png" width="160"/></td>
    <td><img src="7132_4b7390930b2d_final.png" width="160"/></td>
  </tr>
</table>

### Dataset Structure

Each sample contains:

| Field | Description |
|------|-------------|
| `image` | Generated image (1024×1024) |
| `prompt` | Descriptive natural-language prompt |
| `region` | Broad regional aesthetic tag |
| `category` | Artistic style or medium |
| `topic` | High-level semantic topic |

### Load from the Hugging Face Hub and save to disk

```python
from datasets import load_dataset

ds = load_dataset("moonworks/lunara-aesthetic")
ds.save_to_disk("./lunara_aesthetic")

print(ds)
```

### Visualize Random Samples (Colab)

The following snippet shows **10 random images** from the dataset, with:

- **Region | Category | Topic** shown above each image
- **Prompt text** shown below each image

This works directly in **Google Colab**.

```python
from datasets import load_dataset
import matplotlib.pyplot as plt
import random
import textwrap
import math

# Parameters
n = 10
cols = 5
rows = math.ceil(n / cols)

# Load dataset
ds = load_dataset("moonworks/lunara-aesthetic")

# Randomly sample n items
indices = random.sample(range(len(ds["train"])), n)
samples = ds["train"].select(indices)

# Create figure
fig, axes = plt.subplots(rows, cols, figsize=(22, 5 * rows))
axes = axes.flatten()

for ax, sample in zip(axes, samples):
    image = sample["image"]
    region = sample.get("region", "unknown")
    category = sample.get("category", "unknown")
    topic = sample.get("topic", "unknown")
    prompt = sample.get("prompt", "")

    ax.imshow(image)
    ax.axis("off")

    # Top metadata
    ax.text(
        0.5, 1.08,
        f"{region} | {category} | {topic}",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9,
        weight="bold",
        clip_on=False
    )

    # Prompt underneath
    wrapped_prompt = "\n".join(textwrap.wrap(prompt, width=45))
    ax.text(
        0.5, -0.22,
        wrapped_prompt,
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=8,
        clip_on=False
    )

# Hide unused axes
for ax in axes[len(samples):]:
    ax.axis("off")

plt.subplots_adjust(top=0.9, bottom=0.05, hspace=0.6, wspace=0.2)
plt.show()

```

## Citation

```bibtex
@misc{wang2026moonworkslunaraaestheticdataset,
      title={Moonworks Lunara Aesthetic Dataset}, 
      author={Yan Wang and M M Sayeef Abdullah and Partho Hassan and Sabit Hassan},
      year={2026},
      eprint={2601.07941},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2601.07941}, 
}
```


---

<!-- ## Dataset Creation

### Curation Rationale

This dataset was created to address common limitations of large-scale web datasets, including noisy captions, unclear licensing, and weak alignment with real prompting behavior.

By using **aesthetic generation with controlled prompts**, the dataset enables reproducible evaluation of **prompt-following and stylistic control**.

---

## Source Data

- Images are generated exclusively by the **Moonworks Lunara** model.
- No external images, scraped content, or real individuals are included.
- Prompts are refined by humans. -->

---

<!-- ## Bias, Risks, and Limitations

- The dataset reflects the **stylistic priors of a single generative model**.
- Regional labels are **coarse stylistic abstractions**, not cultural definitions.
- Limited size favors analysis and benchmarking over generalization.
- Not representative of real-world image or language distributions.

---

## Recommendations

- Use for **controlled experiments and diagnostics**, not population-level claims.
- Combine with other datasets when broader coverage is required.
- Interpret regional and stylistic labels as **experimental controls**. -->