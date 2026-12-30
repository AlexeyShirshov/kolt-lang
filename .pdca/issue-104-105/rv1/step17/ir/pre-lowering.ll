; ModuleID = 'suspend_read_matrix_104'
source_filename = "suspend_read_matrix_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

; Function Attrs: argmemonly nounwind readonly
declare token @llvm.coro.id(i32, i8* readnone, i8* nocapture readonly, i8*) #0

; Function Attrs: nounwind readnone
declare i32 @llvm.coro.size.i32() #1

; Function Attrs: nounwind
declare i1 @llvm.coro.alloc(token) #2

; Function Attrs: nounwind
declare i8* @llvm.coro.begin(token, i8* writeonly) #2

; Function Attrs: nounwind
declare token @llvm.coro.save(i8*) #2

; Function Attrs: nounwind
declare i8 @llvm.coro.suspend(token, i1) #2

; Function Attrs: argmemonly nounwind
declare i1 @llvm.coro.done(i8* nocapture readonly) #3

declare void @llvm.coro.resume(i8*)

declare void @llvm.coro.destroy(i8*)

; Function Attrs: argmemonly nounwind readonly
declare i8* @llvm.coro.free(token, i8* nocapture readonly) #0

; Function Attrs: nounwind
declare i1 @llvm.coro.end(i8*, i1) #2

declare i8* @malloc(i64)

declare void @free(i8*)

declare i32 @adapter_submit_read(i8*, i8*)

declare void @adapter_cleanup_request_once(i8*)

declare void @adapter_publish_submit_rejected(i8*, i32)

declare i32 @adapter_outcome_tag(i8*)

declare i32 @adapter_outcome_count(i8*)

declare i8 @adapter_copied_first_byte(i8*)

declare void @adapter_store_result_valid(i8*, i1)

declare i32 @adapter_live_checksum(i8*)

declare i32 @adapter_live_word(i8*, i32)

; Function Attrs: noinline
define i8* @suspend_read_small(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %id = call token @llvm.coro.id(i32 0, i8* null, i8* null, i8* null)
  %need.alloc = call i1 @llvm.coro.alloc(token %id)
  br i1 %need.alloc, label %alloc, label %begin

alloc:                                            ; preds = %entry
  %size = call i32 @llvm.coro.size.i32()
  %size.ext = zext i32 %size to i64
  %mem = call i8* @malloc(i64 %size.ext)
  br label %begin

begin:                                            ; preds = %alloc, %entry
  %mem.phi = phi i8* [ null, %entry ], [ %mem, %alloc ]
  %hdl = call i8* @llvm.coro.begin(token %id, i8* %mem.phi)
  %expected = add i32 %0, 41
  %save = call token @llvm.coro.save(i8* %hdl)
  %rc = call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %suspend.read

submit.rejected:                                  ; preds = %begin
  call void @adapter_cleanup_request_once(i8* %1)
  call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  call void @adapter_store_result_valid(i8* %1, i1 false)
  br label %final_suspend

suspend.read:                                     ; preds = %begin
  %s = call i8 @llvm.coro.suspend(token %save, i1 false)
  switch i8 %s, label %suspend.exit [
    i8 0, label %resume.after_suspend
    i8 1, label %cleanup
  ]

resume.after_suspend:                             ; preds = %suspend.read
  %tag = call i32 @adapter_outcome_tag(i8* %1)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  call void @adapter_store_result_valid(i8* %1, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %count = call i32 @adapter_outcome_count(i8* %1)
  %first = call i8 @adapter_copied_first_byte(i8* %1)
  %expected.byte = trunc i32 %expected to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @adapter_store_result_valid(i8* %1, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure, %submit.rejected
  %sf = call i8 @llvm.coro.suspend(token none, i1 true)
  switch i8 %sf, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %final_suspend
  unreachable

cleanup:                                          ; preds = %final_suspend, %suspend.read
  %mem.free = call i8* @llvm.coro.free(token %id, i8* %hdl)
  %need.free = icmp ne i8* %mem.free, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %mem.free)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %final_suspend, %suspend.read
  %3 = call i1 @llvm.coro.end(i8* %hdl, i1 false)
  ret i8* %hdl
}

; Function Attrs: noinline
define i8* @suspend_read_large(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %id = call token @llvm.coro.id(i32 0, i8* null, i8* null, i8* null)
  %need.alloc = call i1 @llvm.coro.alloc(token %id)
  br i1 %need.alloc, label %alloc, label %begin

alloc:                                            ; preds = %entry
  %size = call i32 @llvm.coro.size.i32()
  %size.ext = zext i32 %size to i64
  %mem = call i8* @malloc(i64 %size.ext)
  br label %begin

begin:                                            ; preds = %alloc, %entry
  %mem.phi = phi i8* [ null, %entry ], [ %mem, %alloc ]
  %hdl = call i8* @llvm.coro.begin(token %id, i8* %mem.phi)
  %expected = add i32 %0, 41
  %live.word.0 = call i32 @adapter_live_word(i8* %1, i32 0)
  %live.acc.0 = add i32 %live.word.0, %0
  %live.word.1 = call i32 @adapter_live_word(i8* %1, i32 1)
  %live.acc.1 = add i32 %live.word.1, %0
  %live.word.2 = call i32 @adapter_live_word(i8* %1, i32 2)
  %live.acc.2 = add i32 %live.word.2, %0
  %live.word.3 = call i32 @adapter_live_word(i8* %1, i32 3)
  %live.acc.3 = add i32 %live.word.3, %0
  %live.word.4 = call i32 @adapter_live_word(i8* %1, i32 4)
  %live.acc.4 = add i32 %live.word.4, %0
  %live.word.5 = call i32 @adapter_live_word(i8* %1, i32 5)
  %live.acc.5 = add i32 %live.word.5, %0
  %live.word.6 = call i32 @adapter_live_word(i8* %1, i32 6)
  %live.acc.6 = add i32 %live.word.6, %0
  %live.word.7 = call i32 @adapter_live_word(i8* %1, i32 7)
  %live.acc.7 = add i32 %live.word.7, %0
  %save = call token @llvm.coro.save(i8* %hdl)
  %rc = call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %suspend.read

submit.rejected:                                  ; preds = %begin
  call void @adapter_cleanup_request_once(i8* %1)
  call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  call void @adapter_store_result_valid(i8* %1, i1 false)
  br label %final_suspend

suspend.read:                                     ; preds = %begin
  %s = call i8 @llvm.coro.suspend(token %save, i1 false)
  switch i8 %s, label %suspend.exit [
    i8 0, label %resume.after_suspend
    i8 1, label %cleanup
  ]

resume.after_suspend:                             ; preds = %suspend.read
  %tag = call i32 @adapter_outcome_tag(i8* %1)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  call void @adapter_store_result_valid(i8* %1, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %count = call i32 @adapter_outcome_count(i8* %1)
  %first = call i8 @adapter_copied_first_byte(i8* %1)
  %expected.byte = trunc i32 %expected to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  %live.want = call i32 @adapter_live_checksum(i8* %1)
  %live.term.0 = mul i32 %live.acc.0, 1
  %live.sum.0 = add i32 0, %live.term.0
  %live.term.1 = mul i32 %live.acc.1, 3
  %live.sum.1 = add i32 %live.sum.0, %live.term.1
  %live.term.2 = mul i32 %live.acc.2, 5
  %live.sum.2 = add i32 %live.sum.1, %live.term.2
  %live.term.3 = mul i32 %live.acc.3, 7
  %live.sum.3 = add i32 %live.sum.2, %live.term.3
  %live.term.4 = mul i32 %live.acc.4, 9
  %live.sum.4 = add i32 %live.sum.3, %live.term.4
  %live.term.5 = mul i32 %live.acc.5, 11
  %live.sum.5 = add i32 %live.sum.4, %live.term.5
  %live.term.6 = mul i32 %live.acc.6, 13
  %live.sum.6 = add i32 %live.sum.5, %live.term.6
  %live.term.7 = mul i32 %live.acc.7, 15
  %live.sum.7 = add i32 %live.sum.6, %live.term.7
  %live.ok = icmp eq i32 %live.sum.7, %live.want
  %valid.withlive = and i1 %valid, %live.ok
  call void @adapter_store_result_valid(i8* %1, i1 %valid.withlive)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure, %submit.rejected
  %sf = call i8 @llvm.coro.suspend(token none, i1 true)
  switch i8 %sf, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %final_suspend
  unreachable

cleanup:                                          ; preds = %final_suspend, %suspend.read
  %mem.free = call i8* @llvm.coro.free(token %id, i8* %hdl)
  %need.free = icmp ne i8* %mem.free, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %mem.free)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %final_suspend, %suspend.read
  %3 = call i1 @llvm.coro.end(i8* %hdl, i1 false)
  ret i8* %hdl
}

; Function Attrs: noinline
define i8* @call_entry_direct_small(i32 %0, i8* %1, i8* %2) #5 {
entry:
  %entry.result = notail call i8* @suspend_read_small(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define i8* @call_entry_direct_large(i32 %0, i8* %1, i8* %2) #5 {
entry:
  %entry.result = notail call i8* @suspend_read_large(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define i8* @call_entry_indirect(i8* (i32, i8*, i8*)* %0, i32 %1, i8* %2, i8* %3) #5 {
entry:
  %entry.result = notail call i8* %0(i32 %1, i8* %2, i8* %3)
  ret i8* %entry.result
}

define i1 @adapter_coro_done(i8* %0) {
entry:
  %done = call i1 @llvm.coro.done(i8* %0)
  ret i1 %done
}

define void @adapter_resume_or_destroy(i8* %0, i1 %1) {
entry:
  br i1 %1, label %destroy, label %resume

resume:                                           ; preds = %entry
  call void @llvm.coro.resume(i8* %0)
  ret void

destroy:                                          ; preds = %entry
  call void @llvm.coro.destroy(i8* %0)
  ret void
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
attributes #4 = { noinline "coroutine.presplit" }
attributes #5 = { noinline }
