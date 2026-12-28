; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step65/sensitivity/work/fast.ll'
source_filename = "fast.kolt"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

define i32 @readValue(i32 %seed) {
entry:
  %v1 = add i32 %seed, 35
  ret i32 %v1
}

define i32 @caller(i32 %seed) {
entry:
  %v1 = call i32 @readValue(i32 %seed)
  ret i32 %v1
}

define i64 @obtainTask() {
entry:
  ret i64 0
}
