"""
decrypt.py - ถอดรหัส: รับ Ciphertext (Base64) + Key + Alg แล้วได้ Plaintext กลับคืน

    Ciphertext : ข้อความ Base64 ที่ได้จาก encrypt.py
    Key        : รหัสผ่านเดียวกับที่ใช้ตอนเข้ารหัส (Symmetric = Key เดียวกันทั้งสองทาง)
    Alg        : ชื่ออัลกอริทึมเดียวกับที่ใช้ตอนเข้ารหัส พิมพ์ชื่อเอง มี 19 ตัว
                   AES 128/192/256 bit ในโหมด gcm, gcm-siv, ccm, ocb3, cbc, ctr
                     เช่น aes-128-gcm, aes-192-ccm, aes-256-cbc, aes-256-ctr
                   chacha20 : ChaCha20-Poly1305
                 พิมพ์ชื่อเต็มก็ได้ เช่น AES-256-GCM และไม่สนตัวพิมพ์เล็ก/ใหญ่
                 พิมพ์ list ตอนโปรแกรมถาม Alg เพื่อดูชื่อทั้งหมด
                 ไบต์แรกของ Ciphertext เก็บ Alg ที่ใช้เข้ารหัสไว้ โปรแกรมจะเทียบกับ Alg ที่พิมพ์
                 ถ้าไม่ตรงกันจะแจ้งเตือนและไม่ถอดรหัส
    Plaintext  : ข้อความเดิมที่ถอดรหัสได้

ไฟล์นี้รวมโค้ดถอดรหัสไว้ครบในไฟล์เดียว ไม่ต้องใช้ไฟล์อื่น (รันได้แม้ไม่มี encrypt.py)
ค่าต่างๆ (algo_id, ขนาด salt, nonce, การสร้างกุญแจ) ต้องตรงกับ encrypt.py เสมอ
ถ้าแก้หรือเพิ่มอัลกอริทึมในไฟล์นี้ ต้องแก้ encrypt.py ให้ตรงกันด้วย

รูปแบบข้อมูลที่ได้จาก encrypt.py (หลังแปลง Base64 กลับเป็น bytes):

    [ algo_id 1 byte ][ salt 16 bytes ][ ส่วนที่แต่ละอัลกอริทึมสร้าง ]
    |<---------- header ---------->|

    - AEAD (GCM, GCM-SIV, CCM, OCB3, ChaCha20) : [ nonce 12 ][ ciphertext ][ tag 16 ]
    - AES-CBC + HMAC : [ iv 16 ][ ciphertext (padding ให้ครบทีละ 16 bytes) ][ hmac 32 ]
    - AES-CTR + HMAC : [ nonce 16 ][ ciphertext ][ hmac 32 ]

ติดตั้งไลบรารี:
    python -m pip install -r requirements.txt

วิธีใช้:
    python decrypt.py                          # ถาม Ciphertext, Key, Alg ทีละขั้น
    python decrypt.py "<Base64>"               # ใส่ Ciphertext แล้วถาม Key และ Alg
    python decrypt.py -i out.txt               # อ่าน Ciphertext จากไฟล์
    python decrypt.py -i out.txt -a aes-256-cbc   # ใส่ชื่อ Alg มาเลย ไม่ต้องพิมพ์ทีหลัง
"""

import argparse
import base64
import binascii
import sys
from dataclasses import dataclass
from getpass import getpass
from typing import Callable

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, hmac, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import (
    AESCCM,
    AESGCM,
    AESGCMSIV,
    AESOCB3,
    ChaCha20Poly1305,
)
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

# ===========================================================================
# ส่วนที่ 1: โค้ดถอดรหัส
# ===========================================================================

# ---------------------------------------------------------------------------
# ค่าคงที่ที่ใช้ร่วมกันทุกอัลกอริทึม (ต้องตรงกับ encrypt.py)
# ---------------------------------------------------------------------------
SALT_SIZE = 16               # salt ที่ encrypt.py สุ่มไว้ เก็บอยู่ใน header
HEADER_SIZE = 1 + SALT_SIZE  # algo_id (1 byte) + salt (16 bytes)

AEAD_NONCE_SIZE = 12         # ขนาด nonce ที่ใช้กับทุกโหมด AEAD
AEAD_TAG_SIZE = 16           # ขนาด authentication tag ที่ AEAD ต่อท้าย ciphertext

AES_BLOCK_SIZE = 16          # AES เข้ารหัสทีละ block ขนาด 16 bytes (128 bit) เสมอ ไม่ว่ากุญแจขนาดไหน
AES_BLOCK_BITS = 128         # ขนาด block ของ AES เป็นบิต ใช้กับ PKCS7 padding
HMAC_KEY_SIZE = 32           # กุญแจ HMAC-SHA256 (32 bytes)
HMAC_SIZE = 32               # HMAC-SHA256 ได้ผลยาว 32 bytes

AES_KEY_BITS = (128, 192, 256)  # ขนาดกุญแจ AES ที่รองรับ

WRONG_KEY_MESSAGE = "ถอดรหัสไม่สำเร็จ: Key ผิด หรือ Ciphertext ถูกแก้ไข"


class DecryptionError(ValueError):
    """ใช้แจ้งว่าถอดรหัสไม่สำเร็จ เช่น รหัสผ่านผิด ข้อมูลเสีย หรือรูปแบบไม่ถูกต้อง"""


# ---------------------------------------------------------------------------
# การแปลงรหัสผ่านเป็นกุญแจ (Key Derivation)
# ---------------------------------------------------------------------------
def derive_key(password: str, salt: bytes, length: int) -> bytes:
    """
    แปลงรหัสผ่านเป็นกุญแจยาว `length` bytes ด้วย Scrypt (ค่าเดียวกับ encrypt.py ทุกตัว)
    รหัสผ่านเดิม + salt เดิม (อ่านจาก header) = ได้กุญแจดอกเดิมกับตอนเข้ารหัส

    - Scrypt ถูกออกแบบให้ช้าและใช้หน่วยความจำมาก ทำให้การเดารหัสผ่านทีละล้านครั้งทำได้ยาก
    - n=2**15, r=8, p=1 คือค่าความยากที่แนะนำทั่วไป (ใช้แรม ~32 MB ต่อครั้ง)
    """
    kdf = Scrypt(salt=salt, length=length, n=2**15, r=8, p=1)
    return kdf.derive(password.encode("utf-8"))


# ---------------------------------------------------------------------------
# กลุ่มที่ 1: AEAD (Authenticated Encryption with Associated Data)
# ---------------------------------------------------------------------------
# AEAD ตรวจ tag ไปพร้อมกับการถอดรหัสในตัว
# ถ้ามีใครแก้ไขข้อมูลแม้แต่บิตเดียว หรือรหัสผ่านผิด การถอดรหัสจะล้มเหลวทันที
#
# ทุกโหมด AEAD ใช้งานเหมือนกันหมด: สร้างจากกุญแจ แล้วเรียก .decrypt(nonce, data, ad)
# จึงเขียนฟังก์ชันกลางชุดเดียว (_make_aead_decrypt) แล้วส่ง "วิธีสร้างตัวถอดรหัส" เข้าไป
#
#   AES-GCM      : มาตรฐานที่ใช้มากที่สุด (HTTPS/TLS, Wi-Fi WPA3, VPN)
#   AES-GCM-SIV  : เหมือน GCM แต่ถ้าเผลอใช้ nonce ซ้ำ ความปลอดภัยเสียน้อยกว่ามาก (RFC 8452)
#   AES-CCM      : CTR + CBC-MAC ใช้ในอุปกรณ์เล็กๆ (Bluetooth LE, Zigbee, Wi-Fi WPA2)
#   AES-OCB3     : เข้ารหัสและสร้าง tag ในรอบเดียว จึงเร็วมาก (RFC 7253)
#   ChaCha20-Poly1305 : ไม่ใช่ AES เร็วบนเครื่องที่ไม่มีชิปช่วย AES (TLS 1.3, WireGuard)

AeadFactory = Callable[[bytes], object]  # รับกุญแจ แล้วคืนตัวถอดรหัส เช่น AESGCM(key)
DecryptFunc = Callable[[bytes, bytes, bytes], bytes]  # (key, body, header) -> plaintext


def _make_aead_decrypt(factory: AeadFactory, title: str) -> DecryptFunc:
    """สร้างฟังก์ชัน decrypt สำหรับโหมด AEAD จากตัวสร้าง เช่น AESGCM"""

    def decrypt(key: bytes, body: bytes, header: bytes) -> bytes:
        if len(body) < AEAD_NONCE_SIZE + AEAD_TAG_SIZE:
            raise DecryptionError(f"ข้อมูลสั้นเกินไปสำหรับ {title}")
        nonce = body[:AEAD_NONCE_SIZE]
        ciphertext_and_tag = body[AEAD_NONCE_SIZE:]
        try:
            # header เป็น "associated data" ต้องส่งตัวเดียวกับตอนเข้ารหัส
            # ถ้ามีใครแก้ algo_id หรือ salt ใน header ก็จะถอดรหัสไม่ผ่าน
            return factory(key).decrypt(nonce, ciphertext_and_tag, header)
        except InvalidTag:
            # tag ไม่ตรง = กุญแจผิด (รหัสผ่านผิด) หรือข้อมูลถูกแก้ไข
            raise DecryptionError(WRONG_KEY_MESSAGE) from None

    return decrypt


# ---------------------------------------------------------------------------
# กลุ่มที่ 2: AES แบบไม่มีการตรวจสอบในตัว + HMAC-SHA256 (Encrypt-then-MAC)
# ---------------------------------------------------------------------------
# CBC และ CTR "เข้ารหัสอย่างเดียว" ไม่ได้ตรวจว่าข้อมูลถูกแก้หรือไม่
# encrypt.py จึงต่อ HMAC-SHA256 ที่คำนวณทับ header + iv/nonce + ciphertext ไว้ท้ายข้อมูล
# ตอนถอดรหัสต้องตรวจ HMAC ก่อนเสมอ ถ้าไม่ตรงก็ไม่ถอดรหัสเลย
#
# ใช้กุญแจ 2 ดอก: กุญแจ AES (16/24/32 bytes ตามขนาด) + กุญแจ HMAC (32 bytes)
# สร้างกุญแจยาว (ขนาด AES + 32) bytes จากรหัสผ่าน แล้วแบ่งเป็น 2 ส่วน เหมือนใน encrypt.py

def _split_keys(key: bytes, aes_key_size: int) -> tuple[bytes, bytes]:
    """แบ่งกุญแจเป็น (กุญแจ AES, กุญแจ HMAC)"""
    return key[:aes_key_size], key[aes_key_size:]


def _verify_hmac(mac_key: bytes, data: bytes, tag: bytes) -> None:
    """ตรวจ HMAC-SHA256 (verify เปรียบเทียบแบบ constant-time กันการโจมตีด้วยการจับเวลา)"""
    h = hmac.HMAC(mac_key, hashes.SHA256())
    h.update(data)
    try:
        h.verify(tag)
    except InvalidSignature:
        raise DecryptionError(WRONG_KEY_MESSAGE) from None


# ---- AES-CBC + HMAC --------------------------------------------------------
# CBC: แต่ละ block ถูก XOR กับ block ก่อนหน้าก่อนเข้ารหัส เป็นโหมดดั้งเดิมที่ระบบเก่ารองรับ
# ตอนเข้ารหัสเติม padding (PKCS7) ไว้ให้ครบทีละ 16 bytes ตอนถอดรหัสจึงต้องตัดออก

def _make_cbc_hmac_decrypt(aes_key_size: int, title: str) -> DecryptFunc:
    """สร้างฟังก์ชัน decrypt ของ AES-CBC + HMAC ตามขนาดกุญแจ AES"""

    def decrypt(key: bytes, body: bytes, header: bytes) -> bytes:
        # ต้องมีอย่างน้อย iv + 1 block + hmac และ ciphertext ต้องยาวเป็นทวีคูณของ 16
        ciphertext_len = len(body) - AES_BLOCK_SIZE - HMAC_SIZE
        if ciphertext_len < AES_BLOCK_SIZE or ciphertext_len % AES_BLOCK_SIZE != 0:
            raise DecryptionError(f"ข้อมูลไม่ถูกต้องสำหรับ {title}")

        enc_key, mac_key = _split_keys(key, aes_key_size)
        iv = body[:AES_BLOCK_SIZE]
        ciphertext = body[AES_BLOCK_SIZE:-HMAC_SIZE]
        tag = body[-HMAC_SIZE:]

        # ขั้นที่ 1: ตรวจ HMAC ก่อน
        _verify_hmac(mac_key, header + iv + ciphertext, tag)

        # ขั้นที่ 2: HMAC ถูกต้องแล้วจึงถอดรหัส
        decryptor = Cipher(algorithms.AES(enc_key), modes.CBC(iv)).decryptor()
        padded = decryptor.update(ciphertext) + decryptor.finalize()

        # ขั้นที่ 3: ตัด padding ที่เติมไว้ตอนเข้ารหัสออก
        unpadder = padding.PKCS7(AES_BLOCK_BITS).unpadder()
        try:
            return unpadder.update(padded) + unpadder.finalize()
        except ValueError:
            raise DecryptionError("ถอดรหัสไม่สำเร็จ: padding ไม่ถูกต้อง") from None

    return decrypt


# ---- AES-CTR + HMAC --------------------------------------------------------
# CTR: เข้ารหัสตัวนับ (counter) แล้ว XOR กับข้อมูล ทำให้ AES ทำงานแบบ stream cipher
# ไม่มี padding ข้อมูลยาวเท่าไร ciphertext ก็ยาวเท่านั้น

def _make_ctr_hmac_decrypt(aes_key_size: int, title: str) -> DecryptFunc:
    """สร้างฟังก์ชัน decrypt ของ AES-CTR + HMAC ตามขนาดกุญแจ AES"""

    def decrypt(key: bytes, body: bytes, header: bytes) -> bytes:
        if len(body) < AES_BLOCK_SIZE + HMAC_SIZE:
            raise DecryptionError(f"ข้อมูลสั้นเกินไปสำหรับ {title}")

        enc_key, mac_key = _split_keys(key, aes_key_size)
        nonce = body[:AES_BLOCK_SIZE]
        ciphertext = body[AES_BLOCK_SIZE:-HMAC_SIZE]
        tag = body[-HMAC_SIZE:]

        _verify_hmac(mac_key, header + nonce + ciphertext, tag)  # ตรวจ HMAC ก่อนเสมอ

        decryptor = Cipher(algorithms.AES(enc_key), modes.CTR(nonce)).decryptor()
        return decryptor.update(ciphertext) + decryptor.finalize()

    return decrypt


# ---------------------------------------------------------------------------
# ทะเบียนอัลกอริทึม (algo_id, ชื่อ, ขนาดกุญแจ ต้องตรงกับ encrypt.py ทุกตัว)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Algorithm:
    algo_id: int        # เลขที่เก็บในไบต์แรกของข้อมูล (ต้องตรงกับ encrypt.py)
    title: str          # ชื่อเต็มที่แสดงให้ผู้ใช้เห็น
    description: str    # คำอธิบายสั้นๆ ของอัลกอริทึม
    key_size: int       # ความยาวกุญแจที่ต้องสร้างจากรหัสผ่าน (bytes)
    decrypt: DecryptFunc


# ข้อมูลของแต่ละโหมด AES:
#   ชื่อโหมดในชื่อสั้น, ชื่อโหมดในชื่อเต็ม, คำอธิบาย, ฟังก์ชันสร้าง decrypt
#   และ algo_id ของขนาด 128 / 192 / 256 bit ตามลำดับ
#
# algo_id 1 (aes-256-gcm) และ 3 (aes-256-cbc) เป็นเลขเดิมจากเวอร์ชันก่อน ห้ามเปลี่ยน
# เพื่อให้ Ciphertext เก่ายังถอดรหัสได้ (algo_id 2 คือ chacha20)
_AES_MODES = [
    # (ชื่อสั้น, ชื่อเต็ม, คำอธิบาย, วิธีสร้าง decrypt จากขนาดกุญแจ, (id 128, id 192, id 256))
    ("gcm", "GCM", "AEAD มาตรฐานที่ใช้มากที่สุด",
     lambda size, title: _make_aead_decrypt(AESGCM, title), (4, 5, 1)),
    ("gcm-siv", "GCM-SIV", "AEAD ทนต่อการใช้ nonce ซ้ำ",
     lambda size, title: _make_aead_decrypt(AESGCMSIV, title), (14, 15, 16)),
    ("ccm", "CCM", "AEAD ใช้ใน IoT, Bluetooth, Wi-Fi WPA2",
     lambda size, title: _make_aead_decrypt(lambda k: AESCCM(k, tag_length=AEAD_TAG_SIZE), title), (11, 12, 13)),
    ("ocb3", "OCB3", "AEAD เร็วมาก ทำงานรอบเดียว",
     lambda size, title: _make_aead_decrypt(AESOCB3, title), (17, 18, 19)),
    ("cbc", "CBC + HMAC-SHA256", "แบบดั้งเดิม เข้ากันได้กับระบบเก่า",
     lambda size, title: _make_cbc_hmac_decrypt(size, title), (6, 7, 3)),
    ("ctr", "CTR + HMAC-SHA256", "แบบ stream ไม่มี padding",
     lambda size, title: _make_ctr_hmac_decrypt(size, title), (8, 9, 10)),
]


def _build_algorithms() -> dict[str, Algorithm]:
    """สร้างทะเบียนอัลกอริทึมทั้งหมด: AES ทุกโหมด x ทุกขนาดกุญแจ + ChaCha20-Poly1305"""
    table: dict[str, Algorithm] = {}

    for mode, mode_title, description, make, ids in _AES_MODES:
        for bits, algo_id in zip(AES_KEY_BITS, ids):
            size = bits // 8                              # 128 -> 16, 192 -> 24, 256 -> 32 bytes
            title = f"AES-{bits}-{mode_title}"            # เช่น AES-128-GCM, AES-256-CBC + HMAC-SHA256
            needs_hmac_key = "HMAC" in mode_title         # CBC/CTR ต้องมีกุญแจ HMAC เพิ่มอีก 32 bytes
            table[f"aes-{bits}-{mode}"] = Algorithm(
                algo_id=algo_id,
                title=title,
                description=description,
                key_size=size + (HMAC_KEY_SIZE if needs_hmac_key else 0),
                decrypt=make(size, title),
            )

    table["chacha20"] = Algorithm(
        algo_id=2,
        title="ChaCha20-Poly1305",
        description="AEAD ไม่ใช่ AES เร็วบนอุปกรณ์ที่ไม่มีชิปช่วย AES",
        key_size=32,
        decrypt=_make_aead_decrypt(ChaCha20Poly1305, "ChaCha20-Poly1305"),
    )
    return table


ALGORITHMS: dict[str, Algorithm] = _build_algorithms()

# ตารางค้นหาย้อนกลับ: จาก algo_id (ไบต์แรก) -> ชื่ออัลกอริทึม ใช้ตอนถอดรหัส
_NAME_BY_ID = {algo.algo_id: name for name, algo in ALGORITHMS.items()}
assert len(_NAME_BY_ID) == len(ALGORITHMS), "algo_id ซ้ำกัน"


# ---------------------------------------------------------------------------
# แปลงชื่อ Alg ที่ผู้ใช้พิมพ์ ให้เป็นชื่อหลัก (เช่น "AES-256-GCM" -> "aes-256-gcm")
# กฎเดียวกับ encrypt.py ทั้งสองโปรแกรมจึงรับชื่อแบบเดียวกัน
# ---------------------------------------------------------------------------
# ชื่อย่อเพิ่มเติม: ถ้าไม่บอกขนาดกุญแจ จะใช้ 256 bit (ขนาดที่แนะนำ)
_EXTRA_ALIASES = {
    "aes-256-gcm": ("aes", "aes-256", "aes-gcm", "gcm"),
    "aes-128-gcm": ("aes-128",),
    "aes-192-gcm": ("aes-192",),
    "aes-256-gcm-siv": ("aes-gcm-siv", "gcm-siv"),
    "aes-256-ccm": ("aes-ccm", "ccm"),
    "aes-256-ocb3": ("aes-ocb3", "ocb3", "aes-ocb", "ocb"),
    "aes-256-cbc": ("aes-cbc", "cbc"),
    "aes-256-ctr": ("aes-ctr", "ctr"),
    "chacha20": ("chacha20-poly1305", "chacha"),
}


def _normalize_alg_text(text: str) -> str:
    """ทำให้ชื่อเทียบกันได้ง่าย: ตัวพิมพ์เล็กทั้งหมด และตัดช่องว่าง - และ _ ทิ้ง"""
    return "".join(ch for ch in text.lower() if not ch.isspace() and ch not in "-_")


# ตารางค้นหา: ชื่อที่ผู้ใช้อาจพิมพ์ (ทำ normalize แล้ว) -> ชื่อหลัก
_NAME_BY_ALIAS = {
    _normalize_alg_text(alias): name
    for name, algo in ALGORITHMS.items()
    for alias in (name, algo.title, *_EXTRA_ALIASES.get(name, ()))
}


def resolve_algo_name(text: str) -> str | None:
    """
    แปลงชื่อ Alg ที่ผู้ใช้พิมพ์เป็นชื่อหลัก เช่น 'aes-256-gcm', 'aes-128-cbc', 'chacha20'
    ไม่สนตัวพิมพ์เล็ก/ใหญ่ ช่องว่าง และขีด: 'AES-256-GCM', 'aes 128 cbc', 'AES128CTR' ใช้ได้หมด
    ชื่อที่ไม่บอกขนาด เช่น 'aes', 'aes-gcm', 'aes-cbc' จะได้แบบ 256 bit
    ถ้าไม่รู้จักชื่อนั้น คืนค่า None
    """
    return _NAME_BY_ALIAS.get(_normalize_alg_text(text))


# ---------------------------------------------------------------------------
# ฟังก์ชันหลัก: Base64 -> ถอดรหัส -> ข้อความ
# ---------------------------------------------------------------------------
def decrypt_bytes(blob: bytes, password: str, expected_algo: str | None = None) -> tuple[bytes, str]:
    """
    ถอดรหัส โดยอ่านไบต์แรกเพื่อดูว่าใช้อัลกอริทึมไหน คืนค่า (ข้อมูลเดิม, ชื่ออัลกอริทึม)

    expected_algo: Alg ที่ผู้ใช้พิมพ์ตอนถอดรหัส (เช่น 'aes-256-gcm' หรือชื่อย่ออย่าง 'aes-gcm')
                   ถ้าระบุมา จะตรวจว่าตรงกับ Alg ที่ฝังอยู่ใน Ciphertext ก่อนถอดรหัส
                   ถ้าเป็น None จะใช้ Alg จาก Ciphertext โดยไม่ตรวจ
    """
    if expected_algo is not None:
        name = resolve_algo_name(expected_algo)
        if name is None:
            raise ValueError(f"ไม่รู้จักอัลกอริทึม: {expected_algo}")
        expected_algo = name

    if len(blob) <= HEADER_SIZE:
        raise DecryptionError("ข้อมูลสั้นเกินไป ไม่ใช่ข้อมูลที่ได้จาก encrypt.py")

    algo_name = _NAME_BY_ID.get(blob[0])
    if algo_name is None:
        raise DecryptionError(f"ไม่รู้จักอัลกอริทึมหมายเลข {blob[0]} (ข้อมูลอาจเสียหรือมาจากโปรแกรมอื่น)")

    # ตรวจว่า Alg ที่ผู้ใช้พิมพ์ตรงกับ Alg ที่ใช้ตอนเข้ารหัสหรือไม่
    # ถ้าไม่ตรง ให้หยุดเลย แทนที่จะถอดรหัสด้วยอัลกอริทึมผิดตัว
    # (บอกชื่อ Alg ที่ถูกได้ เพราะ algo_id ใน header ไม่ใช่ความลับ)
    if expected_algo is not None and expected_algo != algo_name:
        raise DecryptionError(
            f"Alg ไม่ตรงกับที่ใช้เข้ารหัส: ใส่ {ALGORITHMS[expected_algo].title} "
            f"แต่ Ciphertext นี้เข้ารหัสด้วย {ALGORITHMS[algo_name].title}"
        )
    algo = ALGORITHMS[algo_name]

    header = blob[:HEADER_SIZE]     # algo_id + salt
    salt = blob[1:HEADER_SIZE]
    body = blob[HEADER_SIZE:]       # ส่วนที่แต่ละอัลกอริทึมสร้างไว้

    key = derive_key(password, salt, algo.key_size)  # รหัสผ่าน + salt เดิม = กุญแจดอกเดิม
    return algo.decrypt(key, body, header), algo_name


def decrypt_from_base64(token: str, password: str, expected_algo: str | None = None) -> tuple[str, str]:
    """
    แปลง Base64 กลับเป็น bytes แล้วถอดรหัส คืนค่า (ข้อความเดิม, ชื่ออัลกอริทึม)
    expected_algo: Alg ที่ผู้ใช้พิมพ์ ใช้ตรวจว่าตรงกับ Ciphertext (ดู decrypt_bytes)
    """
    try:
        # validate=True: ปฏิเสธตัวอักษรที่ไม่ใช่ Base64 แทนที่จะข้ามไปเงียบๆ
        blob = base64.b64decode(token.strip(), validate=True)
    except (binascii.Error, ValueError):
        raise DecryptionError("ข้อมูลไม่ใช่ Base64 ที่ถูกต้อง") from None

    plaintext, algo_name = decrypt_bytes(blob, password, expected_algo)
    try:
        return plaintext.decode("utf-8"), algo_name
    except UnicodeDecodeError:
        raise DecryptionError("ถอดรหัสได้ แต่ผลลัพธ์ไม่ใช่ข้อความ UTF-8") from None


# ===========================================================================
# ส่วนที่ 2: โปรแกรม (ถามข้อมูลจากผู้ใช้ แล้วเรียกโค้ดถอดรหัสในส่วนที่ 1)
# ===========================================================================
def ask_ciphertext() -> str:
    """ถาม Ciphertext (ข้อความ Base64 ที่ได้จาก encrypt.py)"""
    return input("Ciphertext (Base64): ")


def ask_key() -> str:
    """ถาม Key (ใช้ getpass เพื่อไม่ให้ Key แสดงบนหน้าจอขณะพิมพ์)"""
    key = getpass("Key (รหัสผ่าน ตัวอักษรจะไม่แสดงขณะพิมพ์): ")
    if not key:
        sys.exit("ต้องใส่ Key")
    return key


ALG_NAMES = ", ".join(ALGORITHMS)            # ชื่อหลักทั้งหมด ใช้ในข้อความ error ของ -a
ALG_EXAMPLES = "aes-256-gcm, aes-128-cbc, chacha20"  # ตัวอย่างสั้นๆ ที่แสดงตอนถาม Alg
LIST_COMMANDS = ("list", "?")              # พิมพ์คำเหล่านี้ตอนถาม Alg เพื่อดูชื่อทั้งหมด
ALG_HELP = f"เช่น {ALG_EXAMPLES} (ดูทั้งหมดใน README หรือพิมพ์ list ตอนโปรแกรมถาม Alg)"


def print_alg_list() -> None:
    """แสดงชื่อ Alg ทั้งหมดที่พิมพ์ได้ พร้อมชื่อเต็มและคำอธิบาย"""
    print("ชื่อ Alg ที่พิมพ์ได้:")
    for name, alg in ALGORITHMS.items():
        print(f"  {name:<16} {alg.title:<28} {alg.description}")
    print("  (ไม่บอกขนาด เช่น aes, aes-gcm, aes-cbc = 256 bit)")


def ask_alg() -> str:
    """
    ให้ผู้ใช้พิมพ์ชื่อ Alg เอง แล้วคืนค่าชื่อหลัก เช่น 'aes-256-gcm'
    พิมพ์ได้ทั้งชื่อสั้น (aes-256-gcm) และชื่อเต็ม (AES-256-GCM) ไม่สนตัวพิมพ์เล็ก/ใหญ่
    พิมพ์ list เพื่อดูชื่อทั้งหมด
    """
    # วนถามจนกว่าจะได้ชื่อที่รู้จัก
    while True:
        answer = input(f"Alg (พิมพ์ชื่อ เช่น {ALG_EXAMPLES} หรือพิมพ์ list เพื่อดูทั้งหมด): ").strip()
        if not answer:
            print("ต้องพิมพ์ชื่อ Alg")
            continue
        if answer.lower() in LIST_COMMANDS:
            print_alg_list()
            continue
        name = resolve_algo_name(answer)
        if name is not None:
            return name
        print(f"ไม่รู้จัก Alg '{answer}' พิมพ์ list เพื่อดูชื่อทั้งหมด")


def alg_arg(text: str) -> str:
    """
    ใช้กับ argparse (-a): แปลงชื่อที่พิมพ์เป็นชื่อหลักด้วยกฎเดียวกับ ask_alg
    ถ้าไม่รู้จักชื่อ argparse จะแสดงข้อความ error พร้อมชื่อที่ใช้ได้ และหยุดโปรแกรม
    """
    name = resolve_algo_name(text)
    if name is None:
        raise argparse.ArgumentTypeError(f"ไม่รู้จัก Alg '{text}' ชื่อที่ใช้ได้: {ALG_NAMES}")
    return name


def main() -> None:
    # ---- อ่านค่าจาก command line ----
    parser = argparse.ArgumentParser(
        description="ถอดรหัส: Ciphertext (Base64) + Key + Alg -> Plaintext",
    )
    parser.add_argument("ciphertext", nargs="?", help="Ciphertext: ข้อความ Base64 ที่เข้ารหัสแล้ว")
    parser.add_argument("-i", "--input", help="อ่าน Ciphertext (Base64) จากไฟล์")
    parser.add_argument(
        "-a", "--alg", "--algo",
        dest="alg",
        metavar="ALG",
        type=alg_arg,  # ตรวจและแปลงชื่อด้วยกฎเดียวกับตอนพิมพ์
        help=f"Alg: ชื่ออัลกอริทึมที่ใช้ตอนเข้ารหัส {ALG_HELP} ถ้าไม่ระบุ โปรแกรมจะให้พิมพ์ชื่อ",
    )
    args = parser.parse_args()

    # ---- เตรียมข้อมูล 3 อย่าง: Ciphertext, Key, Alg (ถามเฉพาะที่ยังไม่ได้ระบุมา) ----
    # Ciphertext: จากไฟล์ (-i) > จาก argument > ถามผู้ใช้
    if args.input:
        try:
            with open(args.input, "r", encoding="ascii") as f:
                ciphertext = f.read()
        except (OSError, UnicodeDecodeError) as e:
            sys.exit(f"อ่านไฟล์ไม่ได้: {e}")
    elif args.ciphertext is not None:
        ciphertext = args.ciphertext
    else:
        ciphertext = ask_ciphertext()

    # Key: ต้องเป็น Key เดียวกับตอนเข้ารหัส เพราะเป็น Symmetric
    key = ask_key()

    # Alg: ต้องเป็นอัลกอริทึมเดียวกับตอนเข้ารหัส
    alg_name = args.alg or ask_alg()

    # ---- ถอดรหัส (ตรวจว่า Alg ที่เลือกตรงกับใน Ciphertext ก่อน) ----
    try:
        plaintext, _ = decrypt_from_base64(ciphertext, key, expected_algo=alg_name)
    except DecryptionError as e:
        # Alg ไม่ตรง, Key ผิด, ข้อมูลถูกแก้ไข, ไม่ใช่ Base64 ฯลฯ
        sys.exit(f"เกิดข้อผิดพลาด: {e}")

    # ---- แสดงผลสรุป (Key แสดงเป็น * เหมือน encrypt.py) ----
    print("\n========== ผลการถอดรหัส ==========")
    print(f"Ciphertext : {ciphertext.strip()}")
    print(f"Key        : {'*' * len(key)} (ซ่อนไว้ {len(key)} ตัวอักษร)")
    print(f"Alg        : {ALGORITHMS[alg_name].title}")
    print(f"Plaintext  : {plaintext}")


if __name__ == "__main__":
    main()
