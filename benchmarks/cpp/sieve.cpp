// Workload: sieve of Eratosthenes, prime counting. Deterministic integer checksum.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <vector>

static int64_t sieve(int n) {
    std::vector<bool> composite(static_cast<size_t>(n) + 1, false);
    int64_t count = 0, last = 0;
    for (int i = 2; i <= n; ++i) {
        if (!composite[static_cast<size_t>(i)]) {
            ++count;
            last = i;
            if (static_cast<int64_t>(i) * i <= n)
                for (int j = i * i; j <= n; j += i) composite[static_cast<size_t>(j)] = true;
        }
    }
    return count * 1000003 + last;
}

int main() {
    sieve(100000); // warmup untimed
    auto start = std::chrono::steady_clock::now();
    int64_t checksum = 0;
    for (int rep = 0; rep < 5; ++rep) checksum ^= sieve(5000000);
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
                       std::chrono::steady_clock::now() - start)
                       .count();
    std::printf("workload=sieve lang=cpp checksum=%lld elapsed_ms=%lld alloc_bytes=-1\n",
                static_cast<long long>(checksum), static_cast<long long>(elapsed));
    return 0;
}
