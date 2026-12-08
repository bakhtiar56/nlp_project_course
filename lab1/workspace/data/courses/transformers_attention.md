# Course notes: Transformers and self-attention

Self-attention lets each token build its representation from all other tokens.

## Scaled dot-product attention
Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V
- Q, K, V are linear projections of the token embeddings.
- Dividing by sqrt(d_k) keeps the softmax from saturating.

## Multi-head attention
Several heads attend to different subspaces; their outputs are concatenated and projected.

## Positional information
Attention is permutation-invariant, so positions are added via sinusoidal or learned
embeddings, or rotary embeddings (RoPE) in modern LLMs.

## Complexity
Self-attention is O(n^2) in sequence length, which motivates sparse and linear variants.
