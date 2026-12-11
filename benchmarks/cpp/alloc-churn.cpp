// Workload: allocation churn - many small discarded heap buffers.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

static int64_t run() {
    uint64_t state = 123456789ULL;
    int64_t checksum = 0;
    for (int64_t i = 0; i < 5000000; ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        std::vector<uint8_t> buf(64);
        buf[0] = static_cast<uint8_t>(state & 0xFF);
        buf[63] = static_cast<uint8_t>((state >> 32) & 0xFF);
        if (i % 100000 == 0) checksum += buf[0] + buf[63];
    }
    return checksum;
}

int main() {
    run(); // warmup untimed
    auto start = std::chrono::steady_clock::now();
    int64_t checksum = 0;
    for (int rep = 0; rep < 3; ++rep) checksum ^= run();
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
                       std::chrono::steady_clock::now() - start)
                       .count();
    std::printf("workload=alloc-churn lang=cpp checksum=%lld elapsed_ms=%lld alloc_bytes=-1\n",
                static_cast<long long>(checksum), static_cast<long long>(elapsed));
    return 0;
}
