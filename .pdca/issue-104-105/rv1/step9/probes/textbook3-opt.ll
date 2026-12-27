; ModuleID = '.pdca/issue-104-105/rv1/step9/probes/textbook3.ll'
source_filename = ".pdca/issue-104-105/rv1/step9/probes/textbook3.ll"

%foo.Frame = type { void (%foo.Frame*)*, void (%foo.Frame*)*, i8*, i32, i1 }

@foo.resumers = private constant [3 x void (%foo.Frame*)*] [void (%foo.Frame*)* @foo.resume, void (%foo.Frame*)* @foo.destroy, void (%foo.Frame*)* @foo.cleanup]

; Function Attrs: argmemonly nounwind readonly
declare token @llvm.coro.id(i32, i8* readnone, i8* nocapture readonly, i8*) #0

; Function Attrs: nounwind readnone
declare i32 @llvm.coro.size.i32() #1

; Function Attrs: nounwind
declare i1 @llvm.coro.alloc(token) #2

; Function Attrs: nounwind
declare i8* @llvm.coro.begin(token, i8* writeonly) #2

; Function Attrs: argmemonly nounwind readonly
declare i8* @llvm.coro.free(token, i8* nocapture readonly) #0

; Function Attrs: nounwind
declare token @llvm.coro.save(i8*) #2

; Function Attrs: nounwind
declare i8 @llvm.coro.suspend(token, i1) #2

; Function Attrs: nounwind
declare i1 @llvm.coro.end(i8*, i1) #2

declare i8* @malloc(i64)

declare void @free(i8*)

declare i32 @submit_it(i8*, i8*)

declare i32 @outcome_tag(i8*)

declare i32 @outcome_count(i8*)

declare i8 @copied_first(i8*)

declare void @store_valid(i8*, i1)

declare void @cleanup_req(i8*)

define i8* @foo(i32 %n, i8* %op, i8* %buf) {
entry:
  %size.ext = zext i32 32 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %foo.Frame*
  %resume.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  store void (%foo.Frame*)* @foo.resume, void (%foo.Frame*)** %resume.addr, align 8
  %0 = select i1 true, void (%foo.Frame*)* @foo.destroy, void (%foo.Frame*)* @foo.cleanup
  %destroy.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 1
  store void (%foo.Frame*)* %0, void (%foo.Frame*)** %destroy.addr, align 8
  %op.spill.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  store i8* %op, i8** %op.spill.addr, align 8
  %n.spill.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 3
  store i32 %n, i32* %n.spill.addr, align 4
  %expected = add i32 %n, 41
  %rc = call i32 @submit_it(i8* %op, i8* %buf)
  %index.addr9 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 4
  store i1 false, i1* %index.addr9, align 1
  ret i8* %mem
}

define internal fastcc void @foo.resume(%foo.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.resume:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 0, label %suspend.exit [
    i8 0, label %resume.after
    i8 1, label %cleanup
  ]

resume.after:                                     ; preds = %AfterCoroSuspend
  %op.reload.addr7 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload8 = load i8*, i8** %op.reload.addr7, align 8
  %tag = call i32 @outcome_tag(i8* %op.reload8)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after
  %op.reload.addr5 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload6 = load i8*, i8** %op.reload.addr5, align 8
  call void @store_valid(i8* %op.reload6, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after
  %op.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload = load i8*, i8** %op.reload.addr, align 8
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 3
  %n.reload = load i32, i32* %n.reload.addr, align 4
  %expected4 = add i32 %n.reload, 41
  %count = call i32 @outcome_count(i8* %op.reload)
  %first = call i8 @copied_first(i8* %op.reload)
  %expected.byte = trunc i32 %expected4 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @store_valid(i8* %op.reload, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  store void (%foo.Frame*)* null, void (%foo.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend2

CoroSuspend2:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %CoroSuspend2
  br label %AfterCoroSuspend3

AfterCoroSuspend3:                                ; preds = %resume.1.landing
  switch i8 -1, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend3
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend3, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend3, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.resume
  br label %resume.0
}

define internal fastcc void @foo.destroy(%foo.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.destroy:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after
    i8 1, label %cleanup
  ]

resume.after:                                     ; preds = %AfterCoroSuspend
  %op.reload.addr7 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload8 = load i8*, i8** %op.reload.addr7, align 8
  %tag = call i32 @outcome_tag(i8* %op.reload8)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after
  %op.reload.addr5 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload6 = load i8*, i8** %op.reload.addr5, align 8
  call void @store_valid(i8* %op.reload6, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after
  %op.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload = load i8*, i8** %op.reload.addr, align 8
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 3
  %n.reload = load i32, i32* %n.reload.addr, align 4
  %expected4 = add i32 %n.reload, 41
  %count = call i32 @outcome_count(i8* %op.reload)
  %first = call i8 @copied_first(i8* %op.reload)
  %expected.byte = trunc i32 %expected4 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @store_valid(i8* %op.reload, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  store void (%foo.Frame*)* null, void (%foo.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend2

CoroSuspend2:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1:                                         ; preds = %resume.entry
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %resume.1, %CoroSuspend2
  %0 = phi i8 [ -1, %CoroSuspend2 ], [ 1, %resume.1 ]
  br label %AfterCoroSuspend3

AfterCoroSuspend3:                                ; preds = %resume.1.landing
  switch i8 %0, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend3
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend3, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend3, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.destroy
  %ResumeFn.addr1 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%foo.Frame*)*, void (%foo.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%foo.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

define internal fastcc void @foo.cleanup(%foo.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.cleanup:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after
    i8 1, label %cleanup
  ]

resume.after:                                     ; preds = %AfterCoroSuspend
  %op.reload.addr7 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload8 = load i8*, i8** %op.reload.addr7, align 8
  %tag = call i32 @outcome_tag(i8* %op.reload8)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %validate.failure

validate.failure:                                 ; preds = %resume.after
  %op.reload.addr5 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload6 = load i8*, i8** %op.reload.addr5, align 8
  call void @store_valid(i8* %op.reload6, i1 false)
  br label %final_suspend

validate.success:                                 ; preds = %resume.after
  %op.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %op.reload = load i8*, i8** %op.reload.addr, align 8
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 3
  %n.reload = load i32, i32* %n.reload.addr, align 4
  %expected4 = add i32 %n.reload, 41
  %count = call i32 @outcome_count(i8* %op.reload)
  %first = call i8 @copied_first(i8* %op.reload)
  %expected.byte = trunc i32 %expected4 to i8
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %bytes.ok, %count.ok
  call void @store_valid(i8* %op.reload, i1 %valid)
  br label %final_suspend

final_suspend:                                    ; preds = %validate.success, %validate.failure
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  store void (%foo.Frame*)* null, void (%foo.Frame*)** %ResumeFn.addr, align 8
  br label %CoroSuspend2

CoroSuspend2:                                     ; preds = %CoroSave1
  br label %resume.1.landing

resume.1:                                         ; preds = %resume.entry
  br label %resume.1.landing

resume.1.landing:                                 ; preds = %resume.1, %CoroSuspend2
  %0 = phi i8 [ -1, %CoroSuspend2 ], [ 1, %resume.1 ]
  br label %AfterCoroSuspend3

AfterCoroSuspend3:                                ; preds = %resume.1.landing
  switch i8 %0, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]

final.trap:                                       ; preds = %AfterCoroSuspend3
  unreachable

cleanup:                                          ; preds = %AfterCoroSuspend3, %AfterCoroSuspend
  %need.free = icmp ne i8* null, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* null)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend3, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.cleanup
  %ResumeFn.addr1 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%foo.Frame*)*, void (%foo.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%foo.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
