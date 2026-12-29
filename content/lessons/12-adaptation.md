title: Prompting, fine-tuning and distillation
group: Quality
summary: Choosing between prompts, retrieval, LoRA and distillation, and proving that the change was worth it.

## Choose the smallest intervention

| Problem | Try first |
|---|---|
| Instructions misunderstood | Clearer prompt and a few examples |
| Missing or changing facts | Retrieval |
| Wrong output shape | Constrained decoding |
| Consistent style, format or a narrow skill | Fine-tuning |
| Good quality but too slow or expensive | Distil to a smaller model |
| Unfamiliar language or domain | Continued pre-training, then fine-tuning |

Fine-tuning teaches behaviour better than it teaches facts. A fact learned that way cannot be cited, permission-checked or easily corrected.

## Prompts as code

Store prompts in version control with an owner, an evaluation and a rollback path. Structure them: role and goal, rules, tools, examples, then variable input. Placing stable text first also lets providers and engines reuse the cached prefix.

*Program design* means splitting a task into model calls and ordinary code. Extracting fields with a model and calculating with code beats asking one prompt to do both. Tools can search for better prompts automatically, but only against an evaluation you trust.

## LoRA

LoRA freezes the original weights and trains a small low-rank update for selected matrices:

```text
W' = W + (α / r) · B · A        A: r × d_in     B: d_out × r
```

For a 4096 × 4096 matrix, full training updates 16.8 million values. LoRA with rank 16 trains `16 × (4096 + 4096) = 131,072`, about 0.8%. **QLoRA** also holds the frozen weights in 4-bit form, which lets larger models train on one GPU.

One base model can serve many adapters at once, which suits per-customer behaviour. Each distinct adapter in a batch adds overhead, so measure it.

## Data decides the result

1. Collect examples that look like production, including refusals and difficult cases.
2. Remove duplicates, personal data and anything you may not use for training.
3. Split by user or document, not by row, so near-copies do not leak into the test set.
4. Train a baseline on a few hundred excellent examples before collecting thousands.
5. Use the exact chat template that inference will use. A mismatch is a common silent failure.

**Preference tuning** such as DPO learns from pairs of better and worse answers. Use it after supervised tuning, when "better" is easier to recognise than to write.

## Distillation

A large teacher produces outputs, or token probabilities, that a smaller student learns to imitate. Filter the teacher's mistakes first, or the student will learn them. Check the teacher's licence and terms: some forbid using outputs to train other models.

## Multilingual work

Evaluate each language separately, because an average hides the weak ones. Use native speakers for judgement, not only translated test sets. Cover **code-switching**, where people mix languages in one sentence, and transliterated text. For low-resource languages, compare three options: answer directly, translate in and out, or retrieve in one language and answer in another. Check tokens per word too, because poor tokenisation makes a language slower and more expensive.

## Prove it

Compare the tuned model with the best prompted baseline on held-out cases. Check general ability and safety as well, since tuning can erode both. Include the full cost: data work, training, serving a custom model, and repeating it all when the base model is replaced.

Q: Product asks to fine-tune the model on our documentation. What do you say?
A: I would ask what is failing. If answers are missing facts, retrieval is better: it updates immediately, gives citations and respects permissions. Fine-tuning could help later with tone or format. I would show both against the same evaluation set.

Q: Your fine-tuned model scores well offline and poorly in production. Why?
A: Likely causes are leakage between training and test data, a different chat template or sampling settings in serving, or training examples that do not resemble real requests. First run the evaluation through the production serving path.

## Practice

Pick a classification task. Measure a prompt, a prompt with examples, and a LoRA adapter on the same held-out set. Include cost and latency in the comparison.
