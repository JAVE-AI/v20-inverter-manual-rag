"""第6步：跑20个测试问题，统计检索命中与回答情况
运行：python tests/eval.py
产出：tests/eval_result.md（逐题记录，人工核对命中/引用后算命中率）
"""
import json, sys
sys.path.insert(0, "src")
import numpy as np
from ask import retrieve, answer

QUESTIONS = [
    "变频器报 F1 过电流，怎么排查？",
    "报 F2 过电压是什么原因，怎么处理？",
    "报 F3 欠电压，先检查什么？",
    "报 F4 变频器过热，怎么处理？",
    "报 F11 电机过热，是电机真过热吗？",
    "报 F41 电机数据识别故障，怎么解决？",
    "报 F71/F72 通讯设定值故障，查什么？",
    "报 F80 模拟量输入信号丢失，怎么排查？",
    "电机不转但变频器没报警，先查什么？",
    "怎么恢复出厂设置？",
    "RS485 / Modbus 通讯参数怎么设置？",
    "加速时间太短导致跳闸，改哪个参数？",
    "减速时报过压，制动电阻怎么选/接？",
    "电机参数（功率、电流、转速）在哪里设置？",
    "怎么用端子控制启停和正反转？",
    "模拟量电位器调速怎么接线和设置？",
    "故障记录在哪里看？怎么清除故障？",
    "变频器风扇不转还能运行吗？",
    "A501 电流限幅报警是什么意思？",
    "断电后多久才能触摸端子？安全注意事项有哪些？",
]

if __name__ == "__main__":
    chunks = json.load(open("data/chunks.json", encoding="utf-8"))
    vectors = np.load("data/vectors.npy")
    lines = ["# 20题测试结果\n"]
    for i, q in enumerate(QUESTIONS, 1):
        hits = retrieve(q, chunks, vectors)
        ans = answer(q, hits)
        pages = ", ".join(f"第{c['page']}页({s:.3f})" for c, s in hits)
        lines.append(f"## {i}. {q}\n检索: {pages}\n回答:\n{ans}\n\n人工核对: Top3命中[ ] 引用正确[ ]\n")
        print(f"{i}/20 完成: {q} -> {pages}")
    open("tests/eval_result.md", "w", encoding="utf-8").write("\n".join(lines))
    print("完成，结果在 tests/eval_result.md")
