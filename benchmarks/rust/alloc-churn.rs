// Workload: allocation churn - many small discarded heap buffers.
use std::hint::black_box;
use std::time::Instant;

fn run() -> i64 {
    let mut state: u64 = 123456789;
    let mut checksum: i64 = 0;
    for i in 0..5000000u64 {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        let mut buf = vec![0u8; 64];
        buf[0] = (state & 0xFF) as u8;
        buf[63] = ((state >> 32) & 0xFF) as u8;
        if i % 100000 == 0 {
            checksum += buf[0] as i64 + buf[63] as i64;
        }
        black_box(&buf);
    }
    checksum
}

fn main() {
    run(); // warmup untimed
    let start = Instant::now();
    let mut checksum: i64 = 0;
    for _ in 0..3 {
        checksum ^= run();
    }
    let elapsed = start.elapsed().as_millis();
    println!("workload=alloc-churn lang=rust checksum={} elapsed_ms={} alloc_bytes=-1", checksum, elapsed);
}
