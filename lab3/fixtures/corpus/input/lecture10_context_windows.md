# Lecture 10: context windows and long inputs

Study notes on context windows and long inputs.

## Introduction
Learning-rate warmup avoids unstable updates at the start of training. Self-attention lets every token attend to every other token in the sequence.
Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset. Beam search keeps several candidate sequences while greedy decoding keeps only one.
Retrieval-augmented generation supplies retrieved passages as additional context. Prompt templates fix the instructions so that outputs are easier to parse.
The context window limits how many tokens a model can process in one call. Agents alternate between reasoning steps and tool calls until they can answer.
The transformer block combines multi-head attention, a feed-forward layer and residual connections. Evaluation on a held-out split estimates how the model generalizes.
Embeddings map text to dense vectors whose distances reflect semantic similarity. Tokenizers split text into subword units so that rare words are still representable.

## Architecture
Learning-rate warmup avoids unstable updates at the start of training. The transformer block combines multi-head attention, a feed-forward layer and residual connections.
Self-attention lets every token attend to every other token in the sequence. The context window limits how many tokens a model can process in one call.
Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset. Retrieval-augmented generation supplies retrieved passages as additional context.
Prompt templates fix the instructions so that outputs are easier to parse. Beam search keeps several candidate sequences while greedy decoding keeps only one.

## Training
Self-attention lets every token attend to every other token in the sequence. Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.
Learning-rate warmup avoids unstable updates at the start of training. The context window limits how many tokens a model can process in one call.
Embeddings map text to dense vectors whose distances reflect semantic similarity. Evaluation on a held-out split estimates how the model generalizes.
The transformer block combines multi-head attention, a feed-forward layer and residual connections. Retrieval-augmented generation supplies retrieved passages as additional context.
Agents alternate between reasoning steps and tool calls until they can answer. Beam search keeps several candidate sequences while greedy decoding keeps only one.

## Inference
Prompt templates fix the instructions so that outputs are easier to parse. Embeddings map text to dense vectors whose distances reflect semantic similarity.
Beam search keeps several candidate sequences while greedy decoding keeps only one. The context window limits how many tokens a model can process in one call.
Tokenizers split text into subword units so that rare words are still representable. Self-attention lets every token attend to every other token in the sequence.
Evaluation on a held-out split estimates how the model generalizes. The transformer block combines multi-head attention, a feed-forward layer and residual connections.
Learning-rate warmup avoids unstable updates at the start of training. Agents alternate between reasoning steps and tool calls until they can answer.
Retrieval-augmented generation supplies retrieved passages as additional context. Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.
Compaction summarizes old turns so that a long conversation fits into the context window again.

## Evaluation
Learning-rate warmup avoids unstable updates at the start of training. The context window limits how many tokens a model can process in one call.
Retrieval-augmented generation supplies retrieved passages as additional context. Self-attention lets every token attend to every other token in the sequence.
The transformer block combines multi-head attention, a feed-forward layer and residual connections. Evaluation on a held-out split estimates how the model generalizes.
Tokenizers split text into subword units so that rare words are still representable. Prompt templates fix the instructions so that outputs are easier to parse.
Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset. Agents alternate between reasoning steps and tool calls until they can answer.
Beam search keeps several candidate sequences while greedy decoding keeps only one. Embeddings map text to dense vectors whose distances reflect semantic similarity.

## Exercises
The context window limits how many tokens a model can process in one call. Beam search keeps several candidate sequences while greedy decoding keeps only one.
Retrieval-augmented generation supplies retrieved passages as additional context. Agents alternate between reasoning steps and tool calls until they can answer.
The transformer block combines multi-head attention, a feed-forward layer and residual connections. Tokenizers split text into subword units so that rare words are still representable.
Learning-rate warmup avoids unstable updates at the start of training. Prompt templates fix the instructions so that outputs are easier to parse.
Evaluation on a held-out split estimates how the model generalizes. Embeddings map text to dense vectors whose distances reflect semantic similarity.
Self-attention lets every token attend to every other token in the sequence. Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.
