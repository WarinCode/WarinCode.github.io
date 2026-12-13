"""
decrypt.py - ถอดรหัสไฟล์ที่เข้ารหัสด้วย encrypt.py โดยใช้ Private Key (RSA)

ขั้นตอน:
    1. ใช้ RSA Private Key ถอดรหัสกุญแจ AES ที่แนบมากับไฟล์
    2. ใช้กุญแจ AES นั้นถอดรหัสข้อมูลจริง (AES-GCM จะตรวจด้วยว่าข้อมูลถูกแก้ไขหรือไม่)

ตัวอย่างการใช้งาน:
    python decrypt.py -i message.enc                 # แสดงข้อความบนหน้าจอ
    python decrypt.py -i secret.pdf.enc -o secret.pdf
    python decrypt.py -i message.enc --key keys/private_key.pem
"""

import argparse
import getpass
import struct
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"RSA1"
NONCE_SIZE = 12


def load_private_key(path: str):
    with open(path, "rb") as f:
        pem = f.read()
    try:
        key = serialization.load_pem_private_key(pem, password=None)
    except TypeError:
        # private key ถูกล็อกด้วยรหัสผ่าน
        password = getpass.getpass("กรอกรหัสผ่านของ private key: ").encode("utf-8")
        key = serialization.load_pem_private_key(pem, password=password)
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError("ไฟล์นี้ไม่ใช่ RSA private key")
    return key


def decrypt_bytes(blob: bytes, private_key) -> bytes:
    if len(blob) < 6 or blob[:4] != MAGIC:
        raise ValueError("ไฟล์นี้ไม่ได้ถูกเข้ารหัสด้วย encrypt.py")

    (key_len,) = struct.unpack(">H", blob[4:6])
    pos = 6
    encrypted_key = blob[pos:pos + key_len]
    pos += key_len
    nonce = blob[pos:pos + NONCE_SIZE]
    pos += NONCE_SIZE
    ciphertext = blob[pos:]

    if len(encrypted_key) != key_len or len(nonce) != NONCE_SIZE:
        raise ValueError("ไฟล์เสียหรือไม่สมบูรณ์")

    # 1) ถอดรหัสกุญแจ AES ด้วย RSA private key
    aes_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    # 2) ถอดรหัสข้อมูลด้วย AES-GCM
    return AESGCM(aes_key).decrypt(nonce, ciphertext, MAGIC)


def main():
    parser = argparse.ArgumentParser(description="ถอดรหัสข้อมูลด้วย RSA private key")
    parser.add_argument("-i", "--input", required=True, help="ไฟล์ที่เข้ารหัสไว้ (.enc)")
    parser.add_argument("-o", "--output", help="บันทึกผลลัพธ์ลงไฟล์ (ถ้าไม่ระบุ จะแสดงเป็นข้อความบนหน้าจอ)")
    parser.add_argument("-k", "--key", default="private_key.pem", help="ไฟล์ private key (ค่าเริ่มต้น private_key.pem)")
    args = parser.parse_args()

    try:
        private_key = load_private_key(args.key)
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์ private key: {args.key}")
    except ValueError as e:
        sys.exit(f"เปิด private key ไม่ได้ (รหัสผ่านผิดหรือไฟล์ไม่ถูกต้อง): {e}")

    try:
        with open(args.input, "rb") as f:
            blob = f.read()
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์: {args.input}")

    try:
        data = decrypt_bytes(blob, private_key)
    except (ValueError, InvalidTag) as e:
        msg = str(e) or "กุญแจไม่ตรงคู่ หรือข้อมูลถูกแก้ไข"
        sys.exit(f"ถอดรหัสไม่สำเร็จ: {msg}")

    if args.output:
        with open(args.output, "wb") as f:
            f.write(data)
        print(f"ถอดรหัสสำเร็จ ({len(data)} ไบต์) -> {args.output}")
    else:
        try:
            print(data.decode("utf-8"))
        except UnicodeDecodeError:
            sys.exit("ข้อมูลเป็นไฟล์ไบนารี กรุณาใช้ -o เพื่อบันทึกเป็นไฟล์")


if __name__ == "__main__":
    main()
