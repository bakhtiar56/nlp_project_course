# Lecture 9: tokenization

Study notes on tokenization.

## Introduction
Agents alternate between reasoning steps and tool calls until they can answer. Tokenizers split text into subword units so that rare words are still representable.
Retrieval-augmented generation supplies retrieved passages as additional context. Evaluation on a held-out split estimates how the model generalizes.
Prompt templates fix the instructions so that outputs are easier to parse. Self-attention lets every token attend to every other token in the sequence.
The context window limits how many tokens a model can process in one call. Embeddings map text to dense vectors whose distances reflect semantic similarity.
The transformer block combines multi-head attention, a feed-forward layer and residual connections. Learning-rate warmup avoids unstable updates at the start of training.

## Architecture
Self-attention lets every token attend to every other token in the sequence. The transformer block combines multi-head attention, a feed-forward layer and residual connections.
The context window limits how many tokens a model can process in one call. Tokenizers split text into subword units so that rare words are still representable.
Embeddings map text to dense vectors whose distances reflect semantic similarity. Learning-rate warmup avoids unstable updates at the start of training.
Beam search keeps several candidate sequences while greedy decoding keeps only one. Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.
Retrieval-augmented generation supplies retrieved passages as additional context. Prompt templates fix the instructions so that outputs are easier to parse.
Evaluation on a held-out split estimates how the model generalizes. Agents alternate between reasoning steps and tool calls until they can answer.

## Training
Agents alternate between reasoning steps and tool calls until they can answer. Self-attention lets every token attend to every other token in the sequence.
Learning-rate warmup avoids unstable updates at the start of training. Tokenizers split text into subword units so that rare words are still representable.
Embeddings map text to dense vectors whose distances reflect semantic similarity. Retrieval-augmented generation supplies retrieved passages as additional context.

## Inference
Prompt templates fix the instructions so that outputs are easier to parse. Tokenizers split text into subword units so that rare words are still representable.
Retrieval-augmented generation supplies retrieved passages as additional context. Learning-rate warmup avoids unstable updates at the start of training.
The context window limits how many tokens a model can process in one call. Beam search keeps several candidate sequences while greedy decoding keeps only one.
Self-attention lets every token attend to every other token in the sequence. Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.
Evaluation on a held-out split estimates how the model generalizes. Embeddings map text to dense vectors whose distances reflect semantic similarity.
Agents alternate between reasoning steps and tool calls until they can answer. The transformer block combines multi-head attention, a feed-forward layer and residual connections.

## Evaluation
Evaluation on a held-out split estimates how the model generalizes. The context window limits how many tokens a model can process in one call.
Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset. Learning-rate warmup avoids unstable updates at the start of training.
Tokenizers split text into subword units so that rare words are still representable. Agents alternate between reasoning steps and tool calls until they can answer.

## Exercises
Self-attention lets every token attend to every other token in the sequence. Retrieval-augmented generation supplies retrieved passages as additional context.
The context window limits how many tokens a model can process in one call. Tokenizers split text into subword units so that rare words are still representable.
Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset. Evaluation on a held-out split estimates how the model generalizes.
