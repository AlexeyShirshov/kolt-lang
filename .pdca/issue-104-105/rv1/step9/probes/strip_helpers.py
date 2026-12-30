import sys
src=open(sys.argv[1]).read()
i=src.find("define i1 @adapter_coro_done")
j=src.find("\nattributes #0", i)
out=src[:i]+src[j:]
open(sys.argv[2],"w").write(out)
print("helpers_stripped", i, j)
