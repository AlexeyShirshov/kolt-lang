#!/usr/bin/env python3
"""Step 41 corrective n=2 report corrections (NO timing/product reruns,
kernels/artifacts/results untouched):
1) BASE-2 attribution wording in observation-step41.md (+ table header).
2) Exact allocation boundary statement bound to preserved artifacts +
   inspection log (hash recomputation, nm/objdump/grep on SAVED kernel.o/IR).
3) Denominator clarification in observation + corrected summary log.
Appends corrective section to do-report-step41.md. Raw logs/analysis preserved."""
import hashlib, json, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
LOGS=S41+"/logs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
lines=[]
def run(argv):
    r=subprocess.run(argv,cwd=WT,capture_output=True,text=True)
    lines.append(f"$ {' '.join(argv)}\nexit={r.returncode}\n{r.stdout}{r.stderr}")
    return r
# --- inspection of saved artifacts only ---
for rel in ["src/kernel.ll","src/control.c","host/Program.cs","build/kernel.o",
            "build/libsyncbase.so","build/control","logs/host-timing-1.log",
            "logs/control-timing-1.log","logs/control-timing-2.log",
            "logs/analysis41.json","logs/analysis41-summary.log",
            "logs/host-verify.log","logs/control-verify.log","logs/inspector-host.log",
            "logs/verify-step41.log"]:
    lines.append(f"sha256 {sha(S41+'/'+rel)}  {rel}")
r=run(["nm","-u",S41+"/build/kernel.o"])
r2=run(["nm","-D",S41+"/build/libsyncbase.so"])
r3=run(["grep","-n"," call ",S41+"/src/kernel.ll"])
lines.append(f"ir_call_grep_exit={r3.returncode} (1 = no call instructions in IR)")
r4=run(["bash","-c",f"objdump -d {S41}/build/kernel.o | grep -E '<(malloc|calloc|realloc|free|operator new|operator delete)' | head -20; echo objdump_grep_done"])
und=r.stdout.strip()
lines.append("kernel.o undefined symbols (nm -u): "+("EMPTY (no undefined symbols)" if not und else und))
open(LOGS+"/inspection-n2.log","w",encoding="utf-8").write("\n".join(lines)+"\n")
# --- corrected summary (labels only; values from preserved analysis41.json) ---
A=json.load(open(LOGS+"/analysis41.json"))
calls_per_repeat={"0":200000,"16":50000,"256":8000,"4096":300}
sl=[]
sl.append("CORRECTED SUMMARY (corrective n=2, labels fixed; values identical to preserved logs/analysis41.json sha256 "+sha(LOGS+"/analysis41.json")+")")
sl.append("Denominators: iters/completed_verified_calls_per_rep = CALLS PER REPEAT (kernel calls per repetition).")
sl.append("Repetition counts: managed IL/PInvoke n=31 reps per batch; native-only n=62 rows total (2 process runs x 31 reps) per batch.")
sl.append("Original analysis41.json field completed_verified_calls_per_rep carries repetition counts (31/31/62): labelling error in summary only, preserved unchanged; raw iters column and medians unaffected.")
for b in ["0","16","256","4096"]:
    B=A["batches"][b]; s=B["ns_per_call"]
    sl.append(f"batch={b} calls_per_repeat={calls_per_repeat[b]} repetitions il=31 pinvoke=31 nativeonly=62 (2x31) "
              f"il_med={s['il']['median']:.3f} pinv_med={s['pinvoke']['median']:.3f} nat_med={s['nativeonly']['median']:.3f} "
              f"pinv_minus_nativeonly_est={B['transition_estimate_ns_per_call']:.3f}ns/call interval_q1q3=[{B['transition_interval_q1q3_ns_per_call'][0]:.3f},{B['transition_interval_q1q3_ns_per_call'][1]:.3f}] {B['conclusion']} "
              "(difference of medians of the two call paths incl. PInvoke plumbing and caller-loop differences; NOT isolated CLR transition cost)")
open(LOGS+"/analysis41-corrected-summary.log","w",encoding="utf-8").write("\n".join(sl)+"\n")
# --- observation corrections ---
p=S41+"/observation-step41.md"
t=open(p,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep("Медианы нс/вызов (q1–q3 в analysis41.json), оценка перехода = pinvoke − nativeonly:",
    "Медианы нс/вызов (q1–q3 в analysis41.json), разность медиан P/Invoke-пути и native-only контроля (остаток включает обвязку P/Invoke и различия вызывающих циклов; не изолированная стоимость CLR-перехода):")
rep("| batch | вызовов/rep | IL med | P/Invoke med | native-only med | оценка перехода, нс/вызов | интервал q1/q3, нс/вызов | вывод |",
    "| batch | вызовов на повтор | IL med | P/Invoke med | native-only med | разность медиан P/Invoke−native-only, нс/вызов | интервал q1/q3, нс/вызов | вывод |")
_ls=t.split("\n")
_idx=[k for k,l in enumerate(_ls) if l.startswith("- Интерпретация (наблюдение")]
assert len(_idx)==1, _idx
_ls[_idx[0]]="- Атрибуция (исправлено corrective n=2 по ключу `step41-baseline-overhead-attribution`): оценка batch 0 `+5.943 нс/вызов` есть разность медиан ordinary P/Invoke пути (7.413 нс/вызов) и native-only контроля (1.470 нс/вызов). Этот остаток включает также обвязку P/Invoke (marshaling/stub/проверки перехода рантайма) и различия вызывающих циклов хоста и control-программы; данные компоненты данным сравнением не разделены и в этом дизайне не разделимы, поэтому остаток **не является изолированной стоимостью CLR-перехода**, а характеризует разность двух вызовных путей на этом хосте. Наблюдение: разрешённая разница видна только на пустом вызове (batch 0, ~5.9 нс/вызов в плотном цикле вызовов)."
t="\n".join(_ls)
rep("- Разрешимость: граница определена",
    "- Граница аллокаций (уточнено corrective n=2, evidence-only раунд 1 `step41-kernel-equivalence-allocation`): managed-наблюдение ограничено текущим потоком — счётчики аллокаций и Gen0 читаются до/после таймера и равны нулю во всех 248 managed-измеряемых интервалах; managed-счётчик native-аллокации не видит. Native-измеряемый интервал охватывает только цикл вызовов `batch` между двумя `clock_gettime` в control-программе; сохранённые IR (`src/kernel.ll`, тело `batch` без инструкций `call`) и объектный файл `kernel.o` (инспекция `logs/inspection-n2.log`: неопределённые символы аллокаторов отсутствуют) показывают отсутствие вызовов аллокатора в теле `batch`. Runtime-счётчика native-аллокаций и полного наблюдения native-пути в сохранённых свидетельствах нет; вывод ограничен этой сохранённой границей и не распространяется на аллокации вне тела `batch` или системные/runtime-эффекты.\n- Разрешимость: граница определена")
rep("- native-only контроль: отдельный C-процесс",
    "- Маркировка знаменателей (уточнено corrective n=2): `iters` в сырых строках означает вызовы kernel на один повтор — 200000/50000/8000/300 для batches 0/16/256/4096. Числа `n=31` (IL/P/Invoke) и `62` (объединённый native-only = 2 запуска × 31) в `ns_per_call` исходного `analysis41.json` — количества повторов (repetitions), а поле `completed_verified_calls_per_rep` там содержит именно их, что является ошибкой маркировки сводки (не расчёта; сырые логи дают верные знаменатели). Исправленная сводка с явными метками: `logs/analysis41-corrected-summary.log`; исходный JSON сохранён без изменений.\n- native-only контроль: отдельный C-процесс")
open(p,"w",encoding="utf-8").write(t)
# --- append corrective section to do-report ---
dp=S41+"/do-report-step41.md"
d=open(dp,encoding="utf-8").read()
if "Corrective n=2" not in d:
    d+=("""
## Corrective n=2 (key `step41-baseline-overhead-attribution`; evidence-only round 1 `step41-kernel-equivalence-allocation`)

CHECK r1 (`not accepted`, ses_d4652d135ffe7dQfk0611pVAvL; pinned `check-report-step41-r1.md`): 105-SYNC-BASE-2 unmet by report attribution wording only (first confirmed at n=1, no prior fix); 105-SYNC-BASE-1 unverified (not a confirmed defect) — evidence-only round 1 closed by binding scout observation `step41-kernel-equivalence-allocation-observation.md` (ses_d4650f191ffesVc3DAwTGVrEpt) to frozen artifacts. n=1 snapshots preserved in `n1-snapshots/` before edits (manifest sha256 in status). Corrections (report/summary/verifier bindings only; kernels, artifacts, timing results and raw logs unchanged, no timing reruns): (1) batch0 +5.943 ns/call explicitly = difference of P/Invoke-path and native-only-control medians; residual includes P/Invoke plumbing and caller-loop differences, inseparable in this comparison, not isolated CLR transition cost; batches 16/256/4096 remain INCONCLUSIVE. (2) Allocation boundary stated exactly: managed current-thread counters zero in measured intervals; native measured interval is only the `batch` call loop; preserved IR/object inspection (`logs/inspection-n2.log`: hash recomputation, `nm -u kernel.o`, `nm -D libsyncbase.so`, IR call grep, redump grep) shows no allocator calls in the `batch` body; no runtime native allocation counter or full native-path observation exists in preserved evidence — claim limited to that boundary. (3) Denominator labels clarified: `iters` = calls per repeat (200000/50000/8000/300); n=31 managed reps, 62 native-only rows (2x31) are repetition counts (`logs/analysis41-corrected-summary.log`); original analysis preserved unchanged.
""")
    open(dp,"w",encoding="utf-8").write(d)
print("inspection sha256",sha(LOGS+"/inspection-n2.log"))
print("corrected summary sha256",sha(LOGS+"/analysis41-corrected-summary.log"))
print("observation sha256",sha(p))
print("do-report sha256",sha(dp))
print("nm-u empty:", not und)
