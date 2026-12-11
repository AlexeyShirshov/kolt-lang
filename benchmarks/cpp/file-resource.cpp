// Workload: resource lifetime - write a temp file, read it back, checksum, delete.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <vector>

static int64_t run(const char* path) {
    uint64_t state = 987654321ULL;
    std::vector<uint8_t> bytes(1000000);
    for (size_t i = 0; i < bytes.size(); ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        bytes[i] = static_cast<uint8_t>(state & 0xFF);
    }
    {
        std::ofstream out(path, std::ios::binary);
        out.write(reinterpret_cast<const char*>(bytes.data()),
                  static_cast<std::streamsize>(bytes.size()));
    }
    std::vector<uint8_t> read(bytes.size());
    {
        std::ifstream in(path, std::ios::binary);
        in.read(reinterpret_cast<char*>(read.data()),
                static_cast<std::streamsize>(read.size()));
    }
    uint64_t checksum = 0;
    for (size_t j = 0; j < read.size(); ++j)
        checksum += static_cast<uint64_t>(read[j]) * static_cast<uint64_t>(j + 1);
    std::remove(path);
    return static_cast<int64_t>(checksum);
}

int main(int argc, char** argv) {
    const char* path = argc > 1 ? argv[1] : "bench-file-resource.tmp";
    run(path); // warmup untimed
    auto start = std::chrono::steady_clock::now();
    int64_t checksum = 0;
    for (int rep = 0; rep < 5; ++rep) checksum ^= run(path);
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
                       std::chrono::steady_clock::now() - start)
                       .count();
    std::printf("workload=file-resource lang=cpp checksum=%lld elapsed_ms=%lld alloc_bytes=-1\n",
                static_cast<long long>(checksum), static_cast<long long>(elapsed));
    return 0;
}
