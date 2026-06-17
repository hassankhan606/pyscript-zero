# Example ToyLang programs
# Run: python main.py examples/programs.tl

# ── Bubble Sort ──────────────────────────────────────────────
fn bubble_sort(arr) {
    let n = len(arr)
    let i = 0
    while (i < n) {
        let j = 0
        while (j < n - i - 1) {
            if (arr[j] > arr[j + 1]) {
                let temp = arr[j]
                arr[j] = arr[j + 1]
                arr[j + 1] = temp
            }
            j = j + 1
        }
        i = i + 1
    }
    return arr
}

let data = [64, 34, 25, 12, 22, 11, 90]
print("Before: " + str(data))
bubble_sort(data)
print("After:  " + str(data))

# ── Is Prime ─────────────────────────────────────────────────
fn is_prime(n) {
    if (n < 2) { return false }
    let i = 2
    while (i * i <= n) {
        if (n % i == 0) { return false }
        i = i + 1
    }
    return true
}

print("Primes up to 50:")
let n = 2
while (n <= 50) {
    if (is_prime(n)) { print(n) }
    n = n + 1
}
