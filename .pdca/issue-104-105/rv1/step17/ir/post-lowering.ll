; ModuleID = 'suspend_read_matrix_104'
source_filename = "suspend_read_matrix_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

%suspend_read_small.Frame = type { void (%suspend_read_small.Frame*)*, void (%suspend_read_small.Frame*)*, i8*, i8*, i32, i1 }
%suspend_read_large.Frame = type { void (%suspend_read_large.Frame*)*, void (%suspend_read_large.Frame*)*, i8*, i8*, i32, i32, i32, i32, i32, i32, i32, i32, i32, i1 }

@suspend_read_small.resumers = private constant [3 x void (%suspend_read_small.Frame*)*] [void (%suspend_read_small.Frame*)* @suspend_read_small.resume, void (%suspend_read_small.Frame*)* @suspend_read_small.destroy, void (%suspend_read_small.Frame*)* @suspend_read_small.cleanup]
@suspend_read_large.resumers = private constant [3 x void (%suspend_read_large.Frame*)*] [void (%suspend_read_large.Frame*)* @suspend_read_large.resume, void (%suspend_read_large.Frame*)* @suspend_read_large.destroy, void (%suspend_read_large.Frame*)* @suspend_read_large.cleanup]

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
  %size.ext = zext i32 40 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %suspend_read_small.Frame*
  %resume.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_small.Frame*)* @suspend_read_small.resume, void (%suspend_read_small.Frame*)** %resume.addr, align 8
  %3 = select i1 true, void (%suspend_read_small.Frame*)* @suspend_read_small.destroy, void (%suspend_read_small.Frame*)* @suspend_read_small.cleanup
  %destroy.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 1
  store void (%suspend_read_small.Frame*)* %3, void (%suspend_read_small.Frame*)** %destroy.addr, align 8
  %.spill.addr17 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 3
  store i8* %2, i8** %.spill.addr17, align 8
  %.spill.addr6 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  store i8* %1, i8** %.spill.addr6, align 8
  %.spill.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %expected = add i32 %0, 41
  %index.addr20 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 5
  store i1 false, i1* %index.addr20, align 1
  %.reload.addr18 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 3
  %.reload19 = load i8*, i8** %.reload.addr18, align 8
  %.reload.addr15 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload16 = load i8*, i8** %.reload.addr15, align 8
  %rc = call i32 @adapter_submit_read(i8* %.reload16, i8* %.reload19)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  %.reload.addr13 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload14 = load i8*, i8** %.reload.addr13, align 8
  call void @adapter_cleanup_request_once(i8* %.reload14)
  call void @adapter_publish_submit_rejected(i8* %.reload14, i32 %rc)
  call void @adapter_store_result_valid(i8* %.reload14, i1 false)
  %ResumeFn.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %ResumeFn.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %entry, %submit.rejected
  ret i8* %mem
}

; Function Attrs: noinline
define i8* @suspend_read_large(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %size.ext = zext i32 72 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %suspend_read_large.Frame*
  %resume.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_large.Frame*)* @suspend_read_large.resume, void (%suspend_read_large.Frame*)** %resume.addr, align 8
  %3 = select i1 true, void (%suspend_read_large.Frame*)* @suspend_read_large.destroy, void (%suspend_read_large.Frame*)* @suspend_read_large.cleanup
  %destroy.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 1
  store void (%suspend_read_large.Frame*)* %3, void (%suspend_read_large.Frame*)** %destroy.addr, align 8
  %.spill.addr25 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 3
  store i8* %2, i8** %.spill.addr25, align 8
  %.spill.addr14 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  store i8* %1, i8** %.spill.addr14, align 8
  %.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %expected = add i32 %0, 41
  %live.word.0 = call i32 @adapter_live_word(i8* %1, i32 0)
  %live.word.0.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 5
  store i32 %live.word.0, i32* %live.word.0.spill.addr, align 4
  %live.acc.0 = add i32 %live.word.0, %0
  %live.word.1 = call i32 @adapter_live_word(i8* %1, i32 1)
  %live.word.1.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 6
  store i32 %live.word.1, i32* %live.word.1.spill.addr, align 4
  %live.acc.1 = add i32 %live.word.1, %0
  %live.word.2 = call i32 @adapter_live_word(i8* %1, i32 2)
  %live.word.2.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 7
  store i32 %live.word.2, i32* %live.word.2.spill.addr, align 4
  %live.acc.2 = add i32 %live.word.2, %0
  %live.word.3 = call i32 @adapter_live_word(i8* %1, i32 3)
  %live.word.3.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 8
  store i32 %live.word.3, i32* %live.word.3.spill.addr, align 4
  %live.acc.3 = add i32 %live.word.3, %0
  %live.word.4 = call i32 @adapter_live_word(i8* %1, i32 4)
  %live.word.4.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 9
  store i32 %live.word.4, i32* %live.word.4.spill.addr, align 4
  %live.acc.4 = add i32 %live.word.4, %0
  %live.word.5 = call i32 @adapter_live_word(i8* %1, i32 5)
  %live.word.5.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 10
  store i32 %live.word.5, i32* %live.word.5.spill.addr, align 4
  %live.acc.5 = add i32 %live.word.5, %0
  %live.word.6 = call i32 @adapter_live_word(i8* %1, i32 6)
  %live.word.6.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 11
  store i32 %live.word.6, i32* %live.word.6.spill.addr, align 4
  %live.acc.6 = add i32 %live.word.6, %0
  %live.word.7 = call i32 @adapter_live_word(i8* %1, i32 7)
  %live.word.7.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 12
  store i32 %live.word.7, i32* %live.word.7.spill.addr, align 4
  %live.acc.7 = add i32 %live.word.7, %0
  %index.addr28 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 13
  store i1 false, i1* %index.addr28, align 1
  %.reload.addr26 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 3
  %.reload27 = load i8*, i8** %.reload.addr26, align 8
  %.reload.addr23 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload24 = load i8*, i8** %.reload.addr23, align 8
  %rc = call i32 @adapter_submit_read(i8* %.reload24, i8* %.reload27)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  %.reload.addr21 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload22 = load i8*, i8** %.reload.addr21, align 8
  call void @adapter_cleanup_request_once(i8* %.reload22)
  call void @adapter_publish_submit_rejected(i8* %.reload22, i32 %rc)
  call void @adapter_store_result_valid(i8* %.reload22, i1 false)
  %ResumeFn.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %ResumeFn.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %entry, %submit.rejected
  ret i8* %mem
}

; Function Attrs: noinline
define i8* @call_entry_direct_small(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %entry.result = notail call i8* @suspend_read_small(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define i8* @call_entry_direct_large(i32 %0, i8* %1, i8* %2) #4 {
entry:
  %entry.result = notail call i8* @suspend_read_large(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define i8* @call_entry_indirect(i8* (i32, i8*, i8*)* %0, i32 %1, i8* %2, i8* %3) #4 {
entry:
  %entry.result = notail call i8* %0(i32 %1, i8* %2, i8* %3)
  ret i8* %entry.result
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
define private void @coro.devirt.trigger(i8* %0) #5 {
entry:
  ret void
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_small.resume(%suspend_read_small.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) #4 {
entry.resume:
  %vFrame = bitcast %suspend_read_small.Frame* %FramePtr to i8*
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
  %.reload.addr11 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 4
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
  %ResumeFn.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %ResumeFn.addr, align 8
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

; Function Attrs: noinline
define internal fastcc void @suspend_read_small.destroy(%suspend_read_small.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) #4 {
entry.destroy:
  %vFrame = bitcast %suspend_read_small.Frame* %FramePtr to i8*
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
  %.reload.addr11 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 4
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
  %ResumeFn.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read_small.Frame*)*, void (%suspend_read_small.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read_small.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_small.cleanup(%suspend_read_small.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) #4 {
entry.cleanup:
  %vFrame = bitcast %suspend_read_small.Frame* %FramePtr to i8*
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
  %.reload.addr11 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr9 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload10 = load i8*, i8** %.reload.addr9, align 8
  call void @adapter_store_result_valid(i8* %.reload10, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %.reload.addr7 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 2
  %.reload8 = load i8*, i8** %.reload.addr7, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 4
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
  %ResumeFn.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read_small.Frame*)*, void (%suspend_read_small.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read_small.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_large.resume(%suspend_read_large.Frame* noalias nonnull align 8 dereferenceable(72) %FramePtr) #4 {
entry.resume:
  %vFrame = bitcast %suspend_read_large.Frame* %FramePtr to i8*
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
  %.reload.addr19 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload20 = load i8*, i8** %.reload.addr19, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload20)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr17 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload18 = load i8*, i8** %.reload.addr17, align 8
  call void @adapter_store_result_valid(i8* %.reload18, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %live.word.7.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 12
  %live.word.7.reload = load i32, i32* %live.word.7.reload.addr, align 4
  %live.word.6.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 11
  %live.word.6.reload = load i32, i32* %live.word.6.reload.addr, align 4
  %live.word.5.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 10
  %live.word.5.reload = load i32, i32* %live.word.5.reload.addr, align 4
  %live.word.4.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 9
  %live.word.4.reload = load i32, i32* %live.word.4.reload.addr, align 4
  %live.word.3.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 8
  %live.word.3.reload = load i32, i32* %live.word.3.reload.addr, align 4
  %live.word.2.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 7
  %live.word.2.reload = load i32, i32* %live.word.2.reload.addr, align 4
  %live.word.1.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 6
  %live.word.1.reload = load i32, i32* %live.word.1.reload.addr, align 4
  %live.word.0.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 5
  %live.word.0.reload = load i32, i32* %live.word.0.reload.addr, align 4
  %.reload.addr15 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload16 = load i8*, i8** %.reload.addr15, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %live.acc.713 = add i32 %live.word.7.reload, %.reload
  %live.acc.612 = add i32 %live.word.6.reload, %.reload
  %live.acc.511 = add i32 %live.word.5.reload, %.reload
  %live.acc.410 = add i32 %live.word.4.reload, %.reload
  %live.acc.39 = add i32 %live.word.3.reload, %.reload
  %live.acc.28 = add i32 %live.word.2.reload, %.reload
  %live.acc.17 = add i32 %live.word.1.reload, %.reload
  %live.acc.06 = add i32 %live.word.0.reload, %.reload
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload16)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload16)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  %live.want = call i32 @adapter_live_checksum(i8* %.reload16)
  %live.term.0 = mul i32 %live.acc.06, 1
  %live.sum.0 = add i32 0, %live.term.0
  %live.term.1 = mul i32 %live.acc.17, 3
  %live.sum.1 = add i32 %live.sum.0, %live.term.1
  %live.term.2 = mul i32 %live.acc.28, 5
  %live.sum.2 = add i32 %live.sum.1, %live.term.2
  %live.term.3 = mul i32 %live.acc.39, 7
  %live.sum.3 = add i32 %live.sum.2, %live.term.3
  %live.term.4 = mul i32 %live.acc.410, 9
  %live.sum.4 = add i32 %live.sum.3, %live.term.4
  %live.term.5 = mul i32 %live.acc.511, 11
  %live.sum.5 = add i32 %live.sum.4, %live.term.5
  %live.term.6 = mul i32 %live.acc.612, 13
  %live.sum.6 = add i32 %live.sum.5, %live.term.6
  %live.term.7 = mul i32 %live.acc.713, 15
  %live.sum.7 = add i32 %live.sum.6, %live.term.7
  %live.ok = icmp eq i32 %live.sum.7, %live.want
  %valid.withlive = and i1 %valid, %live.ok
  call void @adapter_store_result_valid(i8* %.reload16, i1 %valid.withlive)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %ResumeFn.addr, align 8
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

; Function Attrs: noinline
define internal fastcc void @suspend_read_large.destroy(%suspend_read_large.Frame* noalias nonnull align 8 dereferenceable(72) %FramePtr) #4 {
entry.destroy:
  %vFrame = bitcast %suspend_read_large.Frame* %FramePtr to i8*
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
  %.reload.addr19 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload20 = load i8*, i8** %.reload.addr19, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload20)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr17 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload18 = load i8*, i8** %.reload.addr17, align 8
  call void @adapter_store_result_valid(i8* %.reload18, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %live.word.7.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 12
  %live.word.7.reload = load i32, i32* %live.word.7.reload.addr, align 4
  %live.word.6.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 11
  %live.word.6.reload = load i32, i32* %live.word.6.reload.addr, align 4
  %live.word.5.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 10
  %live.word.5.reload = load i32, i32* %live.word.5.reload.addr, align 4
  %live.word.4.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 9
  %live.word.4.reload = load i32, i32* %live.word.4.reload.addr, align 4
  %live.word.3.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 8
  %live.word.3.reload = load i32, i32* %live.word.3.reload.addr, align 4
  %live.word.2.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 7
  %live.word.2.reload = load i32, i32* %live.word.2.reload.addr, align 4
  %live.word.1.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 6
  %live.word.1.reload = load i32, i32* %live.word.1.reload.addr, align 4
  %live.word.0.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 5
  %live.word.0.reload = load i32, i32* %live.word.0.reload.addr, align 4
  %.reload.addr15 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload16 = load i8*, i8** %.reload.addr15, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %live.acc.713 = add i32 %live.word.7.reload, %.reload
  %live.acc.612 = add i32 %live.word.6.reload, %.reload
  %live.acc.511 = add i32 %live.word.5.reload, %.reload
  %live.acc.410 = add i32 %live.word.4.reload, %.reload
  %live.acc.39 = add i32 %live.word.3.reload, %.reload
  %live.acc.28 = add i32 %live.word.2.reload, %.reload
  %live.acc.17 = add i32 %live.word.1.reload, %.reload
  %live.acc.06 = add i32 %live.word.0.reload, %.reload
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload16)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload16)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  %live.want = call i32 @adapter_live_checksum(i8* %.reload16)
  %live.term.0 = mul i32 %live.acc.06, 1
  %live.sum.0 = add i32 0, %live.term.0
  %live.term.1 = mul i32 %live.acc.17, 3
  %live.sum.1 = add i32 %live.sum.0, %live.term.1
  %live.term.2 = mul i32 %live.acc.28, 5
  %live.sum.2 = add i32 %live.sum.1, %live.term.2
  %live.term.3 = mul i32 %live.acc.39, 7
  %live.sum.3 = add i32 %live.sum.2, %live.term.3
  %live.term.4 = mul i32 %live.acc.410, 9
  %live.sum.4 = add i32 %live.sum.3, %live.term.4
  %live.term.5 = mul i32 %live.acc.511, 11
  %live.sum.5 = add i32 %live.sum.4, %live.term.5
  %live.term.6 = mul i32 %live.acc.612, 13
  %live.sum.6 = add i32 %live.sum.5, %live.term.6
  %live.term.7 = mul i32 %live.acc.713, 15
  %live.sum.7 = add i32 %live.sum.6, %live.term.7
  %live.ok = icmp eq i32 %live.sum.7, %live.want
  %valid.withlive = and i1 %valid, %live.ok
  call void @adapter_store_result_valid(i8* %.reload16, i1 %valid.withlive)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read_large.Frame*)*, void (%suspend_read_large.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read_large.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_large.cleanup(%suspend_read_large.Frame* noalias nonnull align 8 dereferenceable(72) %FramePtr) #4 {
entry.cleanup:
  %vFrame = bitcast %suspend_read_large.Frame* %FramePtr to i8*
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
  %.reload.addr19 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload20 = load i8*, i8** %.reload.addr19, align 8
  %tag = call i32 @adapter_outcome_tag(i8* %.reload20)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after_suspend
  %.reload.addr17 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload18 = load i8*, i8** %.reload.addr17, align 8
  call void @adapter_store_result_valid(i8* %.reload18, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after_suspend
  %live.word.7.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 12
  %live.word.7.reload = load i32, i32* %live.word.7.reload.addr, align 4
  %live.word.6.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 11
  %live.word.6.reload = load i32, i32* %live.word.6.reload.addr, align 4
  %live.word.5.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 10
  %live.word.5.reload = load i32, i32* %live.word.5.reload.addr, align 4
  %live.word.4.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 9
  %live.word.4.reload = load i32, i32* %live.word.4.reload.addr, align 4
  %live.word.3.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 8
  %live.word.3.reload = load i32, i32* %live.word.3.reload.addr, align 4
  %live.word.2.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 7
  %live.word.2.reload = load i32, i32* %live.word.2.reload.addr, align 4
  %live.word.1.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 6
  %live.word.1.reload = load i32, i32* %live.word.1.reload.addr, align 4
  %live.word.0.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 5
  %live.word.0.reload = load i32, i32* %live.word.0.reload.addr, align 4
  %.reload.addr15 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 2
  %.reload16 = load i8*, i8** %.reload.addr15, align 8
  %.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 4
  %live.acc.713 = add i32 %live.word.7.reload, %.reload
  %live.acc.612 = add i32 %live.word.6.reload, %.reload
  %live.acc.511 = add i32 %live.word.5.reload, %.reload
  %live.acc.410 = add i32 %live.word.4.reload, %.reload
  %live.acc.39 = add i32 %live.word.3.reload, %.reload
  %live.acc.28 = add i32 %live.word.2.reload, %.reload
  %live.acc.17 = add i32 %live.word.1.reload, %.reload
  %live.acc.06 = add i32 %live.word.0.reload, %.reload
  %expected5 = add i32 %.reload, 41
  %count = call i32 @adapter_outcome_count(i8* %.reload16)
  %first = call i8 @adapter_copied_first_byte(i8* %.reload16)
  %expected.byte = trunc i32 %expected5 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  %live.want = call i32 @adapter_live_checksum(i8* %.reload16)
  %live.term.0 = mul i32 %live.acc.06, 1
  %live.sum.0 = add i32 0, %live.term.0
  %live.term.1 = mul i32 %live.acc.17, 3
  %live.sum.1 = add i32 %live.sum.0, %live.term.1
  %live.term.2 = mul i32 %live.acc.28, 5
  %live.sum.2 = add i32 %live.sum.1, %live.term.2
  %live.term.3 = mul i32 %live.acc.39, 7
  %live.sum.3 = add i32 %live.sum.2, %live.term.3
  %live.term.4 = mul i32 %live.acc.410, 9
  %live.sum.4 = add i32 %live.sum.3, %live.term.4
  %live.term.5 = mul i32 %live.acc.511, 11
  %live.sum.5 = add i32 %live.sum.4, %live.term.5
  %live.term.6 = mul i32 %live.acc.612, 13
  %live.sum.6 = add i32 %live.sum.5, %live.term.6
  %live.term.7 = mul i32 %live.acc.713, 15
  %live.sum.7 = add i32 %live.sum.6, %live.term.7
  %live.ok = icmp eq i32 %live.sum.7, %live.want
  %valid.withlive = and i1 %valid, %live.ok
  call void @adapter_store_result_valid(i8* %.reload16, i1 %valid.withlive)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%suspend_read_large.Frame*)*, void (%suspend_read_large.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%suspend_read_large.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
attributes #4 = { noinline }
attributes #5 = { alwaysinline }
