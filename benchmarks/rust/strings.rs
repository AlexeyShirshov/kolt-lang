// Workload: build a large string by appending formatted numbers, then scan it.
use std::fmt::Write as _;
use std::time::Instant;

fn run() -> i64 {
    let mut s = String::new();
    for i in 0..200000 {
        let _ = write!(s, "{},", i);
    }
    let mut checksum: i64 = 0;
    for (idx, b) in s.bytes().enumerate() {
        checksum = checksum.wrapping_add(b as i64 * (idx + 1) as i64);
    }
    checksum ^ s.len() as i64
}

fn main() {
    run(); // warmup untimed
    let start = Instant::now();
    let mut checksum: i64 = 0;
    for _ in 0..5 {
        checksum ^= run();
    }
    let elapsed = start.elapsed().as_millis();
    println!("workload=strings lang=rust checksum={} elapsed_ms={} alloc_bytes=-1", checksum, elapsed);
}
