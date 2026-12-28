; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step22/ir/sync_kernel.ll'
source_filename = "sync_kernel_104_step22"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

declare i64 @stamp() local_unnamed_addr

define i32 @sync_kernel_batch(i32* nocapture %a, i32 %x, i32 %n, i64* nocapture writeonly %p) local_unnamed_addr {
entry:
  %has.next1 = icmp sgt i32 %n, 0
  br i1 %has.next1, label %body, label %exit

body:                                             ; preds = %entry, %body.cont
  %p.cur4 = phi i64* [ %p.cont, %body.cont ], [ %p, %entry ]
  %x.cur3 = phi i32 [ %x.next, %body.cont ], [ %x, %entry ]
  %i2 = phi i32 [ %i.next, %body.cont ], [ 0, %entry ]
  %j = and i32 %i2, 4095
  %j.ext = zext i32 %j to i64
  %a.j = getelementptr i32, i32* %a, i64 %j.ext
  %a.val = load i32, i32* %a.j, align 4
  %x.xor.a = xor i32 %a.val, %x.cur3
  %x.mul = mul i32 %x.xor.a, 1664525
  %x.next = add i32 %x.mul, 1013904223
  store i32 %x.next, i32* %a.j, align 4
  %i.mod256 = and i32 %i2, 255
  %is.stamp = icmp eq i32 %i.mod256, 255
  br i1 %is.stamp, label %stamp.progress, label %body.cont

stamp.progress:                                   ; preds = %body
  %stamp.val = tail call i64 @stamp()
  store i64 %stamp.val, i64* %p.cur4, align 8
  %p.next = getelementptr i64, i64* %p.cur4, i64 1
  br label %body.cont

body.cont:                                        ; preds = %stamp.progress, %body
  %p.cont = phi i64* [ %p.cur4, %body ], [ %p.next, %stamp.progress ]
  %i.next = add nuw nsw i32 %i2, 1
  %exitcond.not = icmp eq i32 %i.next, %n
  br i1 %exitcond.not, label %exit, label %body

exit:                                             ; preds = %body.cont, %entry
  %x.cur.lcssa = phi i32 [ %x, %entry ], [ %x.next, %body.cont ]
  %p.cur.lcssa = phi i64* [ %p, %entry ], [ %p.cont, %body.cont ]
  %stamp.final = tail call i64 @stamp()
  store i64 %stamp.final, i64* %p.cur.lcssa, align 8
  ret i32 %x.cur.lcssa
}
