// Workload: generate u64 values (xorshift64), store, sort, weighted checksum.
use std::time::Instant;

fn run() -> i64 {
    let mut state: u64 = 0x9E3779B97F4A7C15;
    let mut values: Vec<i64> = Vec::with_capacity(2000000);
    for _ in 0..2000000 {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        values.push(state as i64);
    }
    values.sort_unstable();
    let mut checksum: i64 = 0;
    for (idx, v) in values.iter().enumerate() {
        checksum = checksum.wrapping_add(v.wrapping_mul((idx + 1) as i64));
    }
    checksum ^ values[0] ^ values[values.len() - 1]
}

fn main() {
    run(); // warmup untimed
    let start = Instant::now();
    let mut checksum: i64 = 0;
    for _ in 0..3 {
        checksum ^= run();
    }
    let elapsed = start.elapsed().as_millis();
    println!("workload=collections lang=rust checksum={} elapsed_ms={} alloc_bytes=-1", checksum, elapsed);
}
