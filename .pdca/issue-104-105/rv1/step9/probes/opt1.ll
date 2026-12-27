; ModuleID = '.pdca/issue-104-105/rv1/step9/probes/run-004/pre-lowering.ll'
source_filename = "suspend_read_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

; Function Attrs: argmemonly nounwind readonly
declare token @llvm.coro.id(i32, i8* readnone, i8* nocapture readonly, i8*) #0

; Function Attrs: nounwind readnone
declare i32 @llvm.coro.size.i32() #1

; Function Attrs: nounwind
declare i1 @llvm.coro.alloc(token) #2

declare i8* @llvm.coro.begin.p0i8(token, i8*)

; Function Attrs: nounwind
declare token @llvm.coro.save(i8*) #2

; Function Attrs: nounwind
declare i8 @llvm.coro.suspend(token, i1) #2

; Function Attrs: argmemonly nounwind
declare i1 @llvm.coro.done(i8* nocapture readonly) #3

declare void @llvm.coro.resume(i8*)

declare void @llvm.coro.destroy(i8*)

declare i8* @llvm.coro.free.p0i8(token, i8*)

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

define i8* @suspend_read(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %size = call i32 @llvm.coro.size.i32()
  %size.ext = zext i32 %size to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %hdl = call i8* @llvm.coro.begin.p0i8(token none, i8* %mem)
  %expected = add i32 %0, 41
  %save = call token @llvm.coro.save(i8* %hdl)
  %rc = call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %suspend.read

submit.rejected:                                  ; preds = %entry
  call void @adapter_cleanup_request_once(i8* %1)
  call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  call void @adapter_store_result_valid(i8* %1, i1 false)
  br label %final_suspend

suspend.read:                                     ; preds = %entry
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
  %sf = call i8 @llvm.coro.suspend(token none, i1 true) #5
  %cond = icmp eq i8 %sf, 1
  br i1 %cond, label %cleanup, label %suspend.exit

cleanup:                                          ; preds = %final_suspend, %suspend.read
  %mem.free = call i8* @llvm.coro.free.p0i8(token none, i8* %hdl)
  %need.free = icmp ne i8* %mem.free, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %mem.free)
  br label %suspend.exit

suspend.exit:                                     ; preds = %final_suspend, %dyn.free, %cleanup, %suspend.read
  %3 = call i1 @llvm.coro.end(i8* %hdl, i1 false) #5
  ret i8* %hdl
}

define i1 @adapter_coro_done(i8* %0) {
entry:
  %1 = bitcast i8* %0 to i8**
  %2 = load i8*, i8** %1, align 8
  %3 = icmp eq i8* %2, null
  ret i1 %3
}

define void @adapter_resume_or_destroy(i8* %0, i1 %1) {
entry:
  br i1 %1, label %destroy, label %resume

common.ret:                                       ; preds = %destroy, %resume
  ret void

resume:                                           ; preds = %entry
  %2 = bitcast i8* %0 to { i8*, i8* }*
  %3 = getelementptr inbounds { i8*, i8* }, { i8*, i8* }* %2, i32 0, i32 0
  %4 = load i8*, i8** %3, align 8
  %5 = bitcast i8* %4 to void (i8*)*
  call fastcc void %5(i8* %0)
  br label %common.ret

destroy:                                          ; preds = %entry
  %6 = bitcast i8* %0 to { i8*, i8* }*
  %7 = getelementptr inbounds { i8*, i8* }, { i8*, i8* }* %6, i32 0, i32 1
  %8 = load i8*, i8** %7, align 8
  %9 = bitcast i8* %8 to void (i8*)*
  call fastcc void %9(i8* %0)
  br label %common.ret
}

; Function Attrs: argmemonly nounwind readonly
declare i8* @llvm.coro.subfn.addr(i8* nocapture readonly, i8) #0

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
attributes #4 = { "coroutine.presplit" }
attributes #5 = { noduplicate }
