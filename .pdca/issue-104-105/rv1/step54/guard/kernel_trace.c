/* Step 51 kernel-entry trace support (isolated prototype evidence code, not
 * the Kolt kernel and not the Step 46 guard): emitted at mutableAdd and
 * sharedRead entry by the generated IR so execution distinguishes a kernel
 * launch from the guard acquire call through the ABI. The accepted Step 46
 * lendguard.c is unchanged; this file only adds the trace sinks. Successor
 * of the Step 50 trace, which traced mutableAdd only. Step 54 adds entry
 * traces for the two guard-attempt kernels (sharedWriteAttempt,
 * readWrongBuf); the Step 51 functions are unchanged. */
#include <stdio.h>

void lend_trace_kernel_mutable(long buf, int token, int delta) {
    fprintf(stderr, "KERNEL_ENTER mutableAdd buf=0x%lx token=%d delta=%d\n", buf, token, delta);
    fflush(stderr);
}

void lend_trace_kernel_shared(long buf, int token) {
    fprintf(stderr, "KERNEL_ENTER sharedRead buf=0x%lx token=%d\n", buf, token);
    fflush(stderr);
}

void lend_trace_kernel_shared_write(long buf, int token, int delta) {
    fprintf(stderr, "KERNEL_ENTER sharedWriteAttempt buf=0x%lx token=%d delta=%d\n", buf, token, delta);
    fflush(stderr);
}

void lend_trace_kernel_read_wrong(long buf, long otherBuf, int token) {
    fprintf(stderr, "KERNEL_ENTER readWrongBuf buf=0x%lx otherBuf=0x%lx token=%d\n", buf, otherBuf, token);
    fflush(stderr);
}
