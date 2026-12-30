#include <stdint.h>
#include <stdlib.h>

typedef int32_t (*visitor)(int32_t *, int32_t);

int32_t *allocate(int32_t count)
{
    return malloc((size_t)count * sizeof(int32_t));
}

void release(int32_t *owner)
{
    free(owner);
}

int32_t visit(int32_t *data, int32_t count, visitor callback)
{
    return callback(data, count);
}

static int32_t native_probe(int32_t *data, int32_t count)
{
    return count + (data[0] & 1);
}

visitor baseline(void)
{
    return native_probe;
}

int32_t batch(int32_t *data, int32_t count, visitor callback,
              int32_t iterations, int64_t *sum)
{
    int64_t total = 0;
    int32_t complete = 0;
    for (; complete < iterations; ++complete)
        total += callback(data, count);
    *sum = total;
    return complete;
}
