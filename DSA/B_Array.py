import sys
import bisect

def solve():
    # Fast I/O
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    it = iter(input_data)
    t_cases = int(next(it))
    
    for _ in range(t_cases):
        n = int(next(it))
        a = [int(next(it)) for _ in range(n)]
        
        results = [0] * n
        # This will store the elements a[j] for j > i in sorted order
        sorted_suffix = []
        
        # Iterate backwards to maintain the sorted suffix efficiently
        for i in range(n - 1, -1, -1):
            val_i = a[i]
            
            # Find elements smaller and larger than a[i] in the suffix
            idx_l = bisect.bisect_left(sorted_suffix, val_i)
            idx_r = bisect.bisect_right(sorted_suffix, val_i)
            
            # Generate sorted R boundaries for a[j] < a[i]
            # Condition: k <= (a_i + a_j - 1) // 2
            R = [(val_i + sorted_suffix[j] - 1) // 2 for j in range(idx_l)]
            
            # Generate sorted L boundaries for a[j] > a[i]
            # Condition: k >= (a_i + a_j) // 2 + 1
            L = [(val_i + sorted_suffix[j]) // 2 + 1 for j in range(idx_r, len(sorted_suffix))]
            
            # The maximum count could be at k = -infinity (all R's) or k = +infinity (all L's)
            best = max(len(R), len(L))
            
            # Use two pointers to check all k in L
            # f(k) = count(L <= k) + count(R >= k)
            p_r = 0
            len_r = len(R)
            len_l = len(L)
            for idx_l_ptr in range(len_l):
                k = L[idx_l_ptr]
                # If there are duplicates, only the last one gives the best count
                if idx_l_ptr + 1 < len_l and L[idx_l_ptr + 1] == k:
                    continue
                while p_r < len_r and R[p_r] < k:
                    p_r += 1
                # count(L <= k) is idx_l_ptr + 1
                # count(R >= k) is len_r - p_r
                best = max(best, (idx_l_ptr + 1) + (len_r - p_r))
                
            # Use two pointers to check all k in R
            p_l = 0
            for idx_r_ptr in range(len_r):
                k = R[idx_r_ptr]
                # If there are duplicates, only the first one gives the best count
                if idx_r_ptr > 0 and R[idx_r_ptr - 1] == k:
                    continue
                while p_l < len_l and L[p_l] <= k:
                    p_l += 1
                # count(L <= k) is p_l
                # count(R >= k) is len_r - idx_r_ptr
                best = max(best, p_l + (len_r - idx_r_ptr))
            
            results[i] = best
            # Maintain the sorted suffix for the next i
            bisect.insort(sorted_suffix, val_i)
        
        # Output results for the test case
        print(*(results))

if __name__ == "__main__":
    solve()