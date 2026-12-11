// Workload: resource lifetime - write a temp file, read it back, checksum, delete.
use std::time::Instant;

fn run(path: &str) -> i64 {
    let mut state: u64 = 987654321;
    let mut bytes = vec![0u8; 1000000];
    for b in bytes.iter_mut() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        *b = (state & 0xFF) as u8;
    }
    std::fs::write(path, &bytes).expect("write");
    let read = std::fs::read(path).expect("read");
    let mut checksum: i64 = 0;
    for (j, b) in read.iter().enumerate() {
        checksum = checksum.wrapping_add(*b as i64 * (j + 1) as i64);
    }
    let _ = std::fs::remove_file(path);
    checksum
}

fn main() {
    let path = std::env::args().nth(1).unwrap_or_else(|| "bench-file-resource.tmp".to_string());
    run(&path); // warmup untimed
    let start = Instant::now();
    let mut checksum: i64 = 0;
    for _ in 0..5 {
        checksum ^= run(&path);
    }
    let elapsed = start.elapsed().as_millis();
    println!("workload=file-resource lang=rust checksum={} elapsed_ms={} alloc_bytes=-1", checksum, elapsed);
}
