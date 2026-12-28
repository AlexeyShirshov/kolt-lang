import pathlib, re, sys, hashlib
p=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step68/final-report-105.md')
t=p.read_text(encoding='utf-8')
def sha(x): return hashlib.sha256(x.encode('utf-8')).hexdigest()
print(f"before sha256={sha(t)}")
def repl(old,new,label):
    global t
    c=t.count(old); print(f"{label}: count={c}")
    if c!=1: print("ABORT"); sys.exit(1)
    t=t.replace(old,new,1)
repl("**425/444 окон с прогрессом**",
     "**425/444 окон со строго засчитанными метками** (не «окон с доказанным положительным прогрессом»: одно окно имеет ровно одну строго засчитанную метку и строгую нижнюю границу **0** итераций, поэтому положительное число итераций доказано не для каждого из 425 окон с метками)",
     "windows-with-counted-marks")
repl("медиана по всем окнам **27",
     "медиана по всем 444 окнам **27", "median-all-444-label")
repl("по окнам с прогрессом **30",
     "по подмножеству из 425 окон со строго засчитанными метками **30", "median-marked-subset-label")
repl("`logs/verify68-summary.log`", "`logs/verify-step68.log`", "section8-log-path")
# assertions: old defective phrases absent
for bad in ["окон с прогрессом", "по окнам с прогрессом", "verify68-summary.log"]:
    c=t.count(bad); print(f"absent-check {bad!r}: {c}")
    if c!=0: print("ABORT bad phrase remains"); sys.exit(1)
for good in ["27 392", "30 208", "425/444 окон со строго засчитанными метками", "logs/verify-step68.log"]:
    print(f"present-check {good!r}: {t.count(good)}")
p.write_text(t,encoding='utf-8')
print(f"after sha256={sha(t)} size={len(t.encode('utf-8'))}")
