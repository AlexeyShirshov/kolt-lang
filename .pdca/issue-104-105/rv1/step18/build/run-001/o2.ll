; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/ir/post-lowering.ll'
source_filename = "suspend_read_matrix_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

%suspend_read_small.Frame = type { void (%suspend_read_small.Frame*)*, void (%suspend_read_small.Frame*)*, i8*, i8*, i32, i1 }
%suspend_read_large.Frame = type { void (%suspend_read_large.Frame*)*, void (%suspend_read_large.Frame*)*, i8*, i8*, i32, i32, i32, i32, i32, i32, i32, i32, i32, i1 }

; Function Attrs: inaccessiblememonly mustprogress nofree nounwind willreturn
declare noalias noundef i8* @malloc(i64 noundef) local_unnamed_addr #0

; Function Attrs: inaccessiblemem_or_argmemonly mustprogress nounwind willreturn
declare void @free(i8* nocapture noundef) local_unnamed_addr #1

declare i32 @adapter_submit_read(i8*, i8*) local_unnamed_addr

declare void @adapter_cleanup_request_once(i8*) local_unnamed_addr

declare void @adapter_publish_submit_rejected(i8*, i32) local_unnamed_addr

declare i32 @adapter_outcome_tag(i8*) local_unnamed_addr

declare i32 @adapter_outcome_count(i8*) local_unnamed_addr

declare i8 @adapter_copied_first_byte(i8*) local_unnamed_addr

declare void @adapter_store_result_valid(i8*, i1) local_unnamed_addr

declare i32 @adapter_live_checksum(i8*) local_unnamed_addr

declare i32 @adapter_live_word(i8*, i32) local_unnamed_addr

; Function Attrs: noinline
define noalias i8* @suspend_read_small(i32 %0, i8* %1, i8* %2) local_unnamed_addr #2 {
entry:
  %mem = tail call dereferenceable_or_null(40) i8* @malloc(i64 40)
  %FramePtr = bitcast i8* %mem to %suspend_read_small.Frame*
  %resume.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read_small.Frame*)* @suspend_read_small.resume, void (%suspend_read_small.Frame*)** %resume.addr, align 8
  %destroy.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 1
  store void (%suspend_read_small.Frame*)* @suspend_read_small.destroy, void (%suspend_read_small.Frame*)** %destroy.addr, align 8
  %.spill.addr17 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 3
  store i8* %2, i8** %.spill.addr17, align 8
  %.spill.addr6 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 2
  store i8* %1, i8** %.spill.addr6, align 8
  %.spill.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %index.addr20 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 5
  store i1 false, i1* %index.addr20, align 1
  %rc = tail call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  tail call void @adapter_cleanup_request_once(i8* %1)
  tail call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  tail call void @adapter_store_result_valid(i8* %1, i1 false)
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %resume.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %submit.rejected, %entry
  ret i8* %mem
}

; Function Attrs: noinline
define noalias i8* @suspend_read_large(i32 %0, i8* %1, i8* %2) local_unnamed_addr #2 {
entry:
  %mem = tail call dereferenceable_or_null(72) i8* @malloc(i64 72)
  %FramePtr = bitcast i8* %mem to %suspend_read_large.Frame*
  %resume.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read_large.Frame*)* @suspend_read_large.resume, void (%suspend_read_large.Frame*)** %resume.addr, align 8
  %destroy.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 1
  store void (%suspend_read_large.Frame*)* @suspend_read_large.destroy, void (%suspend_read_large.Frame*)** %destroy.addr, align 8
  %.spill.addr25 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 3
  store i8* %2, i8** %.spill.addr25, align 8
  %.spill.addr14 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 2
  store i8* %1, i8** %.spill.addr14, align 8
  %.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %live.word.0 = tail call i32 @adapter_live_word(i8* %1, i32 0)
  %live.word.0.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 5
  store i32 %live.word.0, i32* %live.word.0.spill.addr, align 4
  %live.word.1 = tail call i32 @adapter_live_word(i8* %1, i32 1)
  %live.word.1.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 6
  store i32 %live.word.1, i32* %live.word.1.spill.addr, align 4
  %live.word.2 = tail call i32 @adapter_live_word(i8* %1, i32 2)
  %live.word.2.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 7
  store i32 %live.word.2, i32* %live.word.2.spill.addr, align 4
  %live.word.3 = tail call i32 @adapter_live_word(i8* %1, i32 3)
  %live.word.3.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 8
  store i32 %live.word.3, i32* %live.word.3.spill.addr, align 4
  %live.word.4 = tail call i32 @adapter_live_word(i8* %1, i32 4)
  %live.word.4.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 9
  store i32 %live.word.4, i32* %live.word.4.spill.addr, align 4
  %live.word.5 = tail call i32 @adapter_live_word(i8* %1, i32 5)
  %live.word.5.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 10
  store i32 %live.word.5, i32* %live.word.5.spill.addr, align 4
  %live.word.6 = tail call i32 @adapter_live_word(i8* %1, i32 6)
  %live.word.6.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 11
  store i32 %live.word.6, i32* %live.word.6.spill.addr, align 4
  %live.word.7 = tail call i32 @adapter_live_word(i8* %1, i32 7)
  %live.word.7.spill.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 12
  store i32 %live.word.7, i32* %live.word.7.spill.addr, align 4
  %index.addr28 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 13
  store i1 false, i1* %index.addr28, align 1
  %rc = tail call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  tail call void @adapter_cleanup_request_once(i8* %1)
  tail call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  tail call void @adapter_store_result_valid(i8* %1, i1 false)
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %resume.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %submit.rejected, %entry
  ret i8* %mem
}

; Function Attrs: noinline
define noalias i8* @call_entry_direct_small(i32 %0, i8* %1, i8* %2) local_unnamed_addr #2 {
entry:
  %entry.result = notail call i8* @suspend_read_small(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define noalias i8* @call_entry_direct_large(i32 %0, i8* %1, i8* %2) local_unnamed_addr #2 {
entry:
  %entry.result = notail call i8* @suspend_read_large(i32 %0, i8* %1, i8* %2)
  ret i8* %entry.result
}

; Function Attrs: noinline
define i8* @call_entry_indirect(i8* (i32, i8*, i8*)* nocapture readonly %0, i32 %1, i8* %2, i8* %3) local_unnamed_addr #2 {
entry:
  %entry.result = notail call i8* %0(i32 %1, i8* %2, i8* %3)
  ret i8* %entry.result
}

; Function Attrs: mustprogress nofree norecurse nosync nounwind readonly willreturn
define i1 @adapter_coro_done(i8* nocapture readonly %0) local_unnamed_addr #3 {
entry:
  %1 = bitcast i8* %0 to i8**
  %2 = load i8*, i8** %1, align 8
  %3 = icmp eq i8* %2, null
  ret i1 %3
}

define void @adapter_resume_or_destroy(i8* %0, i1 %1) local_unnamed_addr {
entry:
  %spec.select.idx = select i1 %1, i64 8, i64 0
  %spec.select = getelementptr i8, i8* %0, i64 %spec.select.idx
  %2 = bitcast i8* %spec.select to void (i8*)**
  %3 = load void (i8*)*, void (i8*)** %2, align 8
  tail call fastcc void %3(i8* %0)
  ret void
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_small.resume(%suspend_read_small.Frame* noalias nocapture nonnull align 8 dereferenceable(40) %FramePtr) #2 {
entry.resume:
  %.reload.addr11 = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = tail call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %CoroSave1

validate.success:                                 ; preds = %entry.resume
  %.reload.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 8
  %count = tail call i32 @adapter_outcome_count(i8* %.reload12)
  %first = tail call i8 @adapter_copied_first_byte(i8* %.reload12)
  %0 = trunc i32 %.reload to i8
  %expected.byte = add i8 %0, 41
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %count.ok, %bytes.ok
  br label %CoroSave1

CoroSave1:                                        ; preds = %entry.resume, %validate.success
  %.sink = phi i1 [ %valid, %validate.success ], [ false, %entry.resume ]
  tail call void @adapter_store_result_valid(i8* %.reload12, i1 %.sink)
  %ResumeFn.addr = getelementptr inbounds %suspend_read_small.Frame, %suspend_read_small.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read_small.Frame*)* null, void (%suspend_read_small.Frame*)** %ResumeFn.addr, align 8
  ret void
}

; Function Attrs: mustprogress noinline nounwind willreturn
define internal fastcc void @suspend_read_small.destroy(%suspend_read_small.Frame* noalias nocapture nonnull align 8 dereferenceable(40) %FramePtr) #4 {
entry.destroy:
  %vFrame = bitcast %suspend_read_small.Frame* %FramePtr to i8*
  tail call void @free(i8* nonnull %vFrame)
  ret void
}

; Function Attrs: noinline
define internal fastcc void @suspend_read_large.resume(%suspend_read_large.Frame* noalias nocapture nonnull align 8 dereferenceable(72) %FramePtr) #2 {
entry.resume:
  %.reload.addr19 = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 2
  %.reload20 = load i8*, i8** %.reload.addr19, align 8
  %tag = tail call i32 @adapter_outcome_tag(i8* %.reload20)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %CoroSave1

validate.success:                                 ; preds = %entry.resume
  %live.word.7.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 12
  %live.word.7.reload = load i32, i32* %live.word.7.reload.addr, align 8
  %live.word.6.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 11
  %live.word.6.reload = load i32, i32* %live.word.6.reload.addr, align 4
  %live.word.5.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 10
  %live.word.5.reload = load i32, i32* %live.word.5.reload.addr, align 8
  %live.word.4.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 9
  %live.word.4.reload = load i32, i32* %live.word.4.reload.addr, align 4
  %live.word.3.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 8
  %live.word.3.reload = load i32, i32* %live.word.3.reload.addr, align 8
  %live.word.2.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 7
  %live.word.2.reload = load i32, i32* %live.word.2.reload.addr, align 4
  %live.word.1.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 6
  %live.word.1.reload = load i32, i32* %live.word.1.reload.addr, align 8
  %live.word.0.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 5
  %live.word.0.reload = load i32, i32* %live.word.0.reload.addr, align 4
  %.reload.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 4
  %.reload = load i32, i32* %.reload.addr, align 8
  %live.acc.713 = add i32 %.reload, %live.word.7.reload
  %live.acc.612 = add i32 %.reload, %live.word.6.reload
  %live.acc.511 = add i32 %.reload, %live.word.5.reload
  %live.acc.410 = add i32 %.reload, %live.word.4.reload
  %live.acc.39 = add i32 %.reload, %live.word.3.reload
  %live.acc.28 = add i32 %.reload, %live.word.2.reload
  %live.acc.17 = add i32 %.reload, %live.word.1.reload
  %live.acc.06 = add i32 %.reload, %live.word.0.reload
  %count = tail call i32 @adapter_outcome_count(i8* %.reload20)
  %first = tail call i8 @adapter_copied_first_byte(i8* %.reload20)
  %0 = trunc i32 %.reload to i8
  %expected.byte = add i8 %0, 41
  %bytes.ok = icmp eq i8 %first, %expected.byte
  %count.ok = icmp ne i32 %count, 0
  %valid = and i1 %count.ok, %bytes.ok
  %live.want = tail call i32 @adapter_live_checksum(i8* %.reload20)
  %live.term.1 = mul i32 %live.acc.17, 3
  %live.sum.1 = add i32 %live.acc.06, %live.term.1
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
  br label %CoroSave1

CoroSave1:                                        ; preds = %entry.resume, %validate.success
  %.sink = phi i1 [ %valid.withlive, %validate.success ], [ false, %entry.resume ]
  tail call void @adapter_store_result_valid(i8* %.reload20, i1 %.sink)
  %ResumeFn.addr = getelementptr inbounds %suspend_read_large.Frame, %suspend_read_large.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read_large.Frame*)* null, void (%suspend_read_large.Frame*)** %ResumeFn.addr, align 8
  ret void
}

; Function Attrs: mustprogress noinline nounwind willreturn
define internal fastcc void @suspend_read_large.destroy(%suspend_read_large.Frame* noalias nocapture nonnull align 8 dereferenceable(72) %FramePtr) #4 {
entry.destroy:
  %vFrame = bitcast %suspend_read_large.Frame* %FramePtr to i8*
  tail call void @free(i8* nonnull %vFrame)
  ret void
}

attributes #0 = { inaccessiblememonly mustprogress nofree nounwind willreturn }
attributes #1 = { inaccessiblemem_or_argmemonly mustprogress nounwind willreturn }
attributes #2 = { noinline }
attributes #3 = { mustprogress nofree norecurse nosync nounwind readonly willreturn }
attributes #4 = { mustprogress noinline nounwind willreturn }
