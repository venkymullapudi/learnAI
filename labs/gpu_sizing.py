"""First-pass GPU sizing for LLM serving: weights + KV cache -> concurrency."""

GIB = 1024 ** 3


def kv_bytes_per_token(layers, kv_heads, head_dim, bytes_per_value=2):
    return 2 * layers * kv_heads * head_dim * bytes_per_value    # 2 = keys and values


def size(params_b, weight_bits, layers, kv_heads, head_dim, tokens_per_seq,
         gpu_gib=80, gpus=1, mem_fraction=0.90, overhead_gib_per_gpu=2):
    weights = params_b * 1e9 * weight_bits / 8 / GIB
    usable = gpus * (gpu_gib * mem_fraction - overhead_gib_per_gpu)
    free = usable - weights
    per_seq = kv_bytes_per_token(layers, kv_heads, head_dim) * tokens_per_seq / GIB
    return {"weights_gib": round(weights, 1), "kv_free_gib": round(free, 1),
            "kv_gib_per_seq": round(per_seq, 2),
            "max_concurrent": max(0, int(free / per_seq))}


if __name__ == "__main__":
    # Shapes of common dense models: 8B (32 layers) and 70B (80 layers), both 8 KV heads.
    m8 = dict(params_b=8, layers=32, kv_heads=8, head_dim=128)
    m70 = dict(params_b=70, layers=80, kv_heads=8, head_dim=128)
    print("8B  FP16 1 GPU ", size(**m8, weight_bits=16, tokens_per_seq=8192))
    print("70B FP16 1 GPU ", size(**m70, weight_bits=16, tokens_per_seq=8192))
    print("70B FP16 4 GPUs", size(**m70, weight_bits=16, tokens_per_seq=8192, gpus=4))
    print("70B INT4 1 GPU ", size(**m70, weight_bits=4, tokens_per_seq=8192))
