"""Reject label-only, fallback, misloaded and vacuous placement observations."""
from pathlib import Path
import hashlib
import os
import re
import sys


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def exact(pattern, text):
    found = re.findall(pattern, text, re.MULTILINE)
    require(len(found) == 1, f"expected exactly one {pattern!r}, got {len(found)}")
    return found[0]


def mapping(text, path):
    infos = [line.removeprefix("mapping=").split(maxsplit=5)
             for line in text.splitlines() if line.startswith("mapping=")
             and line.endswith(" " + str(path))]
    require(infos, f"missing mapping {path}")
    stat = path.stat()
    for _, _, _, dev, inode, file in infos:
        require(file == str(path) and stat.st_ino == int(inode)
                and (os.major(stat.st_dev), os.minor(stat.st_dev)) ==
                tuple(int(part, 16) for part in dev.split(":")), f"wrong mapped file {path}")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(logs, framework, step2, experimental):
    collectors = framework / "libclrgc.so", step2, experimental
    hashes = [sha256(path) for path in collectors]
    require(len(set(hashes)) == 3, "collectors not distinct")
    for mode, gc in (("stock", None), ("step2", step2), ("unarmed", experimental), ("placement", experimental)):
        log = (logs / f"{mode}.log").read_text()
        exact(r"^OBSERVATION_COMPLETE$", log)
        delta = int(exact(r"^control_read=true; value=-123; same_array=true; gen2_delta=(\d+)$", log))
        require(delta > 0, "forced GC not observed")
        mapping(log, framework / "libcoreclr.so")
        mapping(log, framework / "libclrjit.so")
        require(f"; corelib={framework / 'System.Private.CoreLib.dll'};" in log, "wrong CoreLib")
        if gc:
            mapping(log, gc)
            require(f"; gc_path={gc}" in log, "wrong runtime GC property")
        else:
            require(not re.search(r"^mapping=.*libclrgc\.so$", log, re.MULTILINE), "stock loaded standalone GC")
        markers = {int(stage): int(ptr, 16) for stage, ptr in re.findall(
            r"^MARKER stage=(\d+) elements=(0x[0-9a-f]+)$", log, re.MULTILINE)}
        require(all(stage in markers for stage in (2, 3, 4, 5, 6, 11)), "missing marker")
        require(markers[2] and len({markers[i] for i in (2, 3, 4, 5)}) == 1
                and markers[6] == 0, "target lost")
        before = int(exact(r"^CONTROL_BEFORE elements=(0x[0-9a-f]+)$", log), 16)
        require(before and markers[11] and before != markers[2], "control not distinct")
        if mode != "placement":
            require("PLACEMENT id=" not in log, f"unexpected placement in {mode}")
        else:
            exact(r"^PLACEMENT_ARM context=0x[0-9a-f]+$", log)
            event = exact(r"^PLACEMENT id=1 domain=NoEscape-candidate object=(0x[0-9a-f]+) "
                          r"region=(0x[0-9a-f]+) begin=(0x[0-9a-f]+) "
                          r"allocated=(0x[0-9a-f]+) reserved=(0x[0-9a-f]+) "
                          r"live_bytes=16408 generation=(\d+)$", log)
            obj, region, begin, used, end = (int(value, 16) for value in event[:5])
            require(obj == begin and obj + 16408 <= used <= end and region, "not in dedicated region")
            require(all(not begin <= ptr < end for ptr in (before, markers[11])),
                    "ordinary control entered candidate storage")
            require(markers[2] == obj + 16, "different managed array")
            returned = int(exact(r"^COLLECTOR_RETURN object=(0x[0-9a-f]+)$", log), 16)
            require(returned == obj, "different collector result")
            require(f" {gc}" in exact(r"^COLLECTOR_MAPPING (.*)$", log), "code PC not in experimental GC")
            print(f"id=1 object={obj:#x} region={region:#x} live_bytes=16408 capacity={end-begin}")
        print(f"{mode}: targets=1 retained=1 gen2_delta={delta}")


verify(*(Path(path) for path in sys.argv[1:]))
