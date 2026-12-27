"""Drive the unchanged Step 3 probe in GDB, with one scoped collector input."""
import os
from pathlib import Path
import gdb


def arm():
    # The Step 3 trace has already put the verified newarr return address
    # and its WKS::GCHeap::Alloc invocation on the same stack. SysV x64:
    # %rsi is the allocation context. Do not edit the object or return value.
    context = int(gdb.parse_and_eval("$rsi"))
    selector = "'WKS::noescape_probe_context'"
    if not context or int(gdb.parse_and_eval(selector)):
        raise RuntimeError("expected a clean one-shot selector and non-null context")
    gdb.execute(f"set variable {selector} = (gc_alloc_context*){context:#x}")
    if int(gdb.parse_and_eval(selector)) != context:
        raise RuntimeError("collector selector not armed")
    print(f"PLACEMENT_ARM context={context:#x}")


if os.environ["PLACEMENT_MODE"] == "armed":
    # Keep the previously accepted site/stack/header/identity checks in place.
    path = Path(os.environ["STEP3_TRACE"])
    source = path.read_text()
    anchor = "        stop_at(ret)\n"
    if source.count(anchor) != 1:
        gdb.execute("quit 1")
    source = source.replace(anchor, "        arm()\n" + anchor)
    exec(compile(source, str(path), "exec"))
else:
    try:
        gdb.execute("set disable-randomization off")
        gdb.execute("set breakpoint pending on")
        marker = gdb.Breakpoint("allocation_probe_marker")
        gdb.execute("run")
        target = control = None
        for expected in (10, 1, 2, 3, 4, 5, 6, 11):
            stage, elements = (int(gdb.parse_and_eval(name)) for name in ("stage", "elements"))
            if stage != expected:
                raise RuntimeError(f"expected marker {expected}, got {stage}")
            if stage == 10:
                control = elements
                print(f"CONTROL_BEFORE elements={control:#x}")
            if stage == 2:
                target = elements
            if stage in (2, 3, 4, 5) and (not elements or elements != target or elements == control):
                raise RuntimeError("target identity mismatch")
            if stage in (1, 6) and elements:
                raise RuntimeError("non-null rendezvous marker")
            if stage in (3, 4, 5, 11):
                value = int(gdb.parse_and_eval("*elements"))
                expected_value = {3: 4095, 4: 0, 5: 0, 11: -123}[stage]
                if value != expected_value:
                    raise RuntimeError(f"wrong value at marker {stage}")
            print(f"MARKER stage={stage} elements={elements:#x}")
            if stage != 11:
                gdb.execute("continue")
        marker.delete()
        gdb.execute("continue")
        if int(gdb.parse_and_eval("$_exitcode")) != 0:
            raise RuntimeError("probe failed")
        print("OBSERVATION_COMPLETE")
    except Exception as exc:
        print(f"OBSERVATION_FAILED {exc}")
        gdb.execute("quit 1")
