; ModuleID = '/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll'
source_filename = "suspend_read_104"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"

%suspend_read.Frame = type { void (%suspend_read.Frame*)*, void (%suspend_read.Frame*)*, i8*, i8*, i32, i1 }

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

define noalias i8* @suspend_read(i32 %0, i8* %1, i8* %2) local_unnamed_addr {
entry:
  %mem = tail call dereferenceable_or_null(40) i8* @malloc(i64 40)
  %FramePtr = bitcast i8* %mem to %suspend_read.Frame*
  %resume.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read.Frame*)* @suspend_read.resume, void (%suspend_read.Frame*)** %resume.addr, align 8
  %destroy.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 1
  store void (%suspend_read.Frame*)* @suspend_read.destroy, void (%suspend_read.Frame*)** %destroy.addr, align 8
  %.spill.addr17 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 3
  store i8* %2, i8** %.spill.addr17, align 8
  %.spill.addr6 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 2
  store i8* %1, i8** %.spill.addr6, align 8
  %.spill.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 4
  store i32 %0, i32* %.spill.addr, align 4
  %index.addr20 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 5
  store i1 false, i1* %index.addr20, align 1
  %rc = tail call i32 @adapter_submit_read(i8* %1, i8* %2)
  %rejected = icmp slt i32 %rc, 0
  br i1 %rejected, label %submit.rejected, label %AfterCoroEnd

submit.rejected:                                  ; preds = %entry
  tail call void @adapter_cleanup_request_once(i8* %1)
  tail call void @adapter_publish_submit_rejected(i8* %1, i32 %rc)
  tail call void @adapter_store_result_valid(i8* %1, i1 false)
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %resume.addr, align 8
  br label %AfterCoroEnd

AfterCoroEnd:                                     ; preds = %submit.rejected, %entry
  ret i8* %mem
}

; Function Attrs: mustprogress nofree norecurse nosync nounwind readonly willreturn
define i1 @adapter_coro_done(i8* nocapture readonly %0) local_unnamed_addr #2 {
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

define internal fastcc void @suspend_read.resume(%suspend_read.Frame* noalias nocapture nonnull align 8 dereferenceable(40) %FramePtr) {
entry.resume:
  %.reload.addr11 = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 2
  %.reload12 = load i8*, i8** %.reload.addr11, align 8
  %tag = tail call i32 @adapter_outcome_tag(i8* %.reload12)
  %is.success = icmp eq i32 %tag, 1
  br i1 %is.success, label %validate.success, label %CoroSave1

validate.success:                                 ; preds = %entry.resume
  %.reload.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 4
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
  %ResumeFn.addr = getelementptr inbounds %suspend_read.Frame, %suspend_read.Frame* %FramePtr, i64 0, i32 0
  store void (%suspend_read.Frame*)* null, void (%suspend_read.Frame*)** %ResumeFn.addr, align 8
  ret void
}

; Function Attrs: mustprogress nounwind willreturn
define internal fastcc void @suspend_read.destroy(%suspend_read.Frame* noalias nocapture nonnull align 8 dereferenceable(40) %FramePtr) #3 {
entry.destroy:
  %vFrame = bitcast %suspend_read.Frame* %FramePtr to i8*
  tail call void @free(i8* nonnull %vFrame)
  ret void
}

attributes #0 = { inaccessiblememonly mustprogress nofree nounwind willreturn }
attributes #1 = { inaccessiblemem_or_argmemonly mustprogress nounwind willreturn }
attributes #2 = { mustprogress nofree norecurse nosync nounwind readonly willreturn }
attributes #3 = { mustprogress nounwind willreturn }
