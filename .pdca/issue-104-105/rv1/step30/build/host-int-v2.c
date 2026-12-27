#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
int32_t compute(int32_t, int32_t);
static int parse32(const char *s, int32_t *out) {
  char *end = NULL;
  errno = 0;
  long v = strtol(s, &end, 10);
  if (errno || end == s || *end != '\0' || v < INT32_MIN || v > INT32_MAX) return 0;
  *out = (int32_t)v;
  return 1;
}
int main(int argc, char **argv) {
  if (argc != 3) { fprintf(stderr, "usage: %s <int32> <int32>\n", argv[0]); return 2; }
  int32_t args[2];
  for (int i = 0; i < 2; i++) {
    if (!parse32(argv[1 + i], &args[i])) {
      fprintf(stderr, "usage: %s <int32> <int32>\n", argv[0]);
      return 2;
    }
  }
  printf("%" PRId32 "\n", compute(args[0], args[1]));
  return 0;
}
