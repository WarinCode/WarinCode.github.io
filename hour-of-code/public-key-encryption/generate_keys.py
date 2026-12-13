"""
generate_keys.py - สร้างคู่กุญแจ (Key Pair) แบบ Asymmetric ด้วย RSA

ผลลัพธ์ที่ได้ 2 ไฟล์:
    public_key.pem   -> กุญแจสาธารณะ (แจกให้คนอื่นใช้เข้ารหัสได้)
    private_key.pem  -> กุญแจส่วนตัว (เก็บไว้เป็นความลับ ใช้ถอดรหัส)

ตัวอย่างการใช้งาน:
    python generate_keys.py
    python generate_keys.py --bits 4096 --out-dir keys
    python generate_keys.py --password        # ล็อก private key ด้วยรหัสผ่าน
"""

import argparse
import getpass
import os
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


def generate_key_pair(bits: int = 2048):
    """สร้าง RSA private key และดึง public key ที่คู่กันออกมา"""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    public_key = private_key.public_key()
    return private_key, public_key


def save_keys(private_key, public_key, out_dir: str, password: bytes | None):
    os.makedirs(out_dir, exist_ok=True)

    # ถ้ามีรหัสผ่าน จะเข้ารหัสไฟล์ private key ไว้อีกชั้น
    if password:
        encryption = serialization.BestAvailableEncryption(password)
    else:
        encryption = serialization.NoEncryption()

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=encryption,
    )
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    private_path = os.path.join(out_dir, "private_key.pem")
    public_path = os.path.join(out_dir, "public_key.pem")

    with open(private_path, "wb") as f:
        f.write(private_pem)
    with open(public_path, "wb") as f:
        f.write(public_pem)

    # จำกัดสิทธิ์ไฟล์ private key (มีผลบน Linux/macOS)
    try:
        os.chmod(private_path, 0o600)
    except OSError:
        pass

    return private_path, public_path


def main():
    parser = argparse.ArgumentParser(description="สร้างคู่กุญแจ RSA (public / private)")
    parser.add_argument("--bits", type=int, default=2048, choices=[2048, 3072, 4096],
                        help="ขนาดกุญแจ (ค่าเริ่มต้น 2048)")
    parser.add_argument("--out-dir", default=".", help="โฟลเดอร์ที่จะบันทึกกุญแจ (ค่าเริ่มต้น โฟลเดอร์ปัจจุบัน)")
    parser.add_argument("--password", action="store_true",
                        help="ตั้งรหัสผ่านเพื่อล็อกไฟล์ private key")
    args = parser.parse_args()

    password = None
    if args.password:
        pw1 = getpass.getpass("ตั้งรหัสผ่านสำหรับ private key: ")
        pw2 = getpass.getpass("ยืนยันรหัสผ่าน: ")
        if pw1 != pw2:
            sys.exit("รหัสผ่านไม่ตรงกัน")
        if not pw1:
            sys.exit("รหัสผ่านต้องไม่ว่าง")
        password = pw1.encode("utf-8")

    print(f"กำลังสร้างกุญแจ RSA {args.bits} บิต ...")
    private_key, public_key = generate_key_pair(args.bits)
    private_path, public_path = save_keys(private_key, public_key, args.out_dir, password)

    print("สร้างกุญแจเรียบร้อย")
    print(f"  Public key : {public_path}  (แจกให้ผู้ส่งใช้เข้ารหัส)")
    print(f"  Private key: {private_path}  (เก็บเป็นความลับ ใช้ถอดรหัส)")


if __name__ == "__main__":
    main()
