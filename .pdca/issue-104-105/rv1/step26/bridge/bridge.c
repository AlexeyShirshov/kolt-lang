/* Step 26 boundary glue (native side).
 *
 * This file is the ABI boundary between the LLVM-generated Kolt function
 * and the managed adapter. It contains NO Kolt body logic: the generated
 * function decides whether to call kolt_clr_reader_read_async() at all
 * (source-sensitivity control: same bridge, nocall body -> zero calls).
 * The bridge only forwards to the managed callback registered by the host
 * at startup. Registration itself creates no Task: the managed callback is
 * invoked exclusively from inside a call made by the generated function.
 */
#include <stdio.h>

typedef long long (*kolt_callback_fn)(void);

static kolt_callback_fn g_cb = 0;
static long long g_calls = 0;

long long kolt_clr_reader_read_async(void)
{
    g_calls++;
    printf("BRIDGE_ENTER calls=%lld callback_set=%d\n", g_calls, g_cb != 0);
    fflush(stdout);
    if (!g_cb) {
        printf("BRIDGE_ERROR no_callback\n");
        fflush(stdout);
        return 0;
    }
    long long h = g_cb();
    printf("BRIDGE_EXIT handle=%lld calls=%lld\n", h, g_calls);
    fflush(stdout);
    return h;
}

void kolt_clr_set_callback(kolt_callback_fn cb)
{
    g_cb = cb;
    printf("BRIDGE_CALLBACK_REGISTERED\n");
    fflush(stdout);
}

long long kolt_clr_bridge_calls(void)
{
    return g_calls;
}
