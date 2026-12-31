"""第3步：手册切块 -> 向量化 -> 存本地文件
运行：python src/ingest.py
产出：data/chunks.json（每块文字+页码）、data/vectors.npy（每块向量）
"""
import json, re
import fitz  # PyMuPDF
import numpy as np
import requests
from config import BASE_URL, API_KEY, EMBED_MODEL, MANUAL_PDF, CHUNK_SIZE, CHUNK_OVERLAP

def extract_pages(pdf_path):
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        if text:
            pages.append((i, text))
    print(f"共 {len(doc)} 页，提取到文字 {len(pages)} 页")
    return pages

def chunk_pages(pages):
    chunks = []
    for page_no, text in pages:
        text = re.sub(r"\s+", " ", text)
        start = 0
        while start < len(text):
            piece = text[start:start + CHUNK_SIZE]
            if len(piece) > 50:  # 太短的碎片丢弃
                chunks.append({"page": page_no, "text": piece})
            start += CHUNK_SIZE - CHUNK_OVERLAP
    print(f"切成 {len(chunks)} 块")
    return chunks

def embed(texts):
    """批量调用网关向量化接口"""
    vectors = []
    for i in range(0, len(texts), 8):
        batch = texts[i:i + 8]
        r = requests.post(f"{BASE_URL}/embeddings",
                          headers={"Authorization": f"Bearer {API_KEY}"},
                          json={"model": EMBED_MODEL, "input": batch}, timeout=120)
        if r.status_code != 200:
            print("网关报错：", r.status_code, r.text[:300])
        r.raise_for_status()
        vectors.extend(d["embedding"] for d in r.json()["data"])
        print(f"向量化 {min(i+8, len(texts))}/{len(texts)}")
    return np.array(vectors, dtype=np.float32)

if __name__ == "__main__":
    pages = extract_pages(MANUAL_PDF)
    chunks = chunk_pages(pages)
    vectors = embed([c["text"] for c in chunks])
    with open("data/chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)
    np.save("data/vectors.npy", vectors)
    print("完成：data/chunks.json + data/vectors.npy")
