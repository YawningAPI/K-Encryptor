# K-Encryptor

A hybrid cryptographic file encryption system implementing modern encryption standards for secure file transmission between two parties.

## Overview

K-Encryptor provides end-to-end encryption for file transfers using a combination of:
- **RSA-2048** for asymmetric key encryption
- **ChaCha20-Poly1305** for symmetric file encryption with authenticated encryption (AEAD)
- **RSA-PSS** for digital signatures with SHA-256

This hybrid approach combines the efficiency of symmetric encryption with the key distribution advantages of asymmetric cryptography.

## Key Features

- **Hybrid Encryption**: ChaCha20-Poly1305 for fast file encryption + RSA key wrapping
- **Digital Signatures**: RSA-PSS signatures ensure authenticity and non-repudiation
- **Authentication**: AEAD tags verify file integrity and prevent tampering
- **Secure Key Generation**: 2048-bit RSA key pairs with proper key management

## Architecture

```
Encryption Flow:
1. Generate random ChaCha20 symmetric key
2. Encrypt file with ChaCha20-Poly1305
3. Encrypt symmetric key with receiver's RSA public key
4. Sign encrypted file with sender's RSA private key
5. Write: [enc_key | nonce | tag | ciphertext] + signature

Decryption Flow:
1. Verify signature using sender's public key
2. Decrypt symmetric key using receiver's private key
3. Decrypt file using ChaCha20-Poly1305
4. Verify AEAD tag for integrity
```

## Installation

### Requirements
- Python 3.x
- `pycryptodome` - Cryptographic functions (RSA, ChaCha20)
- `cryptography` - Key serialization and signature operations

### Setup
```bash
pip install pycryptodome cryptography
```

## Usage

### Generate Key Pairs

```python
from K_Encryptor import generate_RSA_key_pair

# Generate sender keys (on sender's machine)
generate_RSA_key_pair("keys/sender_pvt_key.pem", "keys/sender_pub_key.pem")

# Generate receiver keys (on receiver's machine)
generate_RSA_key_pair("keys/receiver_pvt_key.pem", "keys/receiver_pub_key.pem")
```

### Encrypt a File (Sender)

```python
from K_Encryptor import encrypt_file

encrypt_file(
    plaintext_file="path/to/original.txt",
    encrypted_file="path/to/original.txt.enc",
    receiver_pub_key_path="keys/receiver_pub_key.pem",
    sender_pvt_key="keys/sender_pvt_key.pem",
    digital_signature_path="path/to/original.sig"
)
```

### Decrypt a File (Receiver)

```python
from K_Encryptor import decrypt_file

decrypt_file(
    encrypted_file="path/to/original.txt.enc",
    output_file="path/to/decrypted.txt",
    receiver_pvt_key_path="keys/receiver_pvt_key.pem",
    sender_pub_key_path="keys/sender_pub_key.pem",
    digital_signature_path="path/to/original.sig"
)
```

## File Structure

- **K-Encryptor.py** - Main encryption module (production code)
- **keys/** - Directory for RSA key pairs (gitignored)
  - `sender_pvt_key.pem` - Sender's private key
  - `sender_pub_key.pem` - Sender's public key
  - `receiver_pvt_key.pem` - Receiver's private key
  - `receiver_pub_key.pem` - Receiver's public key
- **test_file_dir/** - Test files and encrypted outputs
- **archive/** - Draft versions and experimental code

## Encrypted File Format

The encrypted file contains (in order):
1. **Encrypted Symmetric Key** (256 bytes) - ChaCha20 key encrypted with RSA-2048
2. **Nonce** (12 bytes) - ChaCha20-Poly1305 nonce
3. **Authentication Tag** (16 bytes) - AEAD tag for integrity verification
4. **Ciphertext** (variable) - Encrypted file data

Digital signature is stored separately in a `.sig` file.

## Security Considerations

- **Key Exchange**: Public keys should be exchanged through a secure, authenticated channel (in-person or verified digital signature)
- **Key Storage**: Keep private keys secure and never share them
- **Nonce Uniqueness**: ChaCha20 requires unique nonces; this implementation generates random nonces for each file
- **Signature Verification**: Always verify signatures before decrypting untrusted files
- **File Permissions**: Ensure encrypted files and signatures are properly restricted

## Dependencies

- `PyCryptodome` (Crypto module) - RSA key generation, ChaCha20-Poly1305 encryption
- `cryptography` (cryptography module) - Key serialization, signature operations

## Example Workflow

```python
# Initialize keys (one-time setup)
generate_RSA_key_pair("keys/sender_pvt_key.pem", "keys/sender_pub_key.pem")
generate_RSA_key_pair("keys/receiver_pvt_key.pem", "keys/receiver_pub_key.pem")

# Sender encrypts file
encrypt_file(
    "documents/secret.pdf",
    "documents/secret.pdf.enc",
    "keys/receiver_pub_key.pem",
    "keys/sender_pvt_key.pem",
    "documents/secret.pdf.sig"
)

# Receiver decrypts file
decrypt_file(
    "documents/secret.pdf.enc",
    "documents/secret.pdf",
    "keys/receiver_pvt_key.pem",
    "keys/sender_pub_key.pem",
    "documents/secret.pdf.sig"
)
```

## Cryptographic Standards

- **RSA**: 2048-bit keys with OAEP padding
- **ChaCha20-Poly1305**: RFC 8439 compliant authenticated encryption
- **Digital Signatures**: RSA-PSS with SHA-256, maximum salt length
