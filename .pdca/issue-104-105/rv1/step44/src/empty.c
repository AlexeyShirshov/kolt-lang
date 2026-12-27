/* Step 44 native empty call: same ABI signature as batch(), separate TU,
   noinline, returns x unchanged. Used only by the native-only control to
   measure the native loop + direct call with zero kernel work. */
#include <stdint.h>

__attribute__((noinline)) uint32_t empty_batch(uint32_t *a, uint32_t x, int n) {
    (void)a;
    (void)n;
    return x;
}
