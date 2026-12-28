// Step 9 (#104) -- standalone C++20 LLVM IRBuilder generator for a minimal
// suspend-read coroutine. This program is NOT a C++ coroutine: it contains
// no co_await/co_yield and no Clang-generated coroutine IR as input. It
// builds one LLVM module through the LLVM C++ API (IRBuilder), verifies it,
// prints IR before coroutine lowering, runs the LLVM coroutine lowering
// passes (legacy PassManager: CoroEarly -> CoroSplit -> CoroElide ->
// CoroCleanup), verifies again, and prints IR after lowering.
//
// ABI chosen: switched-resume (llvm.coro.id / coro.begin with a handle;
// coro.resume / coro.destroy used by caller-side adapter helpers in the
// same generated module). The coroutine value %expected is computed from
// %seed before coro.save / adapter submit / coro.suspend and is used after
// resumption to validate the first copied byte published in the adapter
// operation record -- the live-across-suspend flow required by
// 104-LLVM-IR-1. Frame allocation follows the documented coro.alloc
// protocol (generator supplies @malloc via coro.size; @free is called only
// for the non-null block returned by coro.free in cleanup); request/buffer
// lifetime and outcome publication belong to the adapter (declared calls
// only: this step does not link libuv or execute the coroutine).
//
// Usage: gen <pre.ll> <post.ll>
// Prints VERIFY_PRE_OK / VERIFY_POST_OK and the target/version, exits 0 only
// if both verifications pass and lowering ran. Diagnostics go to stderr.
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

using namespace llvm;

static Function *declCoro(Module &M, Intrinsic::ID ID, Type *Ret,
                          ArrayRef<Type *> Params, const char *Name) {
  return Intrinsic::getDeclaration(&M, ID, Params);
  (void)Ret; (void)Name;
}

int main(int argc, char **argv) {
  if (argc != 3) {
    errs() << "usage: gen <pre.ll> <post.ll>\n";
    return 2;
  }
  LLVMContext Ctx;
  Module M("suspend_read_104", Ctx);
  M.setTargetTriple("x86_64-pc-linux-gnu");
  M.setDataLayout(DataLayout(
      "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"));

  IRBuilder<> B(Ctx);
  Type *I1 = B.getInt1Ty();
  Type *I8 = B.getInt8Ty();
  Type *I32 = B.getInt32Ty();
  Type *I64 = B.getInt64Ty();
  Type *TokenTy = Type::getTokenTy(Ctx);
  PointerType *PtrTy = B.getInt8PtrTy(); // i8* handle/memory pointer (typed-pointer ABI of LLVM 14)

  // Overloaded types only (LLVM 14 Intrinsics.td): coro.size<i32>,
  // coro.begin/free<ptr>; the rest have fixed argument types.
  auto coroId = declCoro(M, Intrinsic::coro_id, TokenTy, {}, "llvm.coro.id");
  auto coroSize = declCoro(M, Intrinsic::coro_size, I32, {I32}, "llvm.coro.size.i32");
  auto coroAlloc = declCoro(M, Intrinsic::coro_alloc, I1, {}, "llvm.coro.alloc");
  auto coroBegin = declCoro(M, Intrinsic::coro_begin, PtrTy, {PtrTy}, "llvm.coro.begin");
  auto coroSave = declCoro(M, Intrinsic::coro_save, TokenTy, {}, "llvm.coro.save");
  auto coroSuspend = declCoro(M, Intrinsic::coro_suspend, I8, {}, "llvm.coro.suspend");
  auto coroDone = declCoro(M, Intrinsic::coro_done, I1, {}, "llvm.coro.done");
  auto coroResume = declCoro(M, Intrinsic::coro_resume, Type::getVoidTy(Ctx), {}, "llvm.coro.resume");
  auto coroDestroy = declCoro(M, Intrinsic::coro_destroy, Type::getVoidTy(Ctx), {}, "llvm.coro.destroy");
  auto coroFree = declCoro(M, Intrinsic::coro_free, PtrTy, {PtrTy}, "llvm.coro.free");
  auto coroEnd = declCoro(M, Intrinsic::coro_end, I1, {}, "llvm.coro.end"); // LLVM14: coro.end(ptr,i1)->i1
  // LLVM 14 (this kit) CoroSplit recognizes the plain intrinsic names
  // below; declarations created by getDeclaration carry .p0i8 suffixes
  // (.begin.p0i8/.free.p0i8), which verify pre-lowering but are silently
  // not outlined by CoroSplit (probe runs step9-run-004 vs plain-name
  // probes in step9/logs/probe-v1plain.log). Renaming to the plain forms
  // keeps the same intrinsic IDs/types and lets lowering actually split.
  coroBegin->setName("llvm.coro.begin");
  coroFree->setName("llvm.coro.free");
  errs() << "STAGE intrinsics_declared\n";

  // External generator/adapter callees (declarations only; no linking or
  // execution of the generated coroutine happens in this step).
  auto mallocTy = FunctionType::get(PtrTy, {I64}, false);
  auto mallocFn = Function::Create(mallocTy, Function::ExternalLinkage, "malloc", &M);
  auto freeTy = FunctionType::get(Type::getVoidTy(Ctx), {PtrTy}, false);
  Function::Create(freeTy, Function::ExternalLinkage, "free", &M);
  auto freeFn = M.getFunction("free");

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

  // ---- coroutine ramp ----
  auto fnTy = FunctionType::get(PtrTy, {I32, PtrTy, PtrTy}, false);
  auto *F = Function::Create(fnTy, Function::ExternalLinkage, "suspend_read", &M);
  F->addFnAttr("coroutine.presplit"); // LLVM 14 string attribute (Function::isPresplitCoroutine)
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
  (void)mallocTy;
  Value *hdl = B.CreateCall(coroBegin, {id, memPhi}, "hdl");
  hdl->setName("hdl");
  Argument *seed = F->getArg(0);
  Argument *op = F->getArg(1);
  Argument *buf = F->getArg(2);
  Value *expected = B.CreateAdd(seed, B.getInt32(41), "expected");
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
  B.CreateCall(coroEnd, {hdl, B.getFalse()}); // LLVM 14 signature: (ptr, i1) -> i1
  B.CreateRet(hdl);

  // ---- caller/adapter-side helpers (outside the coroutine body) ----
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
  // ---- verify pre, snapshot, lower, verify post, snapshot ----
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
    // Still emit the post snapshot as failure evidence.
    std::error_code EC;
    raw_fd_ostream out(argv[2], EC);
    if (!EC) M.print(out, nullptr);
    return 1;
  }
  outs() << "VERIFY_POST_OK\n";
  {
    std::error_code EC;
    raw_fd_ostream out(argv[2], EC);
    if (EC) { errs() << "cannot open post path: " << EC.message() << "\n"; return 1; }
    M.print(out, nullptr);
  }
  outs() << "LOWERING_DONE target=" << M.getTargetTriple()
         << " version14\n";
  return 0;
}
