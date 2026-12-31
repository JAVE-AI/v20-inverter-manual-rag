"""第4步：提问 -> 检索最像的3块 -> 大模型只根据原文回答并标页码
运行：python src/ask.py "变频器报F1过电流怎么排查？"
"""
import json, sys
import numpy as np
import requests
from config import BASE_URL, API_KEY, EMBED_MODEL, CHAT_MODEL, TOP_K

def embed_one(text):
    r = requests.post(f"{BASE_URL}/embeddings",
                      headers={"Authorization": f"Bearer {API_KEY}"},
                      json={"model": EMBED_MODEL, "input": text}, timeout=60)
    r.raise_for_status()
    return np.array(r.json()["data"][0]["embedding"], dtype=np.float32)

def retrieve(question, chunks, vectors):
    q = embed_one(question)
    # 余弦相似度：向量已归一化，点积即相似度，越大越像
    scores = vectors @ q
    top = np.argsort(scores)[::-1][:TOP_K]
    return [(chunks[i], float(scores[i])) for i in top]

def answer(question, hits):
    context = "\n\n".join(f"[第{c['page']}页] {c['text']}" for c, _ in hits)
    prompt = f"""你是变频器手册检索助手。只根据下面手册原文回答，禁止编造。
要求：1) 每条结论标注出处页码，如（第376页）；2) 原文里没有就回答"手册中没找到"；3) 步骤化、简洁。
手册原文：
{context}

问题：{question}"""
    r = requests.post(f"{BASE_URL}/chat/completions",
                      headers={"Authorization": f"Bearer {API_KEY}"},
                      json={"model": CHAT_MODEL,
                            "messages": [{"role": "user", "content": prompt}]},
                      timeout=120)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "变频器报F1过电流怎么排查？"
    chunks = json.load(open("data/chunks.json", encoding="utf-8"))
    vectors = np.load("data/vectors.npy")
    hits = retrieve(question, chunks, vectors)
    print("=== 检索到的原文 ===")
    for c, s in hits:
        print(f"[第{c['page']}页 相似度{s:.3f}] {c['text'][:120]}...")
    print("\n=== 回答 ===")
    print(answer(question, hits))
