# Can an action change the next state in the right direction?

[Research request 9](https://github.com/hanzoai/research/issues/9). These seven primary sources cover different parts of an evaluation. Each row starts with a description of the authors' work, followed by a proposed use here. No published performance result was independently reproduced. License links concern code only. Model weights, data and third-party dependencies need separate checks. No external code or weights are bundled.

| Study and primary identifier | Pinned code and root license | Evidence and proposed use |
|---|---|---|
| [pymdp: A Python library for active inference in discrete state spaces](https://doi.org/10.21105/joss.04098) | [source](https://github.com/infer-actively/pymdp/tree/a327f11781336999cbcbde7c2b7df5e0d6f91820) · [MIT](https://github.com/infer-actively/pymdp/blob/a327f11781336999cbcbde7c2b7df5e0d6f91820/LICENSE) | Discrete generative models and inference. Use known transitions as a positive control and freeze the initial belief for both branches. |
| [Mastering Diverse Domains through World Models](https://arxiv.org/abs/2301.04104) | [source](https://github.com/danijar/dreamerv3/tree/e01491fad6434b2245a3b8ca201dd7faedcc458c) · [MIT](https://github.com/danijar/dreamerv3/blob/e01491fad6434b2245a3b8ca201dd7faedcc458c/LICENSE) | DreamerV3 learns a world model and trains through imagined trajectories. Test its one-step dynamics with a fixed encoded history before comparing policy returns. |
| [Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture](https://arxiv.org/abs/2301.08243) | [source](https://github.com/facebookresearch/ijepa/tree/52c1ae95d05f743e000e8f10a1f3a79b10cff048) · [CC BY-NC 4.0](https://github.com/facebookresearch/ijepa/blob/52c1ae95d05f743e000e8f10a1f3a79b10cff048/LICENSE) | I-JEPA predicts latent representations of masked image regions. A frozen encoder needs a separate action head for this task. Report it separately. |
| [V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning](https://arxiv.org/abs/2506.09985) | [source](https://github.com/facebookresearch/vjepa2/tree/204698b45b3712590f06245fbfba32d3be539812) · [MIT with Apache-2.0 exceptions in README](https://github.com/facebookresearch/vjepa2/blob/204698b45b3712590f06245fbfba32d3be539812/LICENSE) | The study uses video pretraining and robot interaction data. Compare its action-conditioned stage against a matched action-blind head with the same history. |
| [Object-Centric Learning with Slot Attention](https://arxiv.org/abs/2006.15055) | [source](https://github.com/google-research/google-research/tree/b58316bfe718ba898b4a6f332624186b17140061/slot_attention) · [Apache-2.0](https://github.com/google-research/google-research/blob/b58316bfe718ba898b4a6f332624186b17140061/LICENSE) | The paper learns object slots. In a multiple-object extension, match slots by the pre-action frame and hold the assignment fixed for both actions. |
| [Avalanche: an End-to-End Library for Continual Learning](https://arxiv.org/abs/2104.00405) | [source](https://github.com/ContinualAI/avalanche/tree/eb075be393e1f458b2c352514ff6c17b5a2c0f4e) · [MIT](https://github.com/ContinualAI/avalanche/blob/eb075be393e1f458b2c352514ff6c17b5a2c0f4e/LICENSE) | The library structures continual-learning experiments. Retest the original action mapping after a reversed-control phase to measure interference. |
| [Tent: Fully Test-time Adaptation by Entropy Minimization](https://arxiv.org/abs/2006.10726) | [source](https://github.com/DequanWang/tent/tree/e9e926a668d85244c66a6d5c006efbd2b82e83e8) · [MIT](https://github.com/DequanWang/tent/blob/e9e926a668d85244c66a6d5c006efbd2b82e83e8/LICENSE) | Tent updates normalization parameters online. Restore model, normalization state and optimizer before each alternative or the evaluation order can leak. |

## Paired evaluation

Run `python actions.py`. The fixture enumerates all 49 ordered pairs of positions on a seven-site ring. The first position is a distractor drawn independently. The second is the current state. Each context has two possible actions, left and right, giving 98 queries. Both labels use modular addition. No training is required. This is a deterministic scoring check, with no sampling uncertainty within this finite set.

| Predictor | Accuracy | Accuracy with swapped actions | Output changes | Both branches correct |
|---|---:|---:|---:|---:|
| Correct | 1 | 0 | 1 | 1 |
| Inverted | 0 | 1 | 1 | 0 |
| Always right | .5 | .5 | 0 | 0 |
| Stay put | 0 | 0 | 0 | 0 |

The inverted predictor changes its output every time and fails every prediction. Sensitivity alone therefore rewards the wrong model. Report paired success and the signed accuracy difference between real and swapped actions. A deterministic history-only predictor cannot get both branches right when their labels differ.

## Affordable next experiment

Generate a visual ring with two distractors and seven cyclic shifts of a color palette. Split by palette, keeping both branches of each history together. Use five training palettes, one for selection and one for testing. Fit equal-width linear heads on the same frozen features with true, constant and shuffled actions. Reset all mutable state per pair. Repeat with five seeds, record the number of trainable parameters and wall time, and bootstrap differences by history within seed. Use the analytic transition as a ceiling. Only evaluate learned heads after they pass the four scoring checks above. The toy experiment does not establish performance in robotics or validate causal reasoning in a trained model.
