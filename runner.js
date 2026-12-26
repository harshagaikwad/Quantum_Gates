const HEAD=`from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator
`;
const TAIL=`
sim = AerSimulator()
counts = sim.run(transpile(qc, sim), shots=1024).result().get_counts()
print("Counts (qubit 0 is the rightmost bit):", counts)

qc.draw("mpl").savefig("1_circuit.png", bbox_inches="tight")
plot_histogram(counts).savefig("2_histogram.png", bbox_inches="tight")
`;
function program(n,ops){return `${HEAD}
qc = QuantumCircuit(${n})
${ops.join("\n")}
print("Statevector:", Statevector(qc).data.round(3))
qc.measure_all()
${TAIL}`}
const ALGORITHMS={
"Grover search":`${HEAD}
# Find the marked item 11 among 4
qc = QuantumCircuit(2)
qc.h([0, 1])
qc.cz(0, 1)          # oracle: mark 11
qc.h([0, 1])         # diffuser
qc.x([0, 1])
qc.cz(0, 1)
qc.x([0, 1])
qc.h([0, 1])
qc.measure_all()
${TAIL}`,
"Shor (factor 15)":`${HEAD}from qiskit.circuit.library import QFTGate
from fractions import Fraction
from math import gcd

# Compiled demo for N = 15, a = 7
qc = QuantumCircuit(8, 4)
qc.h(range(4))
qc.x(4)
for c in range(4):
    for _ in range(2 ** c):      # controlled multiply by 7 mod 15
        qc.cswap(c, 4, 5)
        qc.cswap(c, 5, 6)
        qc.cswap(c, 6, 7)
        for t in range(4, 8):
            qc.cx(c, t)
qc.append(QFTGate(4).inverse(), range(4))
qc.measure(range(4), range(4))
${TAIL}
for bits in counts:
    r = Fraction(int(bits, 2) / 16).limit_denominator(15).denominator
    if r % 2 == 0:
        f = [gcd(7 ** (r // 2) - 1, 15), gcd(7 ** (r // 2) + 1, 15)]
        print(bits, "-> period", r, "-> factors", f)
`,
"Simon":`${HEAD}
s = "11"             # hidden string (try 10 or 01)
n = len(s)
bits = s[::-1]
qc = QuantumCircuit(2 * n, n)
qc.h(range(n))
for i in range(n):   # oracle with f(x) = f(x XOR s)
    qc.cx(i, n + i)
j = bits.find("1")
for i in range(n):
    if bits[i] == "1":
        qc.cx(j, n + i)
qc.h(range(n))
qc.measure(range(n), range(n))
${TAIL}
print("Every result y satisfies y.s = 0 (mod 2)")
`,
"Bernstein-Vazirani":`${HEAD}
s = "101"            # secret string
n = len(s)
qc = QuantumCircuit(n + 1, n)
qc.x(n)
qc.h(range(n + 1))
for i, bit in enumerate(s[::-1]):
    if bit == "1":
        qc.cx(i, n)
qc.h(range(n))
qc.measure(range(n), range(n))
${TAIL}`};
const el=id=>document.getElementById(id);
function clearOutput(){el("out").textContent="";el("img").replaceChildren()}
el("run").onclick=async()=>{clearOutput();el("run").disabled=true;el("out").textContent="Running…";
 try{const r=await (await fetch("/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:el("code").value})})).json();
  el("out").textContent=r.output;
  el("img").replaceChildren(...(r.images||[]).map((d,i)=>Object.assign(new Image(),{src:"data:image/png;base64,"+d,alt:i?"Histogram":"Circuit"})))}
 catch{el("out").textContent="No reply from the server. Check that python app.py is running."}
 el("run").disabled=false};
