; Step 45 classification native kernel (handwritten LLVM IR, pinned LLVM 14 typed pointers; body from accepted Step 42).
; uint32_t batch(uint32_t *a, uint32_t x, int32_t n, int64_t *p)
;   for i in [0,n): j=i&4095; x=(x^a[j])*1664525u+1013904223u; a[j]=x
;                   if ((i&255)==255 && p!=NULL) *p++ = stamp();
;   if (p!=NULL) *p = stamp();
;   return x;
; Same recurrence as issue-62 kernel.c. Marks every 256 iterations plus a
; final mark before ret, written to preallocated caller storage. p==NULL
; disables marks (instrumentation-impact control only, not a measured mode).
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

declare i64 @stamp()

define i32 @batch(i32* %a, i32 %x, i32 %n, i64* %p) #0 {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %inext, %next ]
  %xc = phi i32 [ %x, %entry ], [ %xn, %next ]
  %pp = phi i64* [ %p, %entry ], [ %pploop, %next ]
  %cmp = icmp slt i32 %i, %n
  br i1 %cmp, label %body, label %exitcheck

body:
  %j = and i32 %i, 4095
  %ptr = getelementptr inbounds i32, i32* %a, i32 %j
  %old = load i32, i32* %ptr, align 4
  %t = xor i32 %old, %xc
  %m = mul i32 %t, 1664525
  %xn = add i32 %m, 1013904223
  store i32 %xn, i32* %ptr, align 4
  %inext = add i32 %i, 1
  %mask = and i32 %i, 255
  %ismark = icmp eq i32 %mask, 255
  %pnonnull = icmp ne i64* %pp, null
  %domark = and i1 %ismark, %pnonnull
  br i1 %domark, label %dostamp, label %next

dostamp:
  %ts = call i64 @stamp()
  store i64 %ts, i64* %pp, align 8
  %ppnext = getelementptr inbounds i64, i64* %pp, i64 1
  br label %next

next:
  %pploop = phi i64* [ %pp, %body ], [ %ppnext, %dostamp ]
  br label %loop

exitcheck:
  %xr = phi i32 [ %xc, %loop ]
  %pnonnull2 = icmp ne i64* %pp, null
  br i1 %pnonnull2, label %finalstamp, label %exitret

finalstamp:
  %tsf = call i64 @stamp()
  store i64 %tsf, i64* %pp, align 8
  br label %exitret

exitret:
  %xret = phi i32 [ %xr, %exitcheck ], [ %xr, %finalstamp ]
  ret i32 %xret
}

attributes #0 = { nounwind }
