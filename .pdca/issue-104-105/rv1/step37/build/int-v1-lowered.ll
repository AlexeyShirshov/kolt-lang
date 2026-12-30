; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step37/build/int-v1.ll'
source_filename = "int-v1.kolt"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

define i32 @compute(i32 %a, i32 %b) {
entry:
  %v1 = mul i32 %a, 3
  %v2 = add i32 %v1, %b
  %v3 = sub i32 %v2, 7
  ret i32 %v3
}
