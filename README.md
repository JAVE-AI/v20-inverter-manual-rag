# V20 变频器故障排查手册检索助手

输入故障码或故障现象，查西门子 V20 手册原文，回答带页码；手册里没有就直接说没找到。

> 只做资料检索，不替代原厂手册和持证人员判断。真正动手前还是要核对原文、按安全规范来。

## 为什么做

变频器报故障的时候，维修的人要在 478 页手册里翻故障码和处理步骤，现场等不起。直接问大模型倒是快，但它可能编——电气的东西编错了是要出事的。所以我想要的是一个中间方案：查得快，但每句话都能追溯到手册哪一页。

## 我做了什么

- 用 PyMuPDF 把手册解析出来，切成 928 段，每段记下所在页码。
- 用 bge-m3 做向量化，检索没上框架，自己用 numpy 写余弦相似度，先把原理搞懂再说。
- 提问时先检索最相关的 3 段原文，再让大模型只照着原文回答，每条结论标注页码；原文里没有，就回答“手册中没找到”，不硬凑。
- 做了个 Streamlit 页面，输入故障码就能查；命令行也能用。
- 自己出了 20 道故障问题跑测试（`tests/questions.md`、`tests/eval.py`），结果在 `tests/eval_result.md`，包括故意问手册里没有的东西，看它会不会编。

## 结果

翻手册变成了问一句、几秒看到原文出处，答案对不对翻到对应页就能核对。换一本手册重新跑一遍切块和向量化就能复用，思路不绑死 V20。

它做不到的也说清楚：只查得到手册里写了的，图和接线示意它读不了；检索没命中时它会说没找到，这时候还是得人去翻。

## 技术栈

Python · PyMuPDF · bge-m3 向量化 · numpy 余弦相似度检索 · 大模型 API（OpenAI 兼容接口）· Streamlit

## 运行方式

手册 PDF 有版权，仓库里没带，需要自己准备一份放到 `data/` 下：

```bash
pip install pymupdf numpy requests streamlit

# 大模型网关走环境变量，不要把真实密钥写进代码或提交到仓库
export LLM_BASE_URL="https://your-gateway.example.com/v1"
export LLM_API_KEY="your-api-key"

# 把 V20 手册 PDF 放到 data/v20_operating_instructions_2017_zh.pdf
python src/ingest.py          # 切块 + 向量化，产出 data/chunks.json、data/vectors.npy
python src/ask.py "变频器报F1过电流怎么排查？"
streamlit run src/app.py      # 网页演示
python tests/eval.py          # 跑 20 题测试
```

独立完成，2026.12。
