// Workload: generate u64 values (xorshift64), store, sort, weighted checksum.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <vector>

static int64_t run() {
    uint64_t state = 0x9E3779B97F4A7C15ULL;
    std::vector<int64_t> values;
    values.reserve(2000000);
    for (int i = 0; i < 2000000; ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        values.push_back(static_cast<int64_t>(state));
    }
    std::sort(values.begin(), values.end());
    uint64_t checksum = 0;
    for (size_t idx = 0; idx < values.size(); ++idx)
        checksum += static_cast<uint64_t>(values[idx]) * static_cast<uint64_t>(idx + 1);
    return static_cast<int64_t>(checksum ^ static_cast<uint64_t>(values.front()) ^ static_cast<uint64_t>(values.back()));
}

int main() {
    run(); // warmup untimed
    auto start = std::chrono::steady_clock::now();
    int64_t checksum = 0;
    for (int rep = 0; rep < 3; ++rep) checksum ^= run();
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
                       std::chrono::steady_clock::now() - start)
                       .count();
    std::printf("workload=collections lang=cpp checksum=%lld elapsed_ms=%lld alloc_bytes=-1\n",
                static_cast<long long>(checksum), static_cast<long long>(elapsed));
    return 0;
}
