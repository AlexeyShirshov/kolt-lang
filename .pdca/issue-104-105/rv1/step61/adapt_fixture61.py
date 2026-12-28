#!/usr/bin/env python3
"""Step 61 fixture delta on the step31 fixture-fault copy: add
InteropProbe.BadMessageException (Message getter prints
DIAG_MESSAGE_GETTER_ATTEMPT and throws a second ordinary exception)
and Reader.FaultPendingBadMessage(). ReadAsync declaration/metadata,
FaultPending and CompletePending are unchanged."""
import os, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/fixture-faultdiag/Reader.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,1)
rep("using System.Threading;\nusing System.Threading.Tasks;",
    "using System;\nusing System.Threading;\nusing System.Threading.Tasks;")
bad = '''
    /// <summary>
    /// Step 61 diagnostic exception (fixture control surface only):
    /// an ordinary managed exception whose overridden Message getter,
    /// when actually read, prints DIAG_MESSAGE_GETTER_ATTEMPT and
    /// throws a second distinguishable ordinary exception
    /// (System.InvalidOperationException,
    /// "second-exception-from-Message-getter-step61-diag").
    /// The fixture itself never reads Message.
    /// </summary>
    public sealed class BadMessageException : Exception
    {
        public override string Message
        {
            get
            {
                Console.WriteLine(
                    "DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=System.InvalidOperationException " +
                    "secondThrowMessage=second-exception-from-Message-getter-step61-diag " +
                    $"thread={Thread.CurrentThread.ManagedThreadId}");
                Console.Out.Flush();
                throw new InvalidOperationException("second-exception-from-Message-getter-step61-diag");
            }
        }
    }

    public static class Reader'''
rep("\n    public static class Reader", bad)
old_tail = '''            return tcs.TrySetException(
                new System.InvalidOperationException("kolt-step31-fixture-fault")) ? 1 : 0;
        }
    }
}'''
new_tail = '''            return tcs.TrySetException(
                new System.InvalidOperationException("kolt-step31-fixture-fault")) ? 1 : 0;
        }

        /// <summary>Step 61 fixture control surface (not the Kolt path):
        /// faults the held pending task exactly once with
        /// BadMessageException, whose Message getter throws on read.
        /// TrySetException transitions the same task to Faulted;
        /// continuations run asynchronously as above. The host's
        /// protected fault-code extraction must observe the getter
        /// throwing without substituting the fault outcome.</summary>
        public static int FaultPendingBadMessage()
        {
            TaskCompletionSource<int> tcs = Volatile.Read(ref _pending);
            if (tcs == null)
            {
                return 0;
            }
            return tcs.TrySetException(new BadMessageException()) ? 1 : 0;
        }
    }
}'''
rep(old_tail, new_tail)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fixture adapted sha256={sha(P)}")
