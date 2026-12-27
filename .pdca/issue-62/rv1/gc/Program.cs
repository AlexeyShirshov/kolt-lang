using System;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Threading;
using Microsoft.Diagnostics.Tracing;

[EventSource(Name="GC-Probe-Clock")]
sealed class Clock : EventSource {
    internal static readonly Clock Instance = new();
    [Event(1)] public void Anchor(int id) => WriteEvent(1,id);
}
unsafe static class Program {
    [DllImport("kernel")] static extern long stamp();
    [DllImport("kernel")] static extern uint batch(uint* a,uint x,int n,long* p);
    [MethodImpl(MethodImplOptions.NoInlining)]
    static uint Managed(uint* a,uint x,int n,long* p) {
        for(int i=0;i<n;i++) {
            int j=i&4095;
            x=unchecked((x^a[j])*1664525u+1013904223u);
            a[j]=x;
            if((i&255)==255) *p++=Stopwatch.GetTimestamp();
        }
        *p=Stopwatch.GetTimestamp();
        return x;
    }
    static int stop;
    static void Main(string[] args) {
        if(args[0]=="decode") {
            using var source=new EventPipeEventSource(args[1]);
            using var o=new StreamWriter(args[2]);
            source.Clr.All += e => {
                if(e.EventName.StartsWith("GC/"))
                    o.WriteLine($"{e.EventName},{e.TimeStampRelativeMSec:R},{e.ThreadID}");
            };
            source.Dynamic.All += e => {
                if(e.ProviderName=="GC-Probe-Clock" && e.EventName=="Anchor")
                    o.WriteLine($"Anchor,{e.TimeStampRelativeMSec:R},{e.PayloadValue(0)}");
            };
            source.Process();
            return;
        }
        bool native=args[0]=="native", forced=args[1]=="forced";
        int n=int.Parse(args[2]), count=int.Parse(args[3]), stride=n/256+1;
        string dir=args[4];
        uint* a=(uint*)NativeMemory.Alloc(4096*4);
        long* points=(long*)NativeMemory.AllocZeroed((nuint)((long)count*stride*8));
        var starts=new long[count]; var ends=new long[count];
        // Warm both implementations and the full 16 KiB working set.
        long* warm=stackalloc long[17];
        for(int i=0;i<512;i++){
            Reset(a); var m=Managed(a,1,4096,warm);
            Reset(a); var c=batch(a,1,4096,warm);
            if(m!=c) throw new Exception("warmup checksum mismatch");
        }
        Reset(a);
        using var anchors=new StreamWriter(Path.Combine(dir,"anchors.csv"));
        void Anchor(int id) {
            long lo=Stopwatch.GetTimestamp();
            Clock.Instance.Anchor(id);
            long hi=Stopwatch.GetTimestamp();
            anchors.WriteLine($"{id},{lo},{hi}");
        }
        Clock.Instance.Anchor(-1);
        if(!Clock.Instance.IsEnabled()) throw new Exception("clock provider not enabled");
        for(int i=0;i<16;i++) Anchor(i);
        using var clocks=new StreamWriter(Path.Combine(dir,"clocks.csv"));
        void Calibrate(int phase) {
            for(int i=0;i<64;i++) {
                long lo=Stopwatch.GetTimestamp(), c=stamp(), hi=Stopwatch.GetTimestamp();
                clocks.WriteLine($"{phase},{lo},{c},{hi}");
            }
        }
        using var ready=new ManualResetEventSlim();
        var t=new Thread(()=> {
            // Keep the same helper, allocation and pacing in the control;
            // only the explicit forced compacting collection differs.
            var heap=new byte[8192][];
            for(int i=0;i<heap.Length;i++) heap[i]=new byte[256];
            ready.Set();
            while(Volatile.Read(ref stop)==0) {
                Thread.Sleep(2);
                if(forced) GC.Collect(2,GCCollectionMode.Forced,true,true);
            }
            GC.KeepAlive(heap);
        });
        t.Start(); ready.Wait();
        Calibrate(0);
        uint x=1;
        long allocated=GC.GetAllocatedBytesForCurrentThread();
        if(native) {
            for(int b=0;b<count;b++) {
                starts[b]=Stopwatch.GetTimestamp();
                x=batch(a,x,n,points+(long)b*stride);
                ends[b]=Stopwatch.GetTimestamp();
            }
        } else {
            for(int b=0;b<count;b++) {
                starts[b]=Stopwatch.GetTimestamp();
                x=Managed(a,x,n,points+(long)b*stride);
                ends[b]=Stopwatch.GetTimestamp();
            }
        }
        allocated=GC.GetAllocatedBytesForCurrentThread()-allocated;
        Volatile.Write(ref stop,1); t.Join();
        Calibrate(1);
        for(int i=16;i<32;i++) Anchor(i);
        ulong hash=0;
        for(int i=0;i<4096;i++) hash=unchecked(hash*31+a[i]);
        Console.WriteLine($"{RuntimeInformation.FrameworkDescription}; {RuntimeInformation.OSDescription}; server={GCSettings.IsServerGC}; latency={GCSettings.LatencyMode}; frequency={Stopwatch.Frequency}; x={x}; buffer={hash}; allocated={allocated}; gen2={GC.CollectionCount(2)}");
        using var output=new BinaryWriter(File.Create(Path.Combine(dir,"points.bin")));
        for(int b=0;b<count;b++){
            output.Write(starts[b]); output.Write(ends[b]);
            for(int i=0;i<stride;i++) output.Write(points[(long)b*stride+i]);
        }
        NativeMemory.Free(a); NativeMemory.Free(points);
    }
    static void Reset(uint* a) { for(int j=0;j<4096;j++) a[j]=(uint)j+17; }
}
