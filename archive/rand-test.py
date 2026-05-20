from Crypto.PublicKey import ElGamal
from Crypto.Random import get_random_bytes
from Crypto.Util import number

def keygen_fast(bits=2048):
    """Fast ElGamal key generation using regular primes"""
    print(f"Generating {bits}-bit ElGamal key...")

    # Generate a regular prime (fast)
    p = number.getPrime(bits, get_random_bytes)

    # Find a generator g
    g = 2
    while pow(g, 2, p) == 1 or pow(g, (p - 1) // 2, p) == 1:
        g = number.getRandomRange(2, p - 1, get_random_bytes)

    # Generate private key x
    x = number.getRandomRange(2, p - 2, get_random_bytes)

    # Compute public key y = g^x mod p
    y = pow(g, x, p)

    # Construct ElGamal key object
    key = ElGamal.construct((p, g, y, x))

    print("Key generation complete!")
    return key


# Use this instead of ElGamal.generate()
key = keygen_fast(2048)  # Fast! Takes only seconds
public_key = key.publickey()

print(key)
print(public_key)