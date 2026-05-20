import logging
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, ChaCha20_Poly1305
from Crypto.Random import get_random_bytes
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend

def generate_RSA_key_pair(private_key_path,public_key_path):
    logging.info("Generating 2048-bit RSA keypair")
    key = RSA.generate(2048)

    private_key = key.export_key()
    with open(private_key_path, 'wb') as f:
        f.write(private_key)

    public_key = key.publickey().export_key()
    with open(public_key_path, 'wb') as f:
        f.write(public_key)
    print(f"Keys {private_key_path} and {public_key_path} generated")


def encrypt_file(plaintext_file, encrypted_file, receiver_pub_key_path,sender_pvt_key ,digital_signature_path):
    """
    Generates a random ChaCha20 symmetric key.
    Encrypts the file with ChaCha20-Poly1305.
    Encrypts the symmetric key with RSA Public Key of receiver.
    Writes Encrypted File Data to disk.
    Writes Encrypted Symmetric Key to disk.
    Reads Encrypted file to create hash and sign it into signature file.
    """

    #Parse Receiver's Public Key
    with open(receiver_pub_key_path, 'rb') as f:
        receiver_pub_key = RSA.import_key(f.read())
    rsa_receiver_pub = PKCS1_OAEP.new(receiver_pub_key)

    #Symmetric encryption with ChaCha20_Poly1305
    key_chacha = get_random_bytes(32)
    cipher_chacha = ChaCha20_Poly1305.new(key=key_chacha)
    with open(plaintext_file, 'rb') as f:
        plaintext = f.read()

    ciphertext, tag = cipher_chacha.encrypt_and_digest(plaintext)

    #Encrypting symmetric key with receiver's public key.
    enc_symmetric_key = rsa_receiver_pub.encrypt(key_chacha)
    with open(encrypted_file, 'wb') as f:
        f.write(enc_symmetric_key)
        f.write(cipher_chacha.nonce)
        f.write(tag)
        f.write(ciphertext)

    #Reading entire file data to sign with sender's private key
    with open(encrypted_file, 'rb') as f:
        encrypted_file_data = f.read()

    #Parsingn sender's private key
    with open(sender_pvt_key, "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None,
            backend=default_backend()
        )

    signature = private_key.sign(
        encrypted_file_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256()
    )

    #Writing signature to file
    with open(digital_signature_path, 'wb') as f:
        f.write(signature)

    print(f"File - {plaintext_file} Encrypted to {encrypted_file}")


def decrypt_file(encrypted_file, output_file, receiver_pvt_key_path, sender_pub_key_path, digital_signature_path):
    """
    Verify Digital Signature - Error if Signature fails
    Decrypts the symmetric key with receiver's private key
    Decrypts the encrypted data with symmetric key, verifies AEAD Tag
    Writes Decrypted File to disk.
    """
    with open(encrypted_file, 'rb') as f:
        encrypted_file_data = f.read()

    with open(sender_pub_key_path, "rb") as f:
        sender_pub_key = serialization.load_pem_public_key(f.read())

    with open(digital_signature_path, "rb") as f:
        digital_signature = f.read()

    sender_pub_key.verify(
        digital_signature,
        encrypted_file_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256()
    )

    # Load Private Key
    with open(receiver_pvt_key_path, 'rb') as f:
        private_key = RSA.import_key(f.read())
    rsa_cipher = PKCS1_OAEP.new(private_key)

    with open(encrypted_file, 'rb') as f:
        enc_session_key = f.read(256)
        symmetric_key = rsa_cipher.decrypt(enc_session_key)
        nonce = f.read(12)
        tag = f.read(16)

        ciphertext = f.read()
        cipher_chacha = ChaCha20_Poly1305.new(key=symmetric_key, nonce=nonce)

        decrypted_data = cipher_chacha.decrypt_and_verify(ciphertext, tag)

        with open(output_file, 'wb') as out:
            out.write(decrypted_data)
        print(f"File {encrypted_file} Decrypted to {output_file}")
        return True



#Two key pairs for sender and receiver( Each on own side, key exchanges happen in person)
generate_RSA_key_pair("keys/sender_pvt_key.pem", "keys/sender_pub_key.pem")
generate_RSA_key_pair("keys/receiver_pvt_key.pem", "keys/receiver_pub_key.pem")

#Sender's Side
encrypt_file("test_file_dir/abcd.txt", "test_file_dir/abcd.txt.enc", "keys/receiver_pub_key.pem","keys/sender_pvt_key.pem","test_file_dir/abcd-digsign.bin")

#Receiver' Side
decrypt_file("test_file_dir/abcd.txt.enc", "test_file_dir/abcd-decrypted.txt", "keys/receiver_pvt_key.pem","keys/sender_pub_key.pem","test_file_dir/abcd-digsign.bin")

