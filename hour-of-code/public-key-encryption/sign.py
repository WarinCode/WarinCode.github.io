"""
sign.py - สร้างลายเซ็นดิจิทัล (Digital Signature) ด้วย Private Key (RSA)

Digital Signature คืออะไร:
    คือ "ลายเซ็น" ที่ผู้ส่งสร้างจากข้อมูลด้วย Private Key ของตัวเอง
    ใครที่มี Public Key ของผู้ส่งก็ตรวจสอบได้ (ด้วย verify.py) ว่า
        1. ข้อมูลมาจากเจ้าของ Private Key จริง (Authentication)
        2. ข้อมูลไม่ถูกแก้ไขระหว่างทาง (Integrity)
        3. ผู้ส่งปฏิเสธภายหลังไม่ได้ว่าไม่ได้ส่ง (Non-repudiation)

    ทิศทางของกุญแจจะกลับกันกับการเข้ารหัส:
        เข้ารหัส : ใช้ Public Key ของผู้รับ  -> ผู้รับถอดด้วย Private Key
        ลายเซ็น  : ใช้ Private Key ของผู้ส่ง -> ทุกคนตรวจด้วย Public Key

หลักการ:
    นำข้อมูลไปหา Hash (SHA-256) แล้วเซ็น Hash นั้นด้วย RSA-PSS

ตัวอย่างการใช้งาน:
    python sign.py -m "โอนเงิน 500 บาท" -o message.sig
    python sign.py -i report.pdf                  # ได้ไฟล์ report.pdf.sig
    python sign.py -i report.pdf --key keys/private_key.pem
"""

import argparse
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from decrypt import load_private_key


def sign_bytes(data: bytes, private_key) -> bytes:
    return private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )


def main():
    parser = argparse.ArgumentParser(description="สร้างลายเซ็นดิจิทัลด้วย RSA private key")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-m", "--message", help="ข้อความที่ต้องการเซ็น")
    source.add_argument("-i", "--input", help="ไฟล์ที่ต้องการเซ็น")
    parser.add_argument("-o", "--output", help="ไฟล์ลายเซ็น (ค่าเริ่มต้น: message.sig หรือ <ชื่อไฟล์>.sig)")
    parser.add_argument("-k", "--key", default="private_key.pem", help="ไฟล์ private key ของผู้เซ็น (ค่าเริ่มต้น private_key.pem)")
    args = parser.parse_args()

    try:
        private_key = load_private_key(args.key)
    except FileNotFoundError:
        sys.exit(f"ไม่พบไฟล์ private key: {args.key}  (รัน generate_keys.py ก่อน)")
    except ValueError as e:
        sys.exit(f"เปิด private key ไม่ได้ (รหัสผ่านผิดหรือไฟล์ไม่ถูกต้อง): {e}")

    if args.message is not None:
        data = args.message.encode("utf-8")
        output = args.output or "message.sig"
    else:
        try:
            with open(args.input, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            sys.exit(f"ไม่พบไฟล์: {args.input}")
        output = args.output or args.input + ".sig"

    signature = sign_bytes(data, private_key)
    with open(output, "wb") as f:
        f.write(signature)

    print(f"เซ็นสำเร็จ -> {output}  (ลายเซ็นยาว {len(signature)} ไบต์)")
    print("ส่งข้อมูลต้นฉบับ + ไฟล์ลายเซ็น + public key ให้ผู้รับ เพื่อตรวจด้วย verify.py")


if __name__ == "__main__":
    main()
