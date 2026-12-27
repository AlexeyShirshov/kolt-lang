; Step 44 synchronous kernel (LLVM IR, handwritten, no stamps/callbacks).
; uint32_t batch(uint32_t *a, uint32_t x, int32_t n)
; for i in [0,n): j=i&4095; x=(x^a[j])*1664525u+1013904223u; a[j]=x
; Identical recurrence and IR text to Step 41 src/kernel.ll (accepted);
; same object feeds the ordinary P/Invoke path and the native-only control.
; Typed pointers: pinned LLVM 14 defaults (opaque ptr needs explicit mode);
; signature/ABI identical either way (pointer is pointer at the boundary).
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

define i32 @batch(i32* %a, i32 %x, i32 %n) #0 {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %inext, %body ]
  %xc = phi i32 [ %x, %entry ], [ %xn, %body ]
  %cmp = icmp slt i32 %i, %n
  br i1 %cmp, label %body, label %exit

body:
  %j = and i32 %i, 4095
  %p = getelementptr inbounds i32, i32* %a, i32 %j
  %old = load i32, i32* %p, align 4
  %t = xor i32 %old, %xc
  %m = mul i32 %t, 1664525
  %xn = add i32 %m, 1013904223
  store i32 %xn, i32* %p, align 4
  %inext = add i32 %i, 1
  br label %loop

exit:
  %xr = phi i32 [ %xc, %loop ]
  ret i32 %xr
}

attributes #0 = { nounwind }
