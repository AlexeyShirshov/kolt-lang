; ModuleID = '.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll'
source_filename = "suspend_read_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

%suspend_read.Frame = type { void (%suspend_read.Frame*)*, void (%suspend_read.Frame*)*, i8*, i8*, i32, i1 }

@suspend_read.resumers = private constant [3 x void (%suspend_read.Frame*)*] [void (%suspend_read.Frame*)* @suspend_read.resume, void (%suspend_read.Frame*)* @suspend_read.destroy, void (%suspend_read.Frame*)* @suspend_read.cleanup]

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

define i8* @suspend_read(i32 %0, i8* %1, i8* %2) {
entry:
  %size.ext = zext i32 40 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %suspend_read.Frame*
  %resume.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read.Frame*)* @suspend_read.resume, void (%suspend_read.Frame*)** %resume.addr, align 8
  %3 = select i1 true, void (%suspend_read.Frame*)* @suspend_read.destroy, void (%suspend_read.Frame*)* @suspend_read.cleanup
  %destroy.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 1
  store void (%suspend_read.Frame*)* %3, void (%suspend_read.Frame*)** %destroy.addr, align 8
  %.spill.addr17 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 3
  store i8* %2, i8** %.spill.addr17, align 8
  %.spill.addr6 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  store i8* %1, i8** %.spill.addr6, align 8
  %.spill.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %expected = add i32 %0, 41
  %index.addr20 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 5
  store i1 false, i1* %index.addr20, align 1
  %.reload.addr18 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 3
  %.reload19 = load i8*, i8** %.reload.addr18, align 8
  %.reload.addr15 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload16 = load i8*, i8** %.reload.addr15, align 8
  %rc = call i32 @adapter_submit_read(i8* %.reload16, i8* %.reload19)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  %.reload.addr13 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload14 = load i8*, i8** %.reload.addr13, align 8
  call void @adapter_cleanup_request_once(i8* %.reload14)
  call void @adapter_publish_submit_rejected(i8* %.reload14, i32 %rc)
  call void @adapter_store_result_valid(i8* %.reload14, i1 false)
  %ResumeFn.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %ResumeFn.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %submit.rejected, %entry
  ret i8* %mem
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

; Function Attrs: alwaysinline
define private void @coro.devirt.trigger(i8* %0) #4 {
entry:
  ret void
}

define internal fastcc void @suspend_read.resume(%suspend_read.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.resume:
  %vFrame = bitcast %suspend_read.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 0, label %suspend.exit [
    i8 0, label %resume.after_suspend
    i8 1, label %cleanup
  ]

resume.after_suspend:                             ; preds = %AfterCoroSuspend
  %.reload.addr11 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload8)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload8)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @adapter_store_result_valid(i8* %.reload8, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend3

CoroSuspend3:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %CoroSuspend3
  br label %AfterCoroSuspend4

AfterCoroSuspend4:                                ; preds = %resume.1.landing
  switch i8 -1, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend4
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend4, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend4, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.resume
  br label %resume.0
}

define internal fastcc void @suspend_read.destroy(%suspend_read.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.destroy:
  %vFrame = bitcast %suspend_read.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after_suspend
    i8 1, label %cleanup
  ]

resume.after_suspend:                             ; preds = %AfterCoroSuspend
  %.reload.addr11 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload8)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload8)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @adapter_store_result_valid(i8* %.reload8, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend3

CoroSuspend3:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1:                                         ; preds = %resume.entry
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %resume.1, %CoroSuspend3
  %0 = phi i8 [ -1, %CoroSuspend3 ], [ 1, %resume.1 ]
  br label %AfterCoroSuspend4

AfterCoroSuspend4:                                ; preds = %resume.1.landing
  switch i8 %0, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend4
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend4, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend4, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.destroy
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read.Frame*)*, void (%suspend_read.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

define internal fastcc void @suspend_read.cleanup(%suspend_read.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.cleanup:
  %vFrame = bitcast %suspend_read.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after_suspend
    i8 1, label %cleanup
  ]

resume.after_suspend:                             ; preds = %AfterCoroSuspend
  %.reload.addr11 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload8)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload8)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @adapter_store_result_valid(i8* %.reload8, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend3

CoroSuspend3:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1:                                         ; preds = %resume.entry
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %resume.1, %CoroSuspend3
  %0 = phi i8 [ -1, %CoroSuspend3 ], [ 1, %resume.1 ]
  br label %AfterCoroSuspend4

AfterCoroSuspend4:                                ; preds = %resume.1.landing
  switch i8 %0, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend4
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend4, %AfterCoroSuspend
  %need.free = icmp ne i8* null, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* null)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend4, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.cleanup
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read.Frame*)*, void (%suspend_read.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
attributes #4 = { alwaysinline }
