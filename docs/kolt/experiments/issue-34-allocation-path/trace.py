import os
import re
import gdb

def cmd(s):
    gdb.execute(s)

def reg(s):
    return int(gdb.parse_and_eval("$" + s))

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def stop_at(address):
    bp = gdb.Breakpoint(f"*{address:#x}", type=gdb.BP_HARDWARE_BREAKPOINT, temporary=True)
    bp.thread = gdb.selected_thread().global_num
    cmd("continue")
    require(reg("pc") == address, "unexpected stop")

def trace():
    cmd("set disable-randomization off")
    cmd("set breakpoint pending on")
    cmd("set disassembly-flavor intel")
    marker = gdb.Breakpoint("allocation_probe_marker")
    cmd("run")
    require(int(gdb.parse_and_eval("stage")) == 10, "expected control before target")
    control = int(gdb.parse_and_eval("elements"))
    print(f"CONTROL_BEFORE elements={control:#x}")
    cmd("continue")
    require(int(gdb.parse_and_eval("stage")) == 1, "expected target rendezvous")
    thread = gdb.selected_thread().global_num
    pid = gdb.selected_inferior().pid
    path = f"/tmp/perf-{pid}.map"
    with open(path) as f:
        target, = [line for line in f if "Program::Target(" in line]
    print(f"JIT_MAP pid={pid} thread={thread} {target.strip()}")
    pc, length, symbol = target.split(maxsplit=2)
    start, end = int(pc, 16), int(pc, 16) + int(length, 16)
    ins = gdb.selected_frame().architecture().disassemble(start, end - 1)
    for line in ins:
        print(f"{line['addr']:#x} {line['asm']}")
    idx, = [i for i, line in enumerate(ins[:-1])
            if re.search(r"\bmov\s+esi,0x1000\b", line["asm"]) and
            ins[i + 1]["asm"].startswith("call")]
    call, resume = [line["addr"] for line in ins[idx+1:idx+3]]
    stop_at(call)
    require(reg("rsi") == 4096, "unexpected allocation count")
    stack = reg("rsp")
    print(f"TARGET_CALL pc={call:#x} native_offset={call-start:#x} length={reg('rsi')} return={resume:#x}")
    for i in range(48):
        if reg("pc") == resume:
            break
        print(f"EXEC {i} rax={reg('rax'):#x} rdx={reg('rdx'):#x}")
        cmd("x/i $pc")
        cmd("si")
    if reg("pc") != resume:
        print("COLLECTOR_SYMBOLS")
        cmd("info functions GCHeap::Alloc")
        gc = int(gdb.parse_and_eval("(void*) & 'WKS::GCHeap::Alloc(gc_alloc_context*, unsigned long, unsigned int)'"))
        stop_at(gc)
        with open(f"/proc/{pid}/maps") as f:
            for line in f:
                bounds, perms, offset, device, inode, path = line.rstrip().split(maxsplit=5) if "/" in line else (None,) * 6
                if not bounds:
                    continue
                lo, hi = (int(part, 16) for part in bounds.split("-"))
                if lo <= gc < hi:
                    break
            else:
                raise RuntimeError("collector PC not in a file-backed mapping")
        stat = os.stat(path)
        require((os.major(stat.st_dev), os.minor(stat.st_dev)) ==
                tuple(int(part, 16) for part in device.split(":")) and
                stat.st_ino == int(inode) and "x" in perms,
                "collector mapping is not backed by the file")
        print(f"COLLECTOR_MAPPING {line.strip()}")
        require(reg("rdx") == 16408 and reg("rcx") == 0, "wrong collector size or flags")
        require(int(gdb.parse_and_eval(f"*(void **)({stack:#x}-8)")) == resume,
                "target return address is not live on the collector stack")
        ret = int(gdb.parse_and_eval("*(void **)$rsp"))
        print(f"COLLECTOR_ALLOC entry={gc:#x} caller_return={ret:#x} target_return_on_stack={resume:#x} size={reg('rdx')} flags={reg('rcx'):#x}")
        stop_at(ret)
        obj = reg("rax")
        print(f"COLLECTOR_RETURN object={obj:#x}")
        stop_at(resume)
        require(reg("rax") == obj, "collector result differs from call result")
    else:
        raise RuntimeError("no collector path witnessed; inspect the execution trace")
    obj = reg("rax")
    require(obj != 0, "null object")
    cmd("x/4gx $rax")
    require(int(gdb.parse_and_eval("*(unsigned int*)($rax+8)")) == 4096, "unexpected array header")
    print(f"TARGET_RETURN object={obj:#x} elements={obj+16:#x}")
    for expected in (2, 3, 4, 5, 6, 11):
        cmd("continue")
        stage, data = (int(gdb.parse_and_eval(arg)) for arg in ("stage", "elements"))
        require(stage == expected, "wrong marker sequence")
        if stage == 6:
            require(data == 0, "owner-return marker should not carry a pointer")
        elif stage != 11:
            require(data == obj + 16 and data != control, "wrong object")
        print(f"MARKER stage={stage} elements={data:#x}")
        if stage in (3, 4, 5, 11):
            cmd("x/dw elements")
    marker.delete()
    cmd("continue")
    require(int(gdb.parse_and_eval("$_exitcode")) == 0, "probe failed")
    print("OBSERVATION_COMPLETE")

try:
    trace()
except Exception as exc:
    print(f"OBSERVATION_FAILED {exc}")
    cmd("quit 1")
