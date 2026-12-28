; ModuleID = '.pdca/issue-104-105/rv1/step9/probes/textbook.ll'
source_filename = ".pdca/issue-104-105/rv1/step9/probes/textbook.ll"

%foo.Frame = type { void (%foo.Frame*)*, void (%foo.Frame*)*, i32, i1 }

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

declare void @llvm.coro.resume(i8*)

declare void @llvm.coro.destroy(i8*)

; Function Attrs: argmemonly nounwind
declare i1 @llvm.coro.done(i8* nocapture readonly) #3

declare i8* @malloc(i64)

declare void @free(i8*)

declare void @print_it(i32)

define i8* @foo(i32 %n) {
entry:
  %size.ext = zext i32 24 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %foo.Frame*
  %resume.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 0
  store void (%foo.Frame*)* @foo.resume, void (%foo.Frame*)** %resume.addr, align 8
  %0 = select i1 true, void (%foo.Frame*)* @foo.destroy, void (%foo.Frame*)* @foo.cleanup
  %destroy.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 1
  store void (%foo.Frame*)* %0, void (%foo.Frame*)** %destroy.addr, align 8
  %n.spill.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  store i32 %n, i32* %n.spill.addr, align 4
  %index.addr1 = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 3
  store i1 false, i1* %index.addr1, align 1
  ret i8* %mem
}

define internal fastcc void @foo.resume(%foo.Frame* noalias nonnull align 8 dereferenceable(24) %FramePtr) {
entry.resume:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 0, label %suspend.exit [
    i8 0, label %resume
    i8 1, label %cleanup
  ]

resume:                                           ; preds = %AfterCoroSuspend
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %n.reload = load i32, i32* %n.reload.addr, align 4
  call void @print_it(i32 %n.reload)
  br label %cleanup

cleanup:                                          ; preds = %resume, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.resume
  br label %resume.0
}

define internal fastcc void @foo.destroy(%foo.Frame* noalias nonnull align 8 dereferenceable(24) %FramePtr) {
entry.destroy:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume
    i8 1, label %cleanup
  ]

resume:                                           ; preds = %AfterCoroSuspend
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %n.reload = load i32, i32* %n.reload.addr, align 4
  call void @print_it(i32 %n.reload)
  br label %cleanup

cleanup:                                          ; preds = %resume, %AfterCoroSuspend
  %need.free = icmp ne i8* %vFrame, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* %vFrame)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.destroy
  br label %resume.0
}

define internal fastcc void @foo.cleanup(%foo.Frame* noalias nonnull align 8 dereferenceable(24) %FramePtr) {
entry.cleanup:
  %vFrame = bitcast %foo.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume
    i8 1, label %cleanup
  ]

resume:                                           ; preds = %AfterCoroSuspend
  %n.reload.addr = getelementptr inbounds %foo.Frame, %foo.Frame* %FramePtr, i32 0, i32 2
  %n.reload = load i32, i32* %n.reload.addr, align 4
  call void @print_it(i32 %n.reload)
  br label %cleanup

cleanup:                                          ; preds = %resume, %AfterCoroSuspend
  %need.free = icmp ne i8* null, null
  br i1 %need.free, label %dyn.free, label %suspend.exit

dyn.free:                                         ; preds = %cleanup
  call void @free(i8* null)
  br label %suspend.exit

suspend.exit:                                     ; preds = %dyn.free, %cleanup, %AfterCoroSuspend
  br label %CoroEnd

CoroEnd:                                          ; preds = %suspend.exit
  ret void

resume.entry:                                     ; preds = %entry.cleanup
  br label %resume.0
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
