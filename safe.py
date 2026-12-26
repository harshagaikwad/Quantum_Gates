"""Rebuilds a program from the allowed parts only. Visitors' Python is never executed."""
import re

def rebuild(code):
    with open("runner.js", encoding="utf-8") as f:
        js = f.read()
    head = re.search(r"const HEAD=`(.*?)`;", js, re.S)[1]
    tail = re.search(r"const TAIL=`(.*?)`;", js, re.S)[1]
    code = code.replace("\r\n", "\n")
    # 1. ready-made algorithms must match exactly
    for body in re.findall(r'^"[^"]+":`(.*?)`[,}]', js, re.S | re.M):
        program = body.replace("${HEAD}", head).replace("${TAIL}", tail)
        if code.strip() == program.strip():
            return program
    # 2. gate circuits: every line must be on the allowed list
    if not (code.startswith(head) and code.rstrip().endswith(tail.rstrip())):
        return None
    lines = [l.split("#")[0].strip() for l in code[len(head):code.rindex(tail.rstrip())].split("\n")]
    lines = [l for l in lines if l]
    size = re.fullmatch(r"qc = QuantumCircuit\(([1-3])\)", lines[0]) if lines else None
    if not size or len(lines) > 40:
        return None
    q = f"[0-{int(size[1]) - 1}]"
    num = r"\d{1,2}(?:\.\d{1,6})?"
    allowed = [rf"qc\.(h|x|y|z|s|t|sdg)\({q}\)", rf"qc\.r[xyz]\({num}, {q}\)",
               rf"qc\.u\({num}, {num}, 0, 0\)", rf"qc\.cx\({q}, {q}\)",
               r"qc\.barrier\(\)", r"qc\.measure_all\(\)",
               re.escape('print("Statevector:", Statevector(qc).data.round(3))')]
    if not all(any(re.fullmatch(p, l) for p in allowed) for l in lines[1:]):
        return None
    return head + "\n" + "\n".join(lines) + "\n" + tail
