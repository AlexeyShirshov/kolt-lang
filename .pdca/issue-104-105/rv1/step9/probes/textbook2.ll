declare token @llvm.coro.id(i32, i8*, i8*, i8*)
declare i32 @llvm.coro.size.i32()
declare i1 @llvm.coro.alloc(token)
declare i8* @llvm.coro.begin(token, i8*)
declare i8* @llvm.coro.free(token, i8*)
declare token @llvm.coro.save(i8*)
declare i8 @llvm.coro.suspend(token, i1)
declare i1 @llvm.coro.end(i8*, i1)
declare void @llvm.coro.resume(i8*)
declare void @llvm.coro.destroy(i8*)
declare i1 @llvm.coro.done(i8*)
declare i8* @malloc(i64)
declare void @free(i8*)
declare void @print_it(i32)
declare i32 @submit_it(i8*)

define i8* @foo(i32 %n, i8* %op) #0 {
entry:
  %id = call token @llvm.coro.id(i32 0, i8* null, i8* null, i8* null)
  %need.alloc = call i1 @llvm.coro.alloc(token %id)
  br i1 %need.alloc, label %alloc, label %begin
alloc:
  %size = call i32 @llvm.coro.size.i32()
  %size.ext = zext i32 %size to i64
  %mem = call i8* @malloc(i64 %size.ext)
  br label %begin
begin:
  %mem.phi = phi i8* [ null, %entry ], [ %mem, %alloc ]
  %hdl = call i8* @llvm.coro.begin(token %id, i8* %mem.phi)
  %expected = add i32 %n, 41
  %rc = call i32 @submit_it(i8* %op)
  %save = call token @llvm.coro.save(i8* %hdl)
  %s = call i8 @llvm.coro.suspend(token %save, i1 false)
  switch i8 %s, label %suspend.exit [
    i8 0, label %resume
    i8 1, label %cleanup
  ]
resume:
  %exp8 = trunc i32 %expected to i8
  %exp32 = zext i8 %exp8 to i32
  call void @print_it(i32 %exp32)
  br label %final_suspend
final_suspend:
  %sf = call i8 @llvm.coro.suspend(token none, i1 true)
  switch i8 %sf, label %suspend.exit [
    i8 0, label %final.trap
    i8 1, label %cleanup
  ]
final.trap:
  unreachable
cleanup:
  %mem.free = call i8* @llvm.coro.free(token %id, i8* %hdl)
  %need.free = icmp ne i8* %mem.free, null
  br i1 %need.free, label %dyn.free, label %suspend.exit
dyn.free:
  call void @free(i8* %mem.free)
  br label %suspend.exit
suspend.exit:
  %e = call i1 @llvm.coro.end(i8* %hdl, i1 false)
  ret i8* %hdl
}

attributes #0 = { "coroutine.presplit" }
