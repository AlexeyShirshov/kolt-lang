// Step 17 (#104) -- standalone C++20 LLVM IRBuilder generator for the
// indirect-call matrix: TWO generated suspend-read coroutine targets with
// the SAME calling ABI (i8* (i32, i8*, i8*)) but different live state
// across the suspension, plus three entry callers in the same module:
//   call_entry_direct_small / call_entry_direct_large  (direct calls)
//   call_entry_indirect(fn, seed, op, buf)             (indirect call
//        through the runtime-selected function-pointer argument)
// This program is NOT a C++ coroutine: no co_await/co_yield, no
// Clang-generated coroutine IR. It builds the module through the LLVM
// C++ API (IRBuilder), verifies it, prints IR before lowering, runs
// CoroEarly -> CoroSplit -> CoroElide -> CoroCleanup, verifies again,
// and prints IR after lowering.
//
// Live-state difference (104-INDIRECT-MATRIX-1):
//   small: %expected = seed+41 computed before coro.save / submit /
//          suspend, used after resume to validate the first byte.
//   large: additionally eight distinct i32 accumulators live.0..live.7
//          obtained from opaque adapter_live_word(op,i) calls plus the
//          seed BEFORE suspension (before coro.save) and really used
//          AFTER resume: their weighted checksum is compared against
//          adapter_live_checksum(op). External-call results cannot be
//          rematerialized by CoroSplit, so all eight spill to the frame
//          (a purely seed-derived value would be recomputed instead --
//          observed in the first probe, hence this design).
// Both targets perform the same real adapter_submit_read and handle the
// same success/reject paths as the accepted Step 9 coroutine; helper
// functions adapter_coro_done / adapter_resume_or_destroy are shared.
//
// Storage obligation for an unknown target (104-INDIRECT-MATRIX-2):
// the ABI carries only (seed, op, buf); there is NO caller-provided
// frame buffer, size or alignment argument. Each ramp allocates its
// own persistent frame from llvm.coro.size (the callee's own frame
// size) via malloc and returns the opaque handle; the indirect caller
// therefore needs only the function-pointer type, never the selected
// target's frame size/alignment.
//
// Usage: gen17 <pre.ll> <post.ll>
#include "llvm/IR/DataLayout.h"
#include "llvm/IR/Function.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/Intrinsics.h"
#include "llvm/IR/LegacyPassManager.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Type.h"
#include "llvm/IR/Verifier.h"
#include "llvm/Support/raw_ostream.h"
#include "llvm/Transforms/Coroutines.h"

#include <string>
#include <vector>

using namespace llvm;

static Function *declCoro(Module &M, Intrinsic::ID ID) {
  return Intrinsic::getDeclaration(&M, ID, {});
}

int main(int argc, char **argv) {
  if (argc != 3) {
    errs() << "usage: gen17 <pre.ll> <post.ll>\n";
    return 2;
  }
  LLVMContext Ctx;
  Module M("suspend_read_matrix_104", Ctx);
  M.setTargetTriple("x86_64-pc-linux-gnu");
  M.setDataLayout(DataLayout(
      "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"));

  IRBuilder<> B(Ctx);
  Type *I1 = B.getInt1Ty();
  Type *I8 = B.getInt8Ty();
  Type *I32 = B.getInt32Ty();
  Type *I64 = B.getInt64Ty();
  Type *TokenTy = Type::getTokenTy(Ctx);
  PointerType *PtrTy = B.getInt8PtrTy(); // LLVM 14 typed-pointer ABI

  auto coroId = declCoro(M, Intrinsic::coro_id);
  auto coroSize = Intrinsic::getDeclaration(&M, Intrinsic::coro_size, {I32});
  auto coroAlloc = declCoro(M, Intrinsic::coro_alloc);
  auto coroBegin = declCoro(M, Intrinsic::coro_begin);
  auto coroSave = declCoro(M, Intrinsic::coro_save);
  auto coroSuspend = declCoro(M, Intrinsic::coro_suspend);
  auto coroDone = declCoro(M, Intrinsic::coro_done);
  auto coroResume = declCoro(M, Intrinsic::coro_resume);
  auto coroDestroy = declCoro(M, Intrinsic::coro_destroy);
  auto coroFree = declCoro(M, Intrinsic::coro_free);
  auto coroEnd = declCoro(M, Intrinsic::coro_end);
  // LLVM 14 CoroSplit recognizes the plain intrinsic names (see Step 9).
  coroBegin->setName("llvm.coro.begin");
  coroFree->setName("llvm.coro.free");

  auto mallocTy = FunctionType::get(PtrTy, {I64}, false);
  auto mallocFn = Function::Create(mallocTy, Function::ExternalLinkage, "malloc", &M);
  auto freeTy = FunctionType::get(Type::getVoidTy(Ctx), {PtrTy}, false);
  auto freeFn = Function::Create(freeTy, Function::ExternalLinkage, "free", &M);
  (void)mallocFn;

  auto submitTy = FunctionType::get(I32, {PtrTy, PtrTy}, false);
  auto submitFn = Function::Create(submitTy, Function::ExternalLinkage, "adapter_submit_read", &M);
  auto cleanupTy = FunctionType::get(Type::getVoidTy(Ctx), {PtrTy}, false);
  auto cleanupFn = Function::Create(cleanupTy, Function::ExternalLinkage, "adapter_cleanup_request_once", &M);
  auto pubRejTy = FunctionType::get(Type::getVoidTy(Ctx), {PtrTy, I32}, false);
  auto pubRejFn = Function::Create(pubRejTy, Function::ExternalLinkage, "adapter_publish_submit_rejected", &M);
  auto tagTy = FunctionType::get(I32, {PtrTy}, false);
  auto tagFn = Function::Create(tagTy, Function::ExternalLinkage, "adapter_outcome_tag", &M);
  auto countTy = FunctionType::get(I32, {PtrTy}, false);
  auto countFn = Function::Create(countTy, Function::ExternalLinkage, "adapter_outcome_count", &M);
  auto firstTy = FunctionType::get(I8, {PtrTy}, false);
  auto firstFn = Function::Create(firstTy, Function::ExternalLinkage, "adapter_copied_first_byte", &M);
  auto storeTy = FunctionType::get(Type::getVoidTy(Ctx), {PtrTy, I1}, false);
  auto storeFn = Function::Create(storeTy, Function::ExternalLinkage, "adapter_store_result_valid", &M);
  auto liveTy = FunctionType::get(I32, {PtrTy}, false);
  auto liveFn = Function::Create(liveTy, Function::ExternalLinkage, "adapter_live_checksum", &M);
  auto wordTy = FunctionType::get(I32, {PtrTy, I32}, false);
  auto wordFn = Function::Create(wordTy, Function::ExternalLinkage, "adapter_live_word", &M);

  auto fnTy = FunctionType::get(PtrTy, {I32, PtrTy, PtrTy}, false);
  std::vector<Function *> ramps;

  auto makeTarget = [&](const char *name, bool large) -> Function * {
    auto *F = Function::Create(fnTy, Function::ExternalLinkage, name, &M);
    F->addFnAttr("coroutine.presplit");
    F->addFnAttr(Attribute::NoInline);
    auto *entry = BasicBlock::Create(Ctx, "entry", F);
    auto *allocBB = BasicBlock::Create(Ctx, "alloc", F);
    auto *beginBB = BasicBlock::Create(Ctx, "begin", F);
    auto *submitRejectedBB = BasicBlock::Create(Ctx, "submit.rejected", F);
    auto *suspendReadBB = BasicBlock::Create(Ctx, "suspend.read", F);
    auto *resumeBB = BasicBlock::Create(Ctx, "resume.after_suspend", F);
    auto *valFailBB = BasicBlock::Create(Ctx, "validate.failure", F);
    auto *valSuccBB = BasicBlock::Create(Ctx, "validate.success", F);
    auto *finalBB = BasicBlock::Create(Ctx, "final_suspend", F);
    auto *finalTrapBB = BasicBlock::Create(Ctx, "final.trap", F);
    auto *cleanupBB = BasicBlock::Create(Ctx, "cleanup", F);
    auto *dynFreeBB = BasicBlock::Create(Ctx, "dyn.free", F);
    auto *exitBB = BasicBlock::Create(Ctx, "suspend.exit", F);

    B.SetInsertPoint(entry);
    Value *id = B.CreateCall(coroId, {B.getInt32(0), ConstantPointerNull::get(PtrTy),
                                      ConstantPointerNull::get(PtrTy),
                                      ConstantPointerNull::get(PtrTy)}, "id");
    Value *needAlloc = B.CreateCall(coroAlloc, {id}, "need.alloc");
    B.CreateCondBr(needAlloc, allocBB, beginBB);

    B.SetInsertPoint(allocBB);
    Value *size = B.CreateCall(coroSize, {}, "size");
    Value *sizeExt = B.CreateZExt(size, I64, "size.ext");
    Value *mem = B.CreateCall(mallocFn, {sizeExt}, "mem");
    B.CreateBr(beginBB);

    B.SetInsertPoint(beginBB);
    auto *memPhi = B.CreatePHI(PtrTy, 2, "mem.phi");
    memPhi->addIncoming(ConstantPointerNull::get(PtrTy), entry);
    memPhi->addIncoming(mem, allocBB);
    Argument *seed = F->getArg(0);
    Argument *op = F->getArg(1);
    Argument *buf = F->getArg(2);
    Value *hdl = B.CreateCall(coroBegin, {id, memPhi}, "hdl");
    hdl->setName("hdl");
    Value *expected = B.CreateAdd(seed, B.getInt32(41), "expected");

    std::vector<Value *> live;
    if (large) {
      // Each accumulator starts from an opaque adapter word obtained
      // BEFORE suspension (an external call result cannot be
      // rematerialized by CoroSplit), so all eight values must be
      // spilled into the persistent frame to be used after resume.
      for (int i = 0; i < 8; ++i) {
        Value *w = B.CreateCall(wordFn, {op, B.getInt32(i)},
                                ("live.word." + std::to_string(i)).c_str());
        Value *acc = B.CreateAdd(w, seed,
                                 ("live.acc." + std::to_string(i)).c_str());
        live.push_back(acc);
      }
    }

    Value *save = B.CreateCall(coroSave, {hdl}, "save");
    Value *rc = B.CreateCall(submitFn, {op, buf}, "rc");
    Value *rejected = B.CreateICmpSLT(rc, B.getInt32(0), "rejected");
    B.CreateCondBr(rejected, submitRejectedBB, suspendReadBB);

    B.SetInsertPoint(submitRejectedBB);
    B.CreateCall(cleanupFn, {op});
    B.CreateCall(pubRejFn, {op, rc});
    B.CreateCall(storeFn, {op, B.getFalse()});
    B.CreateBr(finalBB);

    B.SetInsertPoint(suspendReadBB);
    Value *s = B.CreateCall(coroSuspend, {save, B.getFalse()}, "s");
    auto *sw1 = B.CreateSwitch(s, exitBB, 2);
    sw1->addCase(B.getInt8(0), resumeBB);
    sw1->addCase(B.getInt8(1), cleanupBB);

    B.SetInsertPoint(resumeBB);
    Value *tag = B.CreateCall(tagFn, {op}, "tag");
    Value *isSucc = B.CreateICmpEQ(tag, B.getInt32(1), "is.success");
    B.CreateCondBr(isSucc, valSuccBB, valFailBB);

    B.SetInsertPoint(valFailBB);
    B.CreateCall(storeFn, {op, B.getFalse()});
    B.CreateBr(finalBB);

    B.SetInsertPoint(valSuccBB);
    Value *count = B.CreateCall(countFn, {op}, "count");
    Value *first = B.CreateCall(firstFn, {op}, "first");
    Value *expByte = B.CreateTrunc(expected, I8, "expected.byte");
    Value *bytesOk = B.CreateICmpEQ(first, expByte, "bytes.ok");
    Value *countOk = B.CreateICmpNE(count, B.getInt32(0), "count.ok");
    Value *valid = B.CreateAnd(bytesOk, countOk, "valid");
    if (large) {
      Value *want = B.CreateCall(liveFn, {op}, "live.want");
      Value *sum = B.getInt32(0);
      for (int i = 0; i < 8; ++i) {
        Value *term = B.CreateMul(live[static_cast<size_t>(i)],
                                  B.getInt32(2 * i + 1),
                                  ("live.term." + std::to_string(i)).c_str());
        sum = B.CreateAdd(sum, term, ("live.sum." + std::to_string(i)).c_str());
      }
      Value *sumOk = B.CreateICmpEQ(sum, want, "live.ok");
      valid = B.CreateAnd(valid, sumOk, "valid.withlive");
    }
    B.CreateCall(storeFn, {op, valid});
    B.CreateBr(finalBB);

    B.SetInsertPoint(finalBB);
    Value *sf = B.CreateCall(coroSuspend,
                             {ConstantTokenNone::get(Ctx), B.getTrue()}, "sf");
    auto *sw2 = B.CreateSwitch(sf, exitBB, 2);
    sw2->addCase(B.getInt8(0), finalTrapBB);
    sw2->addCase(B.getInt8(1), cleanupBB);

    B.SetInsertPoint(finalTrapBB);
    B.CreateUnreachable();

    B.SetInsertPoint(cleanupBB);
    Value *memFree = B.CreateCall(coroFree, {id, hdl}, "mem.free");
    Value *needFree = B.CreateICmpNE(memFree, ConstantPointerNull::get(PtrTy), "need.free");
    B.CreateCondBr(needFree, dynFreeBB, exitBB);

    B.SetInsertPoint(dynFreeBB);
    B.CreateCall(freeFn, {memFree});
    B.CreateBr(exitBB);

    B.SetInsertPoint(exitBB);
    B.CreateCall(coroEnd, {hdl, B.getFalse()});
    B.CreateRet(hdl);
    ramps.push_back(F);
    return F;
  };

  Function *small = makeTarget("suspend_read_small", false);
  Function *large = makeTarget("suspend_read_large", true);
  (void)small; (void)large;

  // ---- entry callers (in-module, so opt/llc treatment covers them) ----
  auto makeDirect = [&](const char *name, Function *target) -> Function * {
    auto *F = Function::Create(fnTy, Function::ExternalLinkage, name, &M);
    F->addFnAttr(Attribute::NoInline);
    auto *bb = BasicBlock::Create(Ctx, "entry", F);
    B.SetInsertPoint(bb);
    // notail: keep the entry transfer a literal call instruction in
    // machine code at both O0 and O2 (a tail jmp/call conversion would
    // make direct-vs-indirect attribution harder to read in objdump).
    auto *call = B.CreateCall(target, {F->getArg(0), F->getArg(1), F->getArg(2)}, "entry.result");
    call->setTailCallKind(CallInst::TCK_NoTail);
    B.CreateRet(call);
    return F;
  };
  auto makeIndirect = [&]() -> Function * {
    auto indTy = FunctionType::get(PtrTy, {I32, PtrTy, PtrTy}, false);
    auto callTy = FunctionType::get(PtrTy, {PointerType::get(indTy, 0), I32, PtrTy, PtrTy}, false);
    auto *F = Function::Create(callTy, Function::ExternalLinkage, "call_entry_indirect", &M);
    F->addFnAttr(Attribute::NoInline);
    auto *bb = BasicBlock::Create(Ctx, "entry", F);
    B.SetInsertPoint(bb);
    auto *call = B.CreateCall(indTy, F->getArg(0), {F->getArg(1), F->getArg(2), F->getArg(3)}, "entry.result");
    call->setTailCallKind(CallInst::TCK_NoTail);
    B.CreateRet(call);
    return F;
  };
  makeDirect("call_entry_direct_small", small);
  makeDirect("call_entry_direct_large", large);
  makeIndirect();

  // ---- caller/adapter-side helpers (outside coroutine bodies) ----
  auto *doneFn = Function::Create(FunctionType::get(I1, {PtrTy}, false),
                                  Function::ExternalLinkage, "adapter_coro_done", &M);
  auto *dbb = BasicBlock::Create(Ctx, "entry", doneFn);
  B.SetInsertPoint(dbb);
  Value *done = B.CreateCall(coroDone, {doneFn->getArg(0)}, "done");
  B.CreateRet(done);

  auto *rdFn = Function::Create(
      FunctionType::get(Type::getVoidTy(Ctx), {PtrTy, I1}, false),
      Function::ExternalLinkage, "adapter_resume_or_destroy", &M);
  auto *rEntry = BasicBlock::Create(Ctx, "entry", rdFn);
  auto *rResume = BasicBlock::Create(Ctx, "resume", rdFn);
  auto *rDestroy = BasicBlock::Create(Ctx, "destroy", rdFn);
  B.SetInsertPoint(rEntry);
  B.CreateCondBr(rdFn->getArg(1), rDestroy, rResume);
  B.SetInsertPoint(rResume);
  B.CreateCall(coroResume, {rdFn->getArg(0)});
  B.CreateRetVoid();
  B.SetInsertPoint(rDestroy);
  B.CreateCall(coroDestroy, {rdFn->getArg(0)});
  B.CreateRetVoid();
  (void)freeFn;

  errs() << "STAGE module_built\n";
  if (verifyModule(M, &errs())) {
    errs() << "VERIFY_PRE_FAILED\n";
    return 1;
  }
  outs() << "VERIFY_PRE_OK\n";
  {
    std::error_code EC;
    raw_fd_ostream out(argv[1], EC);
    if (EC) { errs() << "cannot open pre path: " << EC.message() << "\n"; return 1; }
    M.print(out, nullptr);
  }

  legacy::PassManager PM;
  PM.add(createCoroEarlyLegacyPass());
  PM.add(createCoroSplitLegacyPass());
  PM.add(createCoroElideLegacyPass());
  PM.add(createCoroCleanupLegacyPass());
  PM.run(M);
  outs().flush();

  if (verifyModule(M, &errs())) {
    errs() << "VERIFY_POST_FAILED\n";
    std::error_code EC;
    raw_fd_ostream out(argv[2], EC);
    if (!EC) M.print(out, nullptr);
    return 1;
  }
  outs() << "VERIFY_POST_OK\n";
  {
    std::error_code EC;
    raw_fd_ostream out(argv[2], EC);
    if (!EC) M.print(out, nullptr);
  }
  outs() << "LOWERING_DONE target=" << M.getTargetTriple()
         << " version14 targets=suspend_read_small,suspend_read_large\n";
  return 0;
}
