"""
verify.py - ตรวจสอบลายเซ็นดิจิทัล (Digital Signature) ด้วย Public Key ของผู้ส่ง

ถ้าผลเป็น "ลายเซ็นถูกต้อง" แปลว่า
    - ข้อมูลถูกเซ็นด้วย Private Key ที่คู่กับ Public Key นี้จริง
    - ข้อมูลไม่ถูกแก้ไขแม้แต่ 1 ไบต์หลังจากเซ็น

ตัวอย่างการใช้งาน:
    python verify.py -m "โอนเงิน 500 บาท" -s message.sig
    python verify.py -i report.pdf                 # ใช้ลายเซ็น report.pdf.sig
    python verify.py -i report.pdf -s report.pdf.sig --key keys/public_key.pem
"""

import argparse
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from encrypt import load_public_key


def verify_bytes(data: bytes, signature: bytes, public_key) -> bool:
    try:
        public_key.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        return True
    except InvalidSignature:
        return False


def main():
    parser = argparse.ArgumentParser(description="ตรวจสอบลายเซ็นดิจิทัลด้วย RSA public key")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-m", "--message", help="ข้อความที่ต้องการตรวจ")
    source.add_argument("-i", "--input", help="ไฟล์ที่ต้องการตรวจ")
    parser.add_argument("-s", "--signature", help="ไฟล์ลายเซ็น (ค่าเริ่มต้น: message.sig หรือ <ชื่อไฟล์>.sig)")
    parser.add_argument("-k", "--key", default="public_key.pem", help="ไฟล์ public key ของผู้เซ็น (ค่าเริ่มต้น public_key.pem)")
    args = parser.parse_args()

    try:
        public_key = load_public_key(args.key)
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์ public key: {args.key}")
    except ValueError as e:
        sys.exit(f"อ่าน public key ไม่ได้: {e}")

    if args.message is not None:
        data = args.message.encode("utf-8")
        sig_path = args.signature or "message.sig"
    else:
        try:
            with open(args.input, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            sys.exit(f"ไม่พบไฟล์: {args.input}")
        sig_path = args.signature or args.input + ".sig"

    try:
        with open(sig_path, "rb") as f:
            signature = f.read()
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์ลายเซ็น: {sig_path}")

    if verify_bytes(data, signature, public_key):
        print("ลายเซ็นถูกต้อง: ข้อมูลมาจากเจ้าของกุญแจจริง และไม่ถูกแก้ไข")
    else:
        sys.exit("ลายเซ็นไม่ถูกต้อง: ข้อมูลถูกแก้ไข หรือไม่ได้เซ็นด้วยกุญแจคู่นี้")


if __name__ == "__main__":
    main()
