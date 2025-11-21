"""
Global Cryptographic Parameters.
Novelty: We use a Composite Modulus constructed from small primes to allow
SIMD (Single Instruction Multiple Data) optimizations on standard CPUs.
"""

# # Novelty A: Small primes for CRT (Chinese Remainder Theorem)
# # Product of these forms the global modulus Q (~100 bits)
# SMALL_PRIMES = [65537, 65539, 65543, 65551, 65557, 65563, 65579, 65581]
# GLOBAL_MODULUS = 1
# for p in SMALL_PRIMES:
#     GLOBAL_MODULUS *= p

# # LWE Dimension
# LWE_N = 16 

# # Novelty B: Bounds for Rejection Sampling
# # To avoid ZK proofs, we reject keys/noise that fall into the tails of the distribution.
# BOUND_B_KEY = 2     # Secret keys must be small [-2, 2]
# BOUND_B_NOISE = 10  # Initial noise
# BOUND_B_SMUDGE = 10000 # Smudging noise for decryption shares (must be >> noise)

# # Scaling factor for message encoding
# SCALE_FACTOR = 100000





# --- FINAL PRODUCTION SETTINGS ---

# 1. Increase Dimension (N)
# N=768 is too weak for our large modulus.
# N=2048 is a decent balance for a Python demo (Secure-ish, slower).
# N=4096 or 8192 is required for Military-Grade security (But very slow in pure Python).
LWE_N = 2048  

# 2. Modulus (Keep your existing code)
SMALL_PRIMES = [
    65537, 65539, 65543, 65551, 65557, 65563, 65579, 65581,
    65599, 65609, 65617, 65629, 65633, 65647, 65651, 65657
] 
GLOBAL_MODULUS = 1
for p in SMALL_PRIMES:
    GLOBAL_MODULUS *= p

# 3. Noise Bounds (Slightly increased for larger N)
BOUND_B_KEY = 1      
BOUND_B_NOISE = 20   
BOUND_B_SMUDGE = 1000000 

# 4. Scale Factor (Kept high to beat the noise)
SCALE_FACTOR = 1000000000