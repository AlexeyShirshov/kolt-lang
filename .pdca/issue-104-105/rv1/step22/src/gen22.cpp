// Step 22 (#104) -- standalone C++20 LLVM IRBuilder generator for ONE
// synchronous integer kernel, transition-free native baseline for #105.
//
// Exported C ABI (ordinary P/Invoke-suitable, plain SysV AMD64):
//   uint32_t sync_kernel_batch(uint32_t *a, uint32_t x, int32_t n,
//                              int64_t *p)
// LLVM 14 typed-pointer form:
//   define i32 @sync_kernel_batch(i32* %a, i32 %x, i32 %n, i64* %p)
// This matches the #62 C signature in .pdca/issue-62/rv1/gc/kernel.c
//   uint32_t batch(uint32_t *a, uint32_t x, int n, int64_t *p)
// and the #62 DllImport shape (uint*, uint, int, long*) -> uint.
// No structs by value, no floats, no varargs, no callback.
//
// Workload (source-derived from kernel.c / Program.cs, not guessed):
//   buffer: 4096 uint32_t, host-initialised a[j] = (uint32_t)j + 17
//   loop:   for i in [0,n): j = i & 4095
//             x = (x ^ a[j]) * 1664525u + 1013904223u   (unsigned wrap)
//             a[j] = x
//             if ((i & 255) == 255) *p++ = stamp();
//           *p = stamp(); return x;
//   Seeds / state carry: host chains batches, feeding returned x as the
//   next batch's x and retaining the same buffer (as Program.cs Main).
//   Progress stamps: positions/count identical to #62 (one after every
//   256 completed iterations, i.e. at i=255,511,..., plus one final
//   stamp at exit); stamp VALUES are CLOCK_MONOTONIC nanoseconds of the
//   current run and therefore differ from any #62 run. The external
//   stamp() declaration is satisfied by the host, using the identical
//   clock_gettime(CLOCK_MONOTONIC) body as kernel.c stamp() in the
//   timing binary, and by kernel.c's own stamp() in the verify binary.
//   Differing point vs #62: the symbol name is sync_kernel_batch (not
//   batch), and there is no managed caller in this step.
//
// Caller-provided storage contract:
//   a: writable storage for the uint32_t elements actually touched:
//      indices 0..min(n,4096)-1 for n>0 (a full 4096-element buffer is
//      the workload case; subsequent cycles reuse 0..4095). If n<=0, a
//      is never dereferenced. Natural 4-byte alignment.
//   p: writable int64_t slots, ALWAYS dereferenced at least once (the
//      final stamp), plus one slot per completed block of 256
//      iterations. Required slots = 1 + #{i in [0,n): i%256==255}
//      (n<=0 -> 1). Must be non-null. Natural 8-byte alignment.
//   a and p must not overlap in a way that corrupts the stamps/buffer
//   (workload allocates them separately); no restrict/noalias is
//   asserted in the IR, exactly as in the plain C signature.
//   n: signed 32-bit iteration count; n<=0 performs zero iterations.
//   x: input seed/state; returned x is the new state to carry forward.
//
// Usage: gen22 <out.ll>
#include "llvm/IR/DataLayout.h"
#include "llvm/IR/Function.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Type.h"
#include "llvm/IR/Verifier.h"
#include "llvm/Support/raw_ostream.h"

#include <string>

using namespace llvm;

int main(int argc, char **argv) {
  if (argc != 2) {
    errs() << "usage: gen22 <out.ll>\n";
    return 2;
  }
  LLVMContext Ctx;
  Module M("sync_kernel_104_step22", Ctx);
  M.setTargetTriple("x86_64-pc-linux-gnu");
  M.setDataLayout(DataLayout(
      "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"));

  IRBuilder<> B(Ctx);
  Type *I32 = B.getInt32Ty();
  Type *I64 = B.getInt64Ty();
  auto *I32Ptr = PointerType::get(I32, 0); // LLVM 14 typed pointers
  auto *I64Ptr = PointerType::get(I64, 0);

  // External progress stamp: int64_t stamp(void), provided by host /
  // by kernel.c in the verify binary. No arguments, no attributes.
  auto *stampTy = FunctionType::get(I64, {}, false);
  auto *stampFn = Function::Create(stampTy, Function::ExternalLinkage,
                                   "stamp", &M);

  // uint32_t sync_kernel_batch(uint32_t *a, uint32_t x, int32_t n, int64_t *p)
  auto *fnTy = FunctionType::get(I32, {I32Ptr, I32, I32, I64Ptr}, false);
  auto *F = Function::Create(fnTy, Function::ExternalLinkage,
                             "sync_kernel_batch", &M);
  F->setCallingConv(CallingConv::C);
  auto *entry = BasicBlock::Create(Ctx, "entry", F);
  auto *loop = BasicBlock::Create(Ctx, "loop", F);
  auto *body = BasicBlock::Create(Ctx, "body", F);
  auto *stampBB = BasicBlock::Create(Ctx, "stamp.progress", F);
  auto *contBB = BasicBlock::Create(Ctx, "body.cont", F);
  auto *exitBB = BasicBlock::Create(Ctx, "exit", F);

  Argument *aArg = F->getArg(0);
  Argument *xArg = F->getArg(1);
  Argument *nArg = F->getArg(2);
  Argument *pArg = F->getArg(3);
  aArg->setName("a");
  xArg->setName("x");
  nArg->setName("n");
  pArg->setName("p");

  B.SetInsertPoint(entry);
  B.CreateBr(loop);

  B.SetInsertPoint(loop);
  auto *iPhi = B.CreatePHI(I32, 2, "i");
  auto *xPhi = B.CreatePHI(I32, 2, "x.cur");
  auto *pPhi = B.CreatePHI(I64Ptr, 2, "p.cur");
  iPhi->addIncoming(B.getInt32(0), entry);
  xPhi->addIncoming(xArg, entry);
  pPhi->addIncoming(pArg, entry);
  Value *cond = B.CreateICmpSLT(iPhi, nArg, "has.next");
  B.CreateCondBr(cond, body, exitBB);

  B.SetInsertPoint(body);
  Value *j32 = B.CreateAnd(iPhi, B.getInt32(4095), "j");
  Value *j64 = B.CreateZExt(j32, I64, "j.ext");
  Value *ptr = B.CreateGEP(I32, aArg, {j64}, "a.j");
  Value *aval = B.CreateLoad(I32, ptr, "a.val");
  Value *xr = B.CreateXor(xPhi, aval, "x.xor.a");
  Value *mul = B.CreateMul(xr, B.getInt32(1664525), "x.mul");
  Value *newx = B.CreateAdd(mul, B.getInt32(1013904223), "x.next");
  B.CreateStore(newx, ptr);
  Value *imod = B.CreateAnd(iPhi, B.getInt32(255), "i.mod256");
  Value *isStamp = B.CreateICmpEQ(imod, B.getInt32(255), "is.stamp");
  B.CreateCondBr(isStamp, stampBB, contBB);

  B.SetInsertPoint(stampBB);
  Value *sv = B.CreateCall(stampFn, {}, "stamp.val");
  B.CreateStore(sv, pPhi);
  Value *pNext = B.CreateGEP(I64, pPhi, {B.getInt64(1)}, "p.next");
  B.CreateBr(contBB);

  B.SetInsertPoint(contBB);
  auto *pCont = B.CreatePHI(I64Ptr, 2, "p.cont");
  pCont->addIncoming(pPhi, body);
  pCont->addIncoming(pNext, stampBB);
  Value *iNext = B.CreateAdd(iPhi, B.getInt32(1), "i.next");
  B.CreateBr(loop);
  // Wire loop back-edges after cont is known.
  iPhi->addIncoming(iNext, contBB);
  xPhi->addIncoming(newx, contBB);
  pPhi->addIncoming(pCont, contBB);

  B.SetInsertPoint(exitBB);
  auto *pExit = B.CreatePHI(I64Ptr, 1, "p.exit");
  pExit->addIncoming(pPhi, loop);
  Value *fv = B.CreateCall(stampFn, {}, "stamp.final");
  B.CreateStore(fv, pExit);
  B.CreateRet(xPhi);
  (void)stampFn;

  errs() << "STAGE module_built\n";
  if (verifyModule(M, &errs())) {
    errs() << "VERIFY_FAILED\n";
    return 1;
  }
  outs() << "VERIFY_OK\n";
  std::error_code EC;
  raw_fd_ostream out(argv[1], EC);
  if (EC) {
    errs() << "cannot open out path: " << EC.message() << "\n";
    return 1;
  }
  M.print(out, nullptr);
  outs() << "GEN_DONE target=" << M.getTargetTriple()
         << " fn=sync_kernel_batch sig=i32(i32*,i32,i32,i64*)\n";
  return 0;
}
