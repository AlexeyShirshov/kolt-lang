// Workload: sieve of Eratosthenes, prime counting. Deterministic integer checksum.
use std::time::Instant;

fn sieve(n: usize) -> i64 {
    let mut composite = vec![false; n + 1];
    let mut count: i64 = 0;
    let mut last: i64 = 0;
    let mut i = 2usize;
    while i <= n {
        if !composite[i] {
            count += 1;
            last = i as i64;
            if i as u64 * i as u64 <= n as u64 {
                let mut j = i * i;
                while j <= n {
                    composite[j] = true;
                    j += i;
                }
            }
        }
        i += 1;
    }
    count * 1000003 + last
}

fn main() {
    sieve(100000); // warmup untimed
    let start = Instant::now();
    let mut checksum: i64 = 0;
    for _ in 0..5 {
        checksum ^= sieve(5000000);
    }
    let elapsed = start.elapsed().as_millis();
    println!("workload=sieve lang=rust checksum={} elapsed_ms={} alloc_bytes=-1", checksum, elapsed);
}
