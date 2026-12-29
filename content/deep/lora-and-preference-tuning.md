title: Inside LoRA and preference tuning
lessons: 12
summary: Why a low-rank update is enough, how to size and train one, and what DPO optimises.

## The low-rank idea

Fine-tuning changes a weight matrix W by some amount ΔW. LoRA assumes that a useful change can be written as the product of two thin matrices:

```text
ΔW  =  (α / r) ·  B  ·  A
4096×4096        4096×16  16×4096
```

A narrow task needs only a few directions of change, so a small rank often suffices. A starts with random values and B with zeros. The model therefore begins exactly as the original, and training moves it gradually.

## Memory while training

Full fine-tuning with Adam stores weights, gradients and two optimiser values for each parameter. For 8 billion parameters with 16-bit weights and gradients and 32-bit optimiser values, that is about `8 × (2 + 2 + 8) = 96 GB`, before activations.

LoRA needs gradients and optimiser values only for the adapter, which is under 1% of the parameters. The frozen weights take 16 GB, or roughly 4–5 GB in the 4-bit form that QLoRA uses. Activations then dominate, and they depend on batch size and sequence length.

## Choices that matter

| Setting | Starting point | Signs that it is wrong |
|---|---|---|
| Rank | 8–32 | Training loss stays high: try a higher rank |
| Target layers | Attention and feed-forward | Attention alone may underfit |
| Learning rate | Around 1e-4 to 2e-4 | Unstable loss: lower it |
| Epochs | 1–3 | Validation loss rises: stop earlier |

Data quality usually matters more than any of these. Compute loss only on the assistant's part of each example, or the model also learns to imitate users.

## Serving adapters

**Merging** adds ΔW into the weights, so serving has no extra cost, but each variant is a full model. **Keeping it separate** lets one base model serve many adapters in one batch, with a small cost for each. Merging into quantised weights can change results, so evaluate the artefact that you will deploy.

## Preference tuning with DPO

Supervised tuning shows the model a good answer. DPO shows a better and a worse one, and raises the first *relative to* the second:

```text
margin = [log π(better) − log π_ref(better)]
       − [log π(worse)  − log π_ref(worse)]

loss   = −log sigmoid(β · margin)
```

The reference `π_ref` is the model before this stage. It anchors the result. A small β allows larger departures from it.

Watch for these:

- **Length bias.** If better answers tend to be longer, the model learns to be long. Balance length in the data.
- **Pairs that are too easy.** If the worse answer is nonsense, little is learned.
- **Falling likelihood of both answers.** The loss only needs the *gap* to grow. Check the quality of samples, not just the loss.

## Forgetting

Tuning on a narrow task can weaken other abilities, including refusals. Mix in some general examples, prefer a lower rank or fewer steps, and run general and safety evaluations alongside the task one.

## Check yourself

Training loss is excellent, but the served model ignores its new style. What do you check? That the adapter is actually loaded, that the chat template matches training, and that the scaling factor α / r is the same in both places.
