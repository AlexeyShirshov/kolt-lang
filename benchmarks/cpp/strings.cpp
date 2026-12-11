// Workload: build a large string by appending formatted numbers, then scan it.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <string>

static int64_t run() {
    std::string s;
    s.reserve(1400000);
    for (int i = 0; i < 200000; ++i) {
        s.append(std::to_string(i));
        s.push_back(',');
    }
    uint64_t checksum = 0;
    for (size_t idx = 0; idx < s.size(); ++idx)
        checksum += static_cast<uint64_t>(static_cast<unsigned char>(s[idx])) *
                    static_cast<uint64_t>(idx + 1);
    return static_cast<int64_t>(checksum ^ static_cast<uint64_t>(s.size()));
}

int main() {
    run(); // warmup untimed
    auto start = std::chrono::steady_clock::now();
    int64_t checksum = 0;
    for (int rep = 0; rep < 5; ++rep) checksum ^= run();
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
                       std::chrono::steady_clock::now() - start)
                       .count();
    std::printf("workload=strings lang=cpp checksum=%lld elapsed_ms=%lld alloc_bytes=-1\n",
                static_cast<long long>(checksum), static_cast<long long>(elapsed));
    return 0;
}
