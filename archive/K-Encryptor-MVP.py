import getpass

from Crypto.Cipher import ChaCha20_Poly1305
import os
from click import prompt
from tqdm import tqdm
import platform
from Crypto import Random
from Crypto.PublicKey import ElGamal
from Crypto.Random import get_random_bytes
from Crypto.Util import number
import getpass
import logging
import sys
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.backends import default_backend
import random

def Elgamal_pub_key_to_obj(file_path):
    """ function to convert ElGamal key file to Python object using cryptography lib"""

    with open(file_path, 'rb') as f:
        pem_data = f.read()

    loaded_key = serialization.load_pem_public_key(pem_data,backend=default_backend())

    if not isinstance(loaded_key, dh.DHPublicKey):
        raise TypeError("File is not a valid Diffie-Hellman/ElGamal key.")

    params = loaded_key.parameters().parameter_numbers()
    y_val = loaded_key.public_numbers().y
    receiver_public_key = ElGamal.construct((params.p,params.g,y_val))

    return receiver_public_key

def generate_keypair():

    key = keygen_fast()
    public_key = key.publickey()

    with open("K-Encrypter_private.pem", "wb") as f:
        f.write(str(key).encode())
    with open("K-Encrypter_public.pem", "wb") as f:
        f.write(str(public_key).encode())
    return 1

def keygen_fast(bits=2048):
    """
        Fast ElGamal key generation using regular primes
            p - prime number
            g - generator
            x - private key
            y - public key
    """
    logging.info(f"Generating {bits}-bit ElGamal key.")

    p = number.getPrime(bits, get_random_bytes)
    g = 2
    while pow(g, 2, p) == 1 or pow(g, (p - 1) // 2, p) == 1:
        g = number.getRandomRange(2, p - 1, get_random_bytes)

    x = number.getRandomRange(2, p - 2, get_random_bytes)
    y = pow(g, x, p)

    key = ElGamal.construct((p, g, y, x))
    key.

    logging.info("Key generation complete")
    return key



def encrypt(file_path,receiver_public_key=None):
    if file_path== "" or file_path is None:
        raise FileNotFoundError

    file_size = os.path.getsize(file_path)

    enc_file_path = file_path + '.enc'
    key_file_path = file_path + '.key.enc'

    if not os.path.exists(file_path):
        raise FileNotFoundError(f'File {file_path} not found')
    if os.path.isfile(enc_file_path):
        raise FileExistsError(f'Encrypted File {enc_file_path} already exists')

    # Symmetric Key generation
    sym_key = get_random_bytes(32)
    chacha_cipher = ChaCha20_Poly1305.new(key=sym_key)
    # chacha_nonce = get_random_bytes(12)

    with open(file_path, 'rb') as f:
        file_content = f.read()

    ciphertext, tag = chacha_cipher.encrypt_and_digest(file_content)

    with open(enc_file_path, 'wb') as f:
        f.write(ciphertext)
    enc_file_size = os.path.getsize(enc_file_path)
    logging.info(f"Encrypted {enc_file_size} bytes into {enc_file_path}")

    receiver_public_key_path = input("Enter the receiver public key file path: ")
    receiver_public_key = Elgamal_pub_key_to_obj(receiver_public_key_path)

    with open(key_file_path, 'wb') as key_file, open(receiver_public_key, 'rb') as receiver_public_key_file:
        key_file.write(sym_key)
        receiver_public_key.



def decrypt(file_path,key_file_path):
    if file_path== "" or file_path is None:
        raise FileNotFoundError

    # pki_option = input(" Choose encryption option:\n[1] - Private Key from Keystore\n[2] - Enter Path for Private Key File\n[3] - Enter Path for Un-Encrypted Symmetric key")

    #todo remove hardcode
    pki_option = 3

    match pki_option:
        case 1:
            print("Decryption - Get from Keystore Stub")
        case 2:
            print("Decryption - Get from File Stub")
        case 3:
            with open(key_file_path, 'rb') as key_file:
                sym_key = key_file.read()
            key_file.close()
        case _:
            raise Exception(f'Unknown option {pki_option}')

    dec_file_path = file_path.split('.')[0]+'-decrypted'+"."+file_path.split('.')[1]
    file_size = os.path.getsize(file_path)
    cipher = ChaCha20_Poly1305.new(key=sym_key)


    with open(file_path, 'rb') as src_file, open(dec_file_path, 'wb') as dec_file, tqdm(total=file_size, unit="B",
                                                                                        unit_scale=True) as pbar:
        while True:
            chunk = src_file.read(4096)  # 4KB - default disk block size
            if not chunk:
                break
            plaintext = cipher.decrypt(chunk)
            dec_file.write(plaintext)
            pbar.update(len(chunk))

def generateDigitalSignature(file_path):
    if file_path== "" or file_path is None:
        raise FileNotFoundError
    file_size = os.path.getsize(file_path)

def verifyDigitalSignature(file_path):
    if file_path== "" or file_path is None:
        raise FileNotFoundError

def main():

    while True:
        enc_prompt = prompt("[1] - Encrypt\n[2] - Decrypt\n[3] - Generate new El-Gamal key pair\n[0] - Exit")
        match enc_prompt:
            case "1":
                file_path = input("Enter the file path: ")

                if os.path.isfile("K-Encrypter_private.pem") & os.path.isfile("K-Encrypter_public.pem"):
                    logging.info("Using existing key pair")
                else:
                    logging.info("Key pair not found")
                    logging.info("Generating new key pair")
                    generate_keypair()

                encrypt(file_path)



            case "2":
                file_path = input("Enter the encrypted file path: ")
                key_file_path = input("Enter the key file path: ")

                verifyDigitalSignature(file_path)

                decrypt(file_path,key_file_path)
            case "3":
                generate_keypair()
            case "0":
                break




main()
#Key Generation
#
# key = Elgamal_Keygen(2048)
# public_key = key.publickey()
#
# print("Key generated successfully!")
# print(f"Prime bits: {key.p.bit_length()}")
# print(f"Has private key: {key.has_private()}")

#Encryption
#Decryption
#get receiver public key from certificate - digitally signed by trusted CA list
#check user keystore win/mac/linux - receiver public key
#if key exists reuse
#else generate
#generate random symmetric key, nonce ,etc
#Key file, encrypted using receiver public key
#include multiple hash in separate file - encrypt with public key of receiver? - digital signature
#include tag and other MIC
#decrypt
#check user keystore win/mac/linux - self private key

#CLI Mode / UI Mode
#UI code
#
# try:
#     encrypt("")
# except FileExistsError:
#     print('Encrypted File already exists')
#

