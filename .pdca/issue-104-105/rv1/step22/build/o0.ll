; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step22/ir/sync_kernel.ll'
source_filename = "sync_kernel_104_step22"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

declare i64 @stamp()

define i32 @sync_kernel_batch(i32* %a, i32 %x, i32 %n, i64* %p) {
entry:
  br label %loop

loop:                                             ; preds = %body.cont, %entry
  %i = phi i32 [ 0, %entry ], [ %i.next, %body.cont ]
  %x.cur = phi i32 [ %x, %entry ], [ %x.next, %body.cont ]
  %p.cur = phi i64* [ %p, %entry ], [ %p.cont, %body.cont ]
  %has.next = icmp slt i32 %i, %n
  br i1 %has.next, label %body, label %exit

body:                                             ; preds = %loop
  %j = and i32 %i, 4095
  %j.ext = zext i32 %j to i64
  %a.j = getelementptr i32, i32* %a, i64 %j.ext
  %a.val = load i32, i32* %a.j, align 4
  %x.xor.a = xor i32 %x.cur, %a.val
  %x.mul = mul i32 %x.xor.a, 1664525
  %x.next = add i32 %x.mul, 1013904223
  store i32 %x.next, i32* %a.j, align 4
  %i.mod256 = and i32 %i, 255
  %is.stamp = icmp eq i32 %i.mod256, 255
  br i1 %is.stamp, label %stamp.progress, label %body.cont

stamp.progress:                                   ; preds = %body
  %stamp.val = call i64 @stamp()
  store i64 %stamp.val, i64* %p.cur, align 8
  %p.next = getelementptr i64, i64* %p.cur, i64 1
  br label %body.cont

body.cont:                                        ; preds = %stamp.progress, %body
  %p.cont = phi i64* [ %p.cur, %body ], [ %p.next, %stamp.progress ]
  %i.next = add i32 %i, 1
  br label %loop

exit:                                             ; preds = %loop
  %p.exit = phi i64* [ %p.cur, %loop ]
  %stamp.final = call i64 @stamp()
  store i64 %stamp.final, i64* %p.exit, align 8
  ret i32 %x.cur
}
