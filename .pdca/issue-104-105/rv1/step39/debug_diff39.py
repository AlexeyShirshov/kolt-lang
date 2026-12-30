import difflib
allowed=("resolve_handle","stale_trace","%hnd","%resolve","stale.gen","live.check","define i32 @kolt_resume_token","define i32 @kolt_token_ack_yield","%tok","ret i32 -2147483648","ModuleID")
for label,oldp,newp in [
 ("pre","/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/build/migrationawait.ll","/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step39/build/migrationawait.ll"),
 ("low","/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/build/migrationawait-lowered.ll","/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step39/build/migrationawait-lowered.ll")]:
    a=open(oldp).read().splitlines(); b=open(newp).read().splitlines()
    for ln in difflib.unified_diff(a,b,lineterm=""):
        if (ln.startswith("+") and not ln.startswith("+++")) or (ln.startswith("-") and not ln.startswith("---")):
            s=ln[1:]
            if s.strip() and not any(tok in s for tok in allowed):
                print(label,"OFFENDING:",repr(s))
print("done")
