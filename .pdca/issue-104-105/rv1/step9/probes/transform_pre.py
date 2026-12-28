import sys
src=open(sys.argv[1]).read()
mode=sys.argv[2]; dst=sys.argv[3]
if mode=="plainnames":
    src=src.replace("@llvm.coro.begin.p0i8","@llvm.coro.begin").replace("@llvm.coro.free.p0i8","@llvm.coro.free")
elif mode=="notarget":
    src="\n".join(ln for ln in src.splitlines() if not ln.startswith("target ") and not ln.startswith("source_filename"))+"\n"
elif mode=="plainattr":
    # strip attribute group refs on coro declarations (lines with declare ... #N for intrinsics) - crude: remove " #N" at end of declare lines for llvm.coro
    out=[]
    for ln in src.splitlines():
        if ln.startswith("declare") and "llvm.coro" in ln and " #" in ln:
            ln=ln[:ln.rfind(" #")]
        out.append(ln)
    src="\n".join(out)+"\n"
open(dst,"w").write(src)
print(mode,"written",dst)
