"""第5步：Streamlit 演示页面
运行：streamlit run src/app.py
"""
import json
import numpy as np
import streamlit as st
from ask import retrieve, answer

st.set_page_config(page_title="V20手册检索助手", page_icon="🔧")
st.title("🔧 V20 变频器故障排查手册检索助手")
st.caption("输入故障码或现象，定位手册原文出处。只做资料检索，不替代原厂手册和持证人员判断。")

@st.cache_resource
def load():
    chunks = json.load(open("data/chunks.json", encoding="utf-8"))
    vectors = np.load("data/vectors.npy")
    return chunks, vectors

chunks, vectors = load()
question = st.text_input("问题", placeholder="例如：变频器报F1过电流怎么排查？")

if st.button("查询") and question:
    with st.spinner("检索手册中..."):
        hits = retrieve(question, chunks, vectors)
        ans = answer(question, hits)
    st.subheader("回答")
    st.markdown(ans)
    st.subheader("原文出处")
    for c, s in hits:
        with st.expander(f"第{c['page']}页（相似度 {s:.3f}）"):
            st.write(c["text"])
