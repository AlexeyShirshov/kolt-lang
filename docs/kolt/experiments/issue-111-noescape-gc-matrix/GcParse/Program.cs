using System;
using System.Collections.Generic;
using Microsoft.Diagnostics.Tracing;
using Microsoft.Diagnostics.Tracing.Etlx;

// B7 gcparse: same output contract as the accepted B1/B5/B6 parser —
// one TSV line per event: idx \t rel_ms \t provider \t name \t payload
// (payload = name=value pairs joined with ';'), then TOTAL_EVENTS.
internal static class Program
{
    private static void Main(string[] args)
    {
        string nettrace = args[0];
        string etlx = TraceLog.CreateFromEventPipeDataFile(nettrace);
        Console.WriteLine($"ETLX {etlx}");
        using var log = TraceLog.OpenOrConvert(etlx);
        int idx = 0;
        foreach (TraceEvent e in log.Events)
        {
            var parts = new List<string>();
            try
            {
                foreach (string n in (ICollection<string>)e.PayloadNames)
                {
                    object v;
                    try { v = e.PayloadByName(n); } catch { v = "<unavailable>"; }
                    parts.Add(n + "=" + (v == null ? "<null>" : v.ToString()));
                }
            }
            catch { }
            Console.WriteLine($"{idx}\t{e.TimeStampRelativeMSec}\t{e.ProviderName}\t{e.EventName}\t{string.Join(";", parts)}");
            idx++;
        }
        Console.WriteLine($"TOTAL_EVENTS {idx}");
    }
}
