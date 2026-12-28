; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step56/build/migrationawait.ll'
source_filename = "migrationawait.kolt"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

%readValue.coro.Frame = type { void (%readValue.coro.Frame*)*, void (%readValue.coro.Frame*)*, i8*, i64, i32, i1 }
%caller.coro.Frame = type { void (%caller.coro.Frame*)*, void (%caller.coro.Frame*)*, i8*, i32, i1 }

@readValue.coro.resumers = private constant [3 x void (%readValue.coro.Frame*)*] [void (%readValue.coro.Frame*)* @readValue.coro.resume, void (%readValue.coro.Frame*)* @readValue.coro.destroy, void (%readValue.coro.Frame*)* @readValue.coro.cleanup]
@caller.coro.resumers = private constant [3 x void (%caller.coro.Frame*)*] [void (%caller.coro.Frame*)* @caller.coro.resume, void (%caller.coro.Frame*)* @caller.coro.destroy, void (%caller.coro.Frame*)* @caller.coro.cleanup]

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

declare i64 @kolt_clr_reader_read_async()

declare i32 @kolt_clr_task_is_completed(i64)

declare i32 @kolt_clr_task_result_i32(i64)

declare i32 @kolt_clr_task_is_faulted(i64)

declare i32 @kolt_clr_task_fault_code(i64)

declare i32 @kolt_clr_task_is_canceled(i64)

declare i32 @kolt_clr_task_cancel_code(i64)

declare i32 @kolt_clr_task_release(i64)

declare i32 @kolt_clr_task_register_continuation(i64, i8*)

declare i8* @kolt_clr_token_create()

declare void @kolt_clr_resume_trace(i32, i8*)

declare i1 @kolt_clr_token_is_retired(i8*)

declare void @kolt_clr_token_retired_trace(i8*, i32)

declare i32 @kolt_clr_token_ownership_try_resume(i8*)

declare void @kolt_clr_token_ownership_refused_trace(i8*)

declare i32 @kolt_clr_token_ownership_release_resume(i8*)

declare i8* @kolt_clr_token_resolve_handle(i8*)

declare void @kolt_clr_token_stale_trace(i8*)

declare void @kolt_clr_coro_probe_before(i8*)

declare void @kolt_clr_coro_probe_after(i8*)

define i1 @kolt_coro_done(i8* %0) {
entry:
  %1 = bitcast i8* %0 to i8**
  %2 = load i8*, i8** %1, align 8
  %3 = icmp eq i8* %2, null
  ret i1 %3
}

define i32 @kolt_coro_is_done(i8* %0) {
entry:
  %done = call i1 @kolt_coro_done(i8* %0)
  %ext = zext i1 %done to i32
  ret i32 %ext
}

define void @kolt_coro_destroy(i8* %0) {
entry:
  %1 = bitcast i8* %0 to { i8*, i8* }*
  %2 = getelementptr inbounds { i8*, i8* }, { i8*, i8* }* %1, i32 0, i32 1
  %3 = load i8*, i8** %2, align 8
  %4 = bitcast i8* %3 to void (i8*)*
  call fastcc void %4(i8* %0)
  ret void
}

define internal void @kolt_token_try_claim_resume(i8* %tok, i32 %origin, i32* %payload.out, i32* %outcome.out) {
entry:
  %op = getelementptr inbounds i8, i8* %tok, i64 32
  %oq = bitcast i8* %op to i32*
  %outcome = load atomic i32, i32* %oq seq_cst, align 4
  %yp = getelementptr inbounds i8, i8* %tok, i64 36
  %yq = bitcast i8* %yp to i32*
  %acked = load atomic i32, i32* %yq seq_cst, align 4
  %has.outcome = icmp ne i32 %outcome, 0
  %has.ack = icmp ne i32 %acked, 0
  %or.cond = select i1 %has.outcome, i1 %has.ack, i1 false
  br i1 %or.cond, label %both, label %deferred

deferred:                                         ; preds = %entry
  %is.completion = icmp eq i32 %origin, 1
  br i1 %is.completion, label %deferred.completion, label %deferred.ack

deferred.completion:                              ; preds = %deferred
  call void @kolt_clr_resume_trace(i32 4, i8* %tok)
  br label %ret.deferred

deferred.ack:                                     ; preds = %deferred
  call void @kolt_clr_resume_trace(i32 5, i8* %tok)
  br label %ret.deferred

common.ret:                                       ; preds = %finish.result, %ret.deferred
  ret void

ret.deferred:                                     ; preds = %deferred.ack, %deferred.completion
  store i32 0, i32* %payload.out, align 4
  store i32 1, i32* %outcome.out, align 4
  br label %common.ret

both:                                             ; preds = %entry
  %rcp = getelementptr inbounds i8, i8* %tok, i64 24
  %rcq = bitcast i8* %rcp to i32*
  %cas = cmpxchg i32* %rcq, i32 0, i32 1 seq_cst seq_cst, align 4
  %old = extractvalue { i32, i1 } %cas, 0
  %won = icmp eq i32 %old, 0
  br i1 %won, label %claimed, label %refused

refused:                                          ; preds = %both
  call void @kolt_clr_resume_trace(i32 9, i8* %tok)
  br label %finish.result

claimed:                                          ; preds = %both
  %ogp = getelementptr inbounds i8, i8* %tok, i64 40
  %ogq = bitcast i8* %ogp to i32*
  store i32 %origin, i32* %ogq, align 4
  %rup = getelementptr inbounds i8, i8* %tok, i64 44
  %ruq = bitcast i8* %rup to i32*
  store i32 1, i32* %ruq, align 4
  call void @kolt_clr_resume_trace(i32 6, i8* %tok)
  %chp = getelementptr inbounds i8, i8* %tok, i64 0
  %chq = bitcast i8* %chp to i8**
  %child = load i8*, i8** %chq, align 8
  %0 = bitcast i8* %child to i8**
  %1 = load i8*, i8** %0, align 8
  %2 = icmp eq i8* %1, null
  br i1 %2, label %after.child, label %do.resume.child

do.resume.child:                                  ; preds = %claimed
  %3 = bitcast i8* %child to { i8*, i8* }*
  %4 = getelementptr inbounds { i8*, i8* }, { i8*, i8* }* %3, i32 0, i32 0
  %5 = load i8*, i8** %4, align 8
  %6 = bitcast i8* %5 to void (i8*)*
  call fastcc void %6(i8* %child)
  br label %after.child

after.child:                                      ; preds = %do.resume.child, %claimed
  %7 = bitcast i8* %child to i8**
  %8 = load i8*, i8** %7, align 8
  %9 = icmp eq i8* %8, null
  %cde = zext i1 %9 to i32
  %cdp = getelementptr inbounds i8, i8* %tok, i64 28
  %cdq = bitcast i8* %cdp to i32*
  store i32 %cde, i32* %cdq, align 4
  call void @kolt_clr_resume_trace(i32 2, i8* %tok)
  %pap = getelementptr inbounds i8, i8* %tok, i64 8
  %paq = bitcast i8* %pap to i8**
  %parent = load i8*, i8** %paq, align 8
  %hasp = icmp ne i8* %parent, null
  br i1 %hasp, label %check.parent, label %finish.exit

check.parent:                                     ; preds = %after.child
  %10 = bitcast i8* %parent to i8**
  %11 = load i8*, i8** %10, align 8
  %12 = icmp eq i8* %11, null
  br i1 %12, label %finish.exit, label %do.resume.parent

do.resume.parent:                                 ; preds = %check.parent
  %13 = bitcast i8* %parent to { i8*, i8* }*
  %14 = getelementptr inbounds { i8*, i8* }, { i8*, i8* }* %13, i32 0, i32 0
  %15 = load i8*, i8** %14, align 8
  %16 = bitcast i8* %15 to void (i8*)*
  call fastcc void %16(i8* %parent)
  br label %finish.exit

finish.exit:                                      ; preds = %do.resume.parent, %check.parent, %after.child
  call void @kolt_clr_resume_trace(i32 3, i8* %tok)
  %ownrel = call i32 @kolt_clr_token_ownership_release_resume(i8* %tok)
  br label %finish.result

finish.result:                                    ; preds = %finish.exit, %refused
  %resp = getelementptr inbounds i8, i8* %tok, i64 16
  %resq = bitcast i8* %resp to i32*
  %res = load i32, i32* %resq, align 4
  store i32 %res, i32* %payload.out, align 4
  store i32 0, i32* %outcome.out, align 4
  br label %common.ret
}

define void @kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out) {
entry:
  store i32 0, i32* %payload.out, align 4
  store i32 2, i32* %outcome.out, align 4
  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)
  %resolve.bad = icmp eq i8* %tok, null
  br i1 %resolve.bad, label %stale.gen, label %live.check

stale.gen:                                        ; preds = %entry
  call void @kolt_clr_token_stale_trace(i8* %hnd)
  ret void

live.check:                                       ; preds = %entry
  %own = call i32 @kolt_clr_token_ownership_try_resume(i8* %tok)
  %acq = icmp eq i32 %own, 1
  br i1 %acq, label %live, label %own.check.done

own.check.done:                                   ; preds = %live.check
  %done2 = icmp eq i32 %own, 2
  br i1 %done2, label %live, label %own.check.closed

own.check.closed:                                 ; preds = %own.check.done
  %closed = icmp eq i32 %own, 0
  br i1 %closed, label %own.refused.closed, label %is.retired

own.refused.closed:                               ; preds = %own.check.closed
  call void @kolt_clr_token_ownership_refused_trace(i8* %tok)
  ret void

is.retired:                                       ; preds = %own.check.closed
  call void @kolt_clr_token_retired_trace(i8* %tok, i32 1)
  ret void

live:                                             ; preds = %own.check.done, %live.check
  call void @kolt_clr_resume_trace(i32 1, i8* %tok)
  %op = getelementptr inbounds i8, i8* %tok, i64 32
  %oq = bitcast i8* %op to i32*
  store atomic i32 1, i32* %oq seq_cst, align 4
  fence seq_cst
  call void @kolt_token_try_claim_resume(i8* %tok, i32 1, i32* %payload.out, i32* %outcome.out)
  ret void
}

define void @kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out) {
entry:
  store i32 0, i32* %payload.out, align 4
  store i32 2, i32* %outcome.out, align 4
  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)
  %resolve.bad = icmp eq i8* %tok, null
  br i1 %resolve.bad, label %stale.gen, label %live.check

stale.gen:                                        ; preds = %entry
  call void @kolt_clr_token_stale_trace(i8* %hnd)
  ret void

live.check:                                       ; preds = %entry
  %retired = call i1 @kolt_clr_token_is_retired(i8* %tok)
  br i1 %retired, label %is.retired, label %live

is.retired:                                       ; preds = %live.check
  call void @kolt_clr_token_retired_trace(i8* %tok, i32 2)
  ret void

live:                                             ; preds = %live.check
  call void @kolt_clr_resume_trace(i32 11, i8* %tok)
  %yp = getelementptr inbounds i8, i8* %tok, i64 36
  %yq = bitcast i8* %yp to i32*
  store atomic i32 1, i32* %yq seq_cst, align 4
  fence seq_cst
  call void @kolt_token_try_claim_resume(i8* %tok, i32 2, i32* %payload.out, i32* %outcome.out)
  ret void
}

define i8* @readValue.coro(i32 %seed, i8* %tok) {
entry:
  %size.ext = zext i32 40 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %readValue.coro.Frame*
  %resume.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%readValue.coro.Frame*)* @readValue.coro.resume, void (%readValue.coro.Frame*)** %resume.addr, align 8
  %0 = select i1 true, void (%readValue.coro.Frame*)* @readValue.coro.destroy, void (%readValue.coro.Frame*)* @readValue.coro.cleanup
  %destroy.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 1
  store void (%readValue.coro.Frame*)* %0, void (%readValue.coro.Frame*)** %destroy.addr, align 8
  %tok.spill.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  store i8* %tok, i8** %tok.spill.addr, align 8
  %seed.spill.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 4
  store i32 %seed, i32* %seed.spill.addr, align 4
  %index.addr27 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 5
  store i1 false, i1* %index.addr27, align 1
  %tok.reload.addr17 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload18 = load i8*, i8** %tok.reload.addr17, align 8
  %v1 = getelementptr inbounds i8, i8* %tok.reload18, i64 0
  %v2 = bitcast i8* %v1 to i8**
  store i8* %mem, i8** %v2, align 8
  %v3 = call i64 @kolt_clr_reader_read_async()
  %v3.spill.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  store i64 %v3, i64* %v3.spill.addr, align 8
  %v4 = call i32 @kolt_clr_task_is_completed(i64 %v3)
  %v5 = icmp eq i32 %v4, 0
  br i1 %v5, label %await1.Register, label %await1.Completed

await1.Completed:                                 ; preds = %entry
  %tok.reload.addr15 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload16 = load i8*, i8** %tok.reload.addr15, align 8
  %seed.reload.addr5 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 4
  %seed.reload6 = load i32, i32* %seed.reload.addr5, align 4
  %v6 = call i32 @kolt_clr_task_result_i32(i64 %v3)
  %v7 = call i32 @kolt_clr_task_release(i64 %v3)
  %v8 = add i32 %seed.reload6, %v6
  %v9 = getelementptr inbounds i8, i8* %tok.reload16, i64 16
  %v10 = bitcast i8* %v9 to i32*
  store i32 %v8, i32* %v10, align 4
  %ResumeFn.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%readValue.coro.Frame*)* null, void (%readValue.coro.Frame*)** %ResumeFn.addr, align 8
  br label %AfterCoroEnd

await1.Register:                                  ; preds = %entry
  %tok.reload.addr13 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload14 = load i8*, i8** %tok.reload.addr13, align 8
  %v11 = call i32 @kolt_clr_task_register_continuation(i64 %v3, i8* %tok.reload14)
  call void @kolt_clr_coro_probe_before(i8* %tok.reload14)
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %await1.Register, %await1.Completed
  ret i8* %mem
}

define i8* @caller.coro(i32 %seed, i8* %tok) {
entry:
  %size.ext = zext i32 32 to i64
  %mem = call i8* @malloc(i64 %size.ext)
  %FramePtr = bitcast i8* %mem to %caller.coro.Frame*
  %resume.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%caller.coro.Frame*)* @caller.coro.resume, void (%caller.coro.Frame*)** %resume.addr, align 8
  %0 = select i1 true, void (%caller.coro.Frame*)* @caller.coro.destroy, void (%caller.coro.Frame*)* @caller.coro.cleanup
  %destroy.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 1
  store void (%caller.coro.Frame*)* %0, void (%caller.coro.Frame*)** %destroy.addr, align 8
  %tok.spill.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  store i8* %tok, i8** %tok.spill.addr, align 8
  %seed.spill.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 3
  store i32 %seed, i32* %seed.spill.addr, align 4
  %index.addr9 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 4
  store i1 false, i1* %index.addr9, align 1
  %tok.reload.addr7 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload8 = load i8*, i8** %tok.reload.addr7, align 8
  %seed.reload.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 3
  %seed.reload = load i32, i32* %seed.reload.addr, align 4
  %v1 = getelementptr inbounds i8, i8* %tok.reload8, i64 8
  %v2 = bitcast i8* %v1 to i8**
  store i8* %mem, i8** %v2, align 8
  %v3 = call i8* @readValue.coro(i32 %seed.reload, i8* %tok.reload8)
  %1 = bitcast i8* %v3 to i8**
  %2 = load i8*, i8** %1, align 8
  %3 = icmp eq i8* %2, null
  br i1 %3, label %final.mark, label %AfterCoroEnd

final.mark:                                       ; preds = %entry
  %tok.reload.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v10 = getelementptr inbounds i8, i8* %tok.reload, i64 20
  %v11 = bitcast i8* %v10 to i32*
  store i32 1, i32* %v11, align 4
  %ResumeFn.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%caller.coro.Frame*)* null, void (%caller.coro.Frame*)** %ResumeFn.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %entry, %final.mark
  ret i8* %mem
}

define i8* @caller(i32 %seed) {
entry:
  %tok = call i8* @kolt_clr_token_create()
  %h = call i8* @caller.coro(i32 %seed, i8* %tok)
  ret i8* %h
}

define i64 @obtainTask() {
entry:
  %v1 = call i64 @kolt_clr_reader_read_async()
  ret i64 %v1
}

; Function Attrs: argmemonly nounwind readonly
declare i8* @llvm.coro.subfn.addr(i8* nocapture readonly, i8) #0

; Function Attrs: alwaysinline
define private void @coro.devirt.trigger(i8* %0) #4 {
entry:
  ret void
}

define internal fastcc void @readValue.coro.resume(%readValue.coro.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.resume:
  %vFrame = bitcast %readValue.coro.Frame* %FramePtr to i8*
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
  %v3.reload.addr25 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload26 = load i64, i64* %v3.reload.addr25, align 8
  %tok.reload.addr11 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload12 = load i8*, i8** %tok.reload.addr11, align 8
  call void @kolt_clr_coro_probe_after(i8* %tok.reload12)
  %v12 = call i32 @kolt_clr_task_is_canceled(i64 %v3.reload26)
  %v13 = icmp ne i32 %v12, 0
  br i1 %v13, label %resume.after_cancel, label %resume.after_noncancel

resume.after_noncancel:                           ; preds = %resume.after_suspend
  %v3.reload.addr23 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload24 = load i64, i64* %v3.reload.addr23, align 8
  %v14 = call i32 @kolt_clr_task_is_faulted(i64 %v3.reload24)
  %v15 = icmp ne i32 %v14, 0
  br i1 %v15, label %resume.after_fault, label %resume.after_success

resume.after_success:                             ; preds = %resume.after_noncancel
  %v3.reload.addr21 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload22 = load i64, i64* %v3.reload.addr21, align 8
  %tok.reload.addr9 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload10 = load i8*, i8** %tok.reload.addr9, align 8
  %seed.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 4
  %seed.reload = load i32, i32* %seed.reload.addr, align 4
  %v16 = call i32 @kolt_clr_task_result_i32(i64 %v3.reload22)
  %v17 = call i32 @kolt_clr_task_release(i64 %v3.reload22)
  %v18 = add i32 %seed.reload, %v16
  %v19 = getelementptr inbounds i8, i8* %tok.reload10, i64 16
  %v20 = bitcast i8* %v19 to i32*
  store i32 %v18, i32* %v20, align 4
  %v21 = getelementptr inbounds i8, i8* %tok.reload10, i64 72
  %v22 = bitcast i8* %v21 to i32*
  store i32 0, i32* %v22, align 4
  %v23 = getelementptr inbounds i8, i8* %tok.reload10, i64 76
  %v24 = bitcast i8* %v23 to i32*
  store i32 0, i32* %v24, align 4
  %v25 = getelementptr inbounds i8, i8* %tok.reload10, i64 80
  %v26 = bitcast i8* %v25 to i32*
  store i32 0, i32* %v26, align 4
  br label %final_suspend

resume.after_fault:                               ; preds = %resume.after_noncancel
  %v3.reload.addr19 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload20 = load i64, i64* %v3.reload.addr19, align 8
  %tok.reload.addr7 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload8 = load i8*, i8** %tok.reload.addr7, align 8
  %v27 = call i32 @kolt_clr_task_fault_code(i64 %v3.reload20)
  %v28 = call i32 @kolt_clr_task_release(i64 %v3.reload20)
  %v29 = getelementptr inbounds i8, i8* %tok.reload8, i64 72
  %v30 = bitcast i8* %v29 to i32*
  store i32 2, i32* %v30, align 4
  %v31 = getelementptr inbounds i8, i8* %tok.reload8, i64 76
  %v32 = bitcast i8* %v31 to i32*
  store i32 %v27, i32* %v32, align 4
  %v33 = getelementptr inbounds i8, i8* %tok.reload8, i64 80
  %v34 = bitcast i8* %v33 to i32*
  store i32 0, i32* %v34, align 4
  %v35 = getelementptr inbounds i8, i8* %tok.reload8, i64 16
  %v36 = bitcast i8* %v35 to i32*
  store i32 -987654321, i32* %v36, align 4
  br label %final_suspend

resume.after_cancel:                              ; preds = %resume.after_suspend
  %v3.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload = load i64, i64* %v3.reload.addr, align 8
  %tok.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v37 = call i32 @kolt_clr_task_cancel_code(i64 %v3.reload)
  %v38 = call i32 @kolt_clr_task_release(i64 %v3.reload)
  %v39 = getelementptr inbounds i8, i8* %tok.reload, i64 72
  %v40 = bitcast i8* %v39 to i32*
  store i32 3, i32* %v40, align 4
  %v41 = getelementptr inbounds i8, i8* %tok.reload, i64 76
  %v42 = bitcast i8* %v41 to i32*
  store i32 %v37, i32* %v42, align 4
  %v43 = getelementptr inbounds i8, i8* %tok.reload, i64 80
  %v44 = bitcast i8* %v43 to i32*
  store i32 1, i32* %v44, align 4
  %v45 = getelementptr inbounds i8, i8* %tok.reload, i64 16
  %v46 = bitcast i8* %v45 to i32*
  store i32 -987654322, i32* %v46, align 4
  br label %final_suspend

final_suspend:                                    ; preds = %resume.after_cancel, %resume.after_fault, %resume.after_success
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%readValue.coro.Frame*)* null, void (%readValue.coro.Frame*)** %ResumeFn.addr, align 8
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

define internal fastcc void @readValue.coro.destroy(%readValue.coro.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.destroy:
  %vFrame = bitcast %readValue.coro.Frame* %FramePtr to i8*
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
  %v3.reload.addr25 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload26 = load i64, i64* %v3.reload.addr25, align 8
  %tok.reload.addr11 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload12 = load i8*, i8** %tok.reload.addr11, align 8
  call void @kolt_clr_coro_probe_after(i8* %tok.reload12)
  %v12 = call i32 @kolt_clr_task_is_canceled(i64 %v3.reload26)
  %v13 = icmp ne i32 %v12, 0
  br i1 %v13, label %resume.after_cancel, label %resume.after_noncancel

resume.after_noncancel:                           ; preds = %resume.after_suspend
  %v3.reload.addr23 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload24 = load i64, i64* %v3.reload.addr23, align 8
  %v14 = call i32 @kolt_clr_task_is_faulted(i64 %v3.reload24)
  %v15 = icmp ne i32 %v14, 0
  br i1 %v15, label %resume.after_fault, label %resume.after_success

resume.after_success:                             ; preds = %resume.after_noncancel
  %v3.reload.addr21 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload22 = load i64, i64* %v3.reload.addr21, align 8
  %tok.reload.addr9 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload10 = load i8*, i8** %tok.reload.addr9, align 8
  %seed.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 4
  %seed.reload = load i32, i32* %seed.reload.addr, align 4
  %v16 = call i32 @kolt_clr_task_result_i32(i64 %v3.reload22)
  %v17 = call i32 @kolt_clr_task_release(i64 %v3.reload22)
  %v18 = add i32 %seed.reload, %v16
  %v19 = getelementptr inbounds i8, i8* %tok.reload10, i64 16
  %v20 = bitcast i8* %v19 to i32*
  store i32 %v18, i32* %v20, align 4
  %v21 = getelementptr inbounds i8, i8* %tok.reload10, i64 72
  %v22 = bitcast i8* %v21 to i32*
  store i32 0, i32* %v22, align 4
  %v23 = getelementptr inbounds i8, i8* %tok.reload10, i64 76
  %v24 = bitcast i8* %v23 to i32*
  store i32 0, i32* %v24, align 4
  %v25 = getelementptr inbounds i8, i8* %tok.reload10, i64 80
  %v26 = bitcast i8* %v25 to i32*
  store i32 0, i32* %v26, align 4
  br label %final_suspend

resume.after_fault:                               ; preds = %resume.after_noncancel
  %v3.reload.addr19 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload20 = load i64, i64* %v3.reload.addr19, align 8
  %tok.reload.addr7 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload8 = load i8*, i8** %tok.reload.addr7, align 8
  %v27 = call i32 @kolt_clr_task_fault_code(i64 %v3.reload20)
  %v28 = call i32 @kolt_clr_task_release(i64 %v3.reload20)
  %v29 = getelementptr inbounds i8, i8* %tok.reload8, i64 72
  %v30 = bitcast i8* %v29 to i32*
  store i32 2, i32* %v30, align 4
  %v31 = getelementptr inbounds i8, i8* %tok.reload8, i64 76
  %v32 = bitcast i8* %v31 to i32*
  store i32 %v27, i32* %v32, align 4
  %v33 = getelementptr inbounds i8, i8* %tok.reload8, i64 80
  %v34 = bitcast i8* %v33 to i32*
  store i32 0, i32* %v34, align 4
  %v35 = getelementptr inbounds i8, i8* %tok.reload8, i64 16
  %v36 = bitcast i8* %v35 to i32*
  store i32 -987654321, i32* %v36, align 4
  br label %final_suspend

resume.after_cancel:                              ; preds = %resume.after_suspend
  %v3.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload = load i64, i64* %v3.reload.addr, align 8
  %tok.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v37 = call i32 @kolt_clr_task_cancel_code(i64 %v3.reload)
  %v38 = call i32 @kolt_clr_task_release(i64 %v3.reload)
  %v39 = getelementptr inbounds i8, i8* %tok.reload, i64 72
  %v40 = bitcast i8* %v39 to i32*
  store i32 3, i32* %v40, align 4
  %v41 = getelementptr inbounds i8, i8* %tok.reload, i64 76
  %v42 = bitcast i8* %v41 to i32*
  store i32 %v37, i32* %v42, align 4
  %v43 = getelementptr inbounds i8, i8* %tok.reload, i64 80
  %v44 = bitcast i8* %v43 to i32*
  store i32 1, i32* %v44, align 4
  %v45 = getelementptr inbounds i8, i8* %tok.reload, i64 16
  %v46 = bitcast i8* %v45 to i32*
  store i32 -987654322, i32* %v46, align 4
  br label %final_suspend

final_suspend:                                    ; preds = %resume.after_cancel, %resume.after_fault, %resume.after_success
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%readValue.coro.Frame*)* null, void (%readValue.coro.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%readValue.coro.Frame*)*, void (%readValue.coro.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%readValue.coro.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

define internal fastcc void @readValue.coro.cleanup(%readValue.coro.Frame* noalias nonnull align 8 dereferenceable(40) %FramePtr) {
entry.cleanup:
  %vFrame = bitcast %readValue.coro.Frame* %FramePtr to i8*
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
  %v3.reload.addr25 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload26 = load i64, i64* %v3.reload.addr25, align 8
  %tok.reload.addr11 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload12 = load i8*, i8** %tok.reload.addr11, align 8
  call void @kolt_clr_coro_probe_after(i8* %tok.reload12)
  %v12 = call i32 @kolt_clr_task_is_canceled(i64 %v3.reload26)
  %v13 = icmp ne i32 %v12, 0
  br i1 %v13, label %resume.after_cancel, label %resume.after_noncancel

resume.after_noncancel:                           ; preds = %resume.after_suspend
  %v3.reload.addr23 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload24 = load i64, i64* %v3.reload.addr23, align 8
  %v14 = call i32 @kolt_clr_task_is_faulted(i64 %v3.reload24)
  %v15 = icmp ne i32 %v14, 0
  br i1 %v15, label %resume.after_fault, label %resume.after_success

resume.after_success:                             ; preds = %resume.after_noncancel
  %v3.reload.addr21 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload22 = load i64, i64* %v3.reload.addr21, align 8
  %tok.reload.addr9 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload10 = load i8*, i8** %tok.reload.addr9, align 8
  %seed.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 4
  %seed.reload = load i32, i32* %seed.reload.addr, align 4
  %v16 = call i32 @kolt_clr_task_result_i32(i64 %v3.reload22)
  %v17 = call i32 @kolt_clr_task_release(i64 %v3.reload22)
  %v18 = add i32 %seed.reload, %v16
  %v19 = getelementptr inbounds i8, i8* %tok.reload10, i64 16
  %v20 = bitcast i8* %v19 to i32*
  store i32 %v18, i32* %v20, align 4
  %v21 = getelementptr inbounds i8, i8* %tok.reload10, i64 72
  %v22 = bitcast i8* %v21 to i32*
  store i32 0, i32* %v22, align 4
  %v23 = getelementptr inbounds i8, i8* %tok.reload10, i64 76
  %v24 = bitcast i8* %v23 to i32*
  store i32 0, i32* %v24, align 4
  %v25 = getelementptr inbounds i8, i8* %tok.reload10, i64 80
  %v26 = bitcast i8* %v25 to i32*
  store i32 0, i32* %v26, align 4
  br label %final_suspend

resume.after_fault:                               ; preds = %resume.after_noncancel
  %v3.reload.addr19 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload20 = load i64, i64* %v3.reload.addr19, align 8
  %tok.reload.addr7 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload8 = load i8*, i8** %tok.reload.addr7, align 8
  %v27 = call i32 @kolt_clr_task_fault_code(i64 %v3.reload20)
  %v28 = call i32 @kolt_clr_task_release(i64 %v3.reload20)
  %v29 = getelementptr inbounds i8, i8* %tok.reload8, i64 72
  %v30 = bitcast i8* %v29 to i32*
  store i32 2, i32* %v30, align 4
  %v31 = getelementptr inbounds i8, i8* %tok.reload8, i64 76
  %v32 = bitcast i8* %v31 to i32*
  store i32 %v27, i32* %v32, align 4
  %v33 = getelementptr inbounds i8, i8* %tok.reload8, i64 80
  %v34 = bitcast i8* %v33 to i32*
  store i32 0, i32* %v34, align 4
  %v35 = getelementptr inbounds i8, i8* %tok.reload8, i64 16
  %v36 = bitcast i8* %v35 to i32*
  store i32 -987654321, i32* %v36, align 4
  br label %final_suspend

resume.after_cancel:                              ; preds = %resume.after_suspend
  %v3.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 3
  %v3.reload = load i64, i64* %v3.reload.addr, align 8
  %tok.reload.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v37 = call i32 @kolt_clr_task_cancel_code(i64 %v3.reload)
  %v38 = call i32 @kolt_clr_task_release(i64 %v3.reload)
  %v39 = getelementptr inbounds i8, i8* %tok.reload, i64 72
  %v40 = bitcast i8* %v39 to i32*
  store i32 3, i32* %v40, align 4
  %v41 = getelementptr inbounds i8, i8* %tok.reload, i64 76
  %v42 = bitcast i8* %v41 to i32*
  store i32 %v37, i32* %v42, align 4
  %v43 = getelementptr inbounds i8, i8* %tok.reload, i64 80
  %v44 = bitcast i8* %v43 to i32*
  store i32 1, i32* %v44, align 4
  %v45 = getelementptr inbounds i8, i8* %tok.reload, i64 16
  %v46 = bitcast i8* %v45 to i32*
  store i32 -987654322, i32* %v46, align 4
  br label %final_suspend

final_suspend:                                    ; preds = %resume.after_cancel, %resume.after_fault, %resume.after_success
  br label %CoroSave1

CoroSave1:                                        ; preds = %final_suspend
  %ResumeFn.addr = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%readValue.coro.Frame*)* null, void (%readValue.coro.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %readValue.coro.Frame, %readValue.coro.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%readValue.coro.Frame*)*, void (%readValue.coro.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%readValue.coro.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

define internal fastcc void @caller.coro.resume(%caller.coro.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.resume:
  %vFrame = bitcast %caller.coro.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %resume.entry
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 0, label %suspend.exit [
    i8 0, label %resume.after_parent
    i8 1, label %cleanup
  ]

resume.after_parent:                              ; preds = %AfterCoroSuspend
  %tok.reload.addr5 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload6 = load i8*, i8** %tok.reload.addr5, align 8
  %v5 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v6 = bitcast i8* %v5 to i32*
  %v7 = load i32, i32* %v6, align 4
  %v8 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v9 = bitcast i8* %v8 to i32*
  store i32 %v7, i32* %v9, align 4
  br label %final.mark

final.mark:                                       ; preds = %resume.after_parent
  %tok.reload.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v10 = getelementptr inbounds i8, i8* %tok.reload, i64 20
  %v11 = bitcast i8* %v10 to i32*
  store i32 1, i32* %v11, align 4
  br label %CoroSave1

CoroSave1:                                        ; preds = %final.mark
  %ResumeFn.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%caller.coro.Frame*)* null, void (%caller.coro.Frame*)** %ResumeFn.addr, align 8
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

define internal fastcc void @caller.coro.destroy(%caller.coro.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.destroy:
  %vFrame = bitcast %caller.coro.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after_parent
    i8 1, label %cleanup
  ]

resume.after_parent:                              ; preds = %AfterCoroSuspend
  %tok.reload.addr5 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload6 = load i8*, i8** %tok.reload.addr5, align 8
  %v5 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v6 = bitcast i8* %v5 to i32*
  %v7 = load i32, i32* %v6, align 4
  %v8 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v9 = bitcast i8* %v8 to i32*
  store i32 %v7, i32* %v9, align 4
  br label %final.mark

final.mark:                                       ; preds = %resume.after_parent
  %tok.reload.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v10 = getelementptr inbounds i8, i8* %tok.reload, i64 20
  %v11 = bitcast i8* %v10 to i32*
  store i32 1, i32* %v11, align 4
  br label %CoroSave1

CoroSave1:                                        ; preds = %final.mark
  %ResumeFn.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%caller.coro.Frame*)* null, void (%caller.coro.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%caller.coro.Frame*)*, void (%caller.coro.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%caller.coro.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

define internal fastcc void @caller.coro.cleanup(%caller.coro.Frame* noalias nonnull align 8 dereferenceable(32) %FramePtr) {
entry.cleanup:
  %vFrame = bitcast %caller.coro.Frame* %FramePtr to i8*
  br label %resume.entry

resume.0:                                         ; preds = %Switch
  br label %resume.0.landing

resume.0.landing:                                 ; preds = %resume.0
  br label %AfterCoroSuspend

AfterCoroSuspend:                                 ; preds = %resume.0.landing
  switch i8 1, label %suspend.exit [
    i8 0, label %resume.after_parent
    i8 1, label %cleanup
  ]

resume.after_parent:                              ; preds = %AfterCoroSuspend
  %tok.reload.addr5 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload6 = load i8*, i8** %tok.reload.addr5, align 8
  %v5 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v6 = bitcast i8* %v5 to i32*
  %v7 = load i32, i32* %v6, align 4
  %v8 = getelementptr inbounds i8, i8* %tok.reload6, i64 16
  %v9 = bitcast i8* %v8 to i32*
  store i32 %v7, i32* %v9, align 4
  br label %final.mark

final.mark:                                       ; preds = %resume.after_parent
  %tok.reload.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 2
  %tok.reload = load i8*, i8** %tok.reload.addr, align 8
  %v10 = getelementptr inbounds i8, i8* %tok.reload, i64 20
  %v11 = bitcast i8* %v10 to i32*
  store i32 1, i32* %v11, align 4
  br label %CoroSave1

CoroSave1:                                        ; preds = %final.mark
  %ResumeFn.addr = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  store void (%caller.coro.Frame*)* null, void (%caller.coro.Frame*)** %ResumeFn.addr, align 8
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
  %ResumeFn.addr1 = getelementptr inbounds %caller.coro.Frame, %caller.coro.Frame* %FramePtr, i32 0, i32 0
  %1 = load void (%caller.coro.Frame*)*, void (%caller.coro.Frame*)** %ResumeFn.addr1, align 8
  %2 = icmp eq void (%caller.coro.Frame*)* %1, null
  br i1 %2, label %resume.1, label %Switch

Switch:                                           ; preds = %resume.entry
  br label %resume.0
}

attributes #0 = { argmemonly nounwind readonly }
attributes #1 = { nounwind readnone }
attributes #2 = { nounwind }
attributes #3 = { argmemonly nounwind }
attributes #4 = { alwaysinline }
