import numpy as np
from .settings import SMALL_PRIMES, GLOBAL_MODULUS

class CRTEngine:
    """
    Novelty A: Arithmetic Engine using CRT.
    Instead of computing on large integers, we compute on vectors of small residues.
    This mimics how hardware accelerators optimize FHE.
    """
    
    @staticmethod
    def to_crt(value):
        """Convert a large integer to a vector of residues."""
        # Handle vector/matrix input
        if isinstance(value, np.ndarray):
            # Force Python list comprehension to handle potentially huge integers
            # before NumPy tries to cast them.
            if value.ndim == 1:
                return [np.array([int(x) % p for x in value], dtype=object) for p in SMALL_PRIMES]
            else:
                # Simplified scalar logic for this demo structure
                return [int(value) % p for p in SMALL_PRIMES]
        
        # Handle Scalar input
        val_int = int(value)
        return [val_int % p for p in SMALL_PRIMES]

    @staticmethod
    def from_crt(residues):
        """
        Reconstruct the large integer from residues using standard CRT algorithm.
        """
        result = 0
        for i, p in enumerate(SMALL_PRIMES):
            M_i = GLOBAL_MODULUS // p
            y_i = pow(M_i, -1, p) # Modular inverse
            
            # --- FIX: Force int() cast ---
            # residues[i] might be a numpy type (int32/int64). 
            # Multiplying it by M_i (huge int) inside NumPy causes overflow.
            # Converting to Python int() forces arbitrary precision arithmetic.
            res_val = int(residues[i]) if np.isscalar(residues[i]) else residues[i]
            
            result += res_val * M_i * y_i
            
        return result % GLOBAL_MODULUS

    @staticmethod
    def add(crt_a, crt_b):
        """Component-wise addition (SIMD friendly)."""
        return [(a + b) % p for a, b, p in zip(crt_a, crt_b, SMALL_PRIMES)]

    @staticmethod
    def subtract(crt_a, crt_b):
        """Component-wise subtraction."""
        return [(a - b) % p for a, b, p in zip(crt_a, crt_b, SMALL_PRIMES)]
    
    @staticmethod
    def multiply_scalar(crt_a, scalar):
        """Multiplication by a scalar."""
        return [(a * scalar) % p for a, p in zip(crt_a, SMALL_PRIMES)]