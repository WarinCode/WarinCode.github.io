"""
encrypt.py - เข้ารหัสข้อความหรือไฟล์ด้วย Public Key (RSA)

หลักการ (Hybrid Encryption ซึ่งเป็นวิธีมาตรฐาน):
    1. สุ่มกุญแจ AES-256 ขึ้นมาใหม่ทุกครั้ง แล้วใช้เข้ารหัสข้อมูลจริง (AES-GCM)
    2. นำกุญแจ AES นั้นไปเข้ารหัสด้วย RSA Public Key (RSA-OAEP + SHA-256)
    => ข้อมูลยาวแค่ไหนก็เข้ารหัสได้ และมีแต่เจ้าของ Private Key เท่านั้นที่ถอดได้
    (ถ้าใช้ RSA ล้วน ๆ กุญแจ 2048 บิตจะเข้ารหัสได้แค่ ~190 ไบต์)

รูปแบบไฟล์ที่ได้:
    [MAGIC 4 ไบต์][ความยาว encrypted key 2 ไบต์][encrypted AES key][nonce 12 ไบต์][ciphertext + tag]

ตัวอย่างการใช้งาน:
    python encrypt.py -m "สวัสดีครับ" -o message.enc
    python encrypt.py -i secret.pdf -o secret.pdf.enc
    python encrypt.py -i note.txt --key keys/public_key.pem
"""

import argparse
import os
import struct
import sys

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"RSA1"


def load_public_key(path: str):
    with open(path, "rb") as f:
        key = serialization.load_pem_public_key(f.read())
    if not isinstance(key, rsa.RSAPublicKey):
        raise ValueError("ไฟล์นี้ไม่ใช่ RSA public key")
    return key


def encrypt_bytes(data: bytes, public_key) -> bytes:
    # 1) เข้ารหัสข้อมูลด้วย AES-256-GCM (กุญแจสุ่มใหม่ทุกครั้ง)
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(nonce, data, MAGIC)

    # 2) เข้ารหัสกุญแจ AES ด้วย RSA public key
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    return MAGIC + struct.pack(">H", len(encrypted_key)) + encrypted_key + nonce + ciphertext


def main():
    parser = argparse.ArgumentParser(description="เข้ารหัสข้อมูลด้วย RSA public key")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-m", "--message", help="ข้อความที่ต้องการเข้ารหัส")
    source.add_argument("-i", "--input", help="ไฟล์ที่ต้องการเข้ารหัส")
    parser.add_argument("-o", "--output", help="ไฟล์ผลลัพธ์ (ค่าเริ่มต้น: message.enc หรือ <ชื่อไฟล์>.enc)")
    parser.add_argument("-k", "--key", default="public_key.pem", help="ไฟล์ public key (ค่าเริ่มต้น public_key.pem)")
    args = parser.parse_args()

    try:
        public_key = load_public_key(args.key)
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์ public key: {args.key}  (รัน generate_keys.py ก่อน)")
    except ValueError as e:
        sys.exit(f"อ่าน public key ไม่ได้: {e}")

    if args.message is not None:
        data = args.message.encode("utf-8")
        output = args.output or "message.enc"
    else:
        try:
            with open(args.input, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            sys.exit(f"ไม่พบไฟล์: {args.input}")
        output = args.output or args.input + ".enc"

    encrypted = encrypt_bytes(data, public_key)
    with open(output, "wb") as f:
        f.write(encrypted)

    print(f"เข้ารหัสสำเร็จ ({len(data)} ไบต์) -> {output}")


if __name__ == "__main__":
    main()
