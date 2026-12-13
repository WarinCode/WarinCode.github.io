"""
encrypt.py - เข้ารหัสแบบ Symmetric: รับ Plaintext + Key + Alg แล้วได้ Ciphertext เป็น Base64

    Plaintext  : ข้อความที่ต้องการเข้ารหัส
    Key        : รหัสผ่านที่ใช้เข้ารหัส (ต้องใช้ Key เดียวกันตอนถอดรหัส เพราะเป็น Symmetric)
    Alg        : ชื่ออัลกอริทึมที่ใช้เข้ารหัส พิมพ์ชื่อเอง มี 19 ตัว (รายละเอียดใน README.md)
                   AES 128/192/256 bit ในโหมด gcm, gcm-siv, ccm, ocb3, cbc, ctr
                     เช่น aes-128-gcm, aes-192-ccm, aes-256-cbc, aes-256-ctr
                   chacha20 : ChaCha20-Poly1305
                 พิมพ์ชื่อเต็มก็ได้ เช่น AES-256-GCM และไม่สนตัวพิมพ์เล็ก/ใหญ่
                 พิมพ์ list ตอนโปรแกรมถาม Alg เพื่อดูชื่อทั้งหมด
    Ciphertext : ผลลัพธ์ที่เข้ารหัสแล้ว ในรูป Base64

ไฟล์นี้รวมโค้ดเข้ารหัสไว้ครบในไฟล์เดียว ไม่ต้องใช้ไฟล์อื่น
ค่าต่างๆ (algo_id, ขนาด salt, nonce, การสร้างกุญแจ) ต้องตรงกับ decrypt.py เสมอ
ถ้าแก้หรือเพิ่มอัลกอริทึมในไฟล์นี้ ต้องแก้ decrypt.py ให้ตรงกันด้วย

อัลกอริทึมที่เลือกได้ (AES มี 3 ขนาดกุญแจ: 128, 192, 256 bit ในทุกโหมด):

    AES-GCM      : aes-128-gcm, aes-192-gcm, aes-256-gcm             (AEAD มาตรฐานที่ใช้มากที่สุด)
    AES-GCM-SIV  : aes-128-gcm-siv, aes-192-gcm-siv, aes-256-gcm-siv (AEAD ทนต่อ nonce ซ้ำ)
    AES-CCM      : aes-128-ccm, aes-192-ccm, aes-256-ccm             (AEAD ใช้ใน IoT, Bluetooth, WPA2)
    AES-OCB3     : aes-128-ocb3, aes-192-ocb3, aes-256-ocb3          (AEAD เร็วมาก)
    AES-CBC      : aes-128-cbc, aes-192-cbc, aes-256-cbc             (+ HMAC-SHA256 แบบดั้งเดิม)
    AES-CTR      : aes-128-ctr, aes-192-ctr, aes-256-ctr             (+ HMAC-SHA256 แบบ stream)
    ChaCha20     : chacha20                                          (AEAD ไม่ใช่ AES)

รูปแบบข้อมูลที่เข้ารหัสแล้ว (ก่อนแปลงเป็น Base64):

    [ algo_id 1 byte ][ salt 16 bytes ][ ส่วนที่แต่ละอัลกอริทึมสร้าง ]
    |<---------- header ---------->|

    - AEAD (GCM, GCM-SIV, CCM, OCB3, ChaCha20) : [ nonce 12 ][ ciphertext ][ tag 16 ]
    - AES-CBC + HMAC : [ iv 16 ][ ciphertext (padding ให้ครบทีละ 16 bytes) ][ hmac 32 ]
    - AES-CTR + HMAC : [ nonce 16 ][ ciphertext ][ hmac 32 ]

algo_id ที่อยู่ไบต์แรกบอกว่าข้อมูลนี้เข้ารหัสด้วยอัลกอริทึมไหน
decrypt.py ใช้ค่านี้ตรวจว่า Alg ที่ผู้ใช้พิมพ์ตรงกับตอนเข้ารหัสหรือไม่

ติดตั้งไลบรารี:
    python -m pip install -r requirements.txt

วิธีใช้:
    python encrypt.py                                   # ถาม Plaintext, Key, Alg ทีละขั้น
    python encrypt.py "ข้อความลับ"                       # ใส่ Plaintext แล้วถาม Key และ Alg
    python encrypt.py "ข้อความลับ" -a aes-128-gcm             # ใส่ชื่อ Alg มาเลย ไม่ต้องพิมพ์ทีหลัง
    python encrypt.py "ข้อความลับ" -a aes-256-cbc -o out.txt  # บันทึก Ciphertext ลงไฟล์ด้วย
"""

import argparse
import base64
import os
import sys
from dataclasses import dataclass
from getpass import getpass
from typing import Callable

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
# ส่วนที่ 1: โค้ดเข้ารหัส
# ===========================================================================

# ---------------------------------------------------------------------------
# ค่าคงที่ที่ใช้ร่วมกันทุกอัลกอริทึม (ต้องตรงกับ decrypt.py)
# ---------------------------------------------------------------------------
SALT_SIZE = 16               # salt สุ่มใหม่ทุกครั้ง ใช้ตอนแปลงรหัสผ่านเป็นกุญแจ

AEAD_NONCE_SIZE = 12         # ขนาด nonce ที่ใช้กับทุกโหมด AEAD ในไฟล์นี้
AEAD_TAG_SIZE = 16           # ขนาด authentication tag ที่ AEAD ต่อท้าย ciphertext

AES_BLOCK_SIZE = 16          # AES เข้ารหัสทีละ block ขนาด 16 bytes (128 bit) เสมอ ไม่ว่ากุญแจขนาดไหน
AES_BLOCK_BITS = 128         # ขนาด block ของ AES เป็นบิต ใช้กับ PKCS7 padding
HMAC_KEY_SIZE = 32           # กุญแจ HMAC-SHA256 (32 bytes)

AES_KEY_BITS = (128, 192, 256)  # ขนาดกุญแจ AES ที่รองรับ


# ---------------------------------------------------------------------------
# การแปลงรหัสผ่านเป็นกุญแจ (Key Derivation)
# ---------------------------------------------------------------------------
def derive_key(password: str, salt: bytes, length: int) -> bytes:
    """
    แปลงรหัสผ่านที่คนจำได้ ให้เป็นกุญแจแบบสุ่มยาว `length` bytes ด้วย Scrypt

    - Scrypt ถูกออกแบบให้ช้าและใช้หน่วยความจำมาก ทำให้การเดารหัสผ่านทีละล้านครั้งทำได้ยาก
    - n=2**15, r=8, p=1 คือค่าความยากที่แนะนำทั่วไป (ใช้แรม ~32 MB ต่อครั้ง)
    - salt ทำให้รหัสผ่านเดียวกันได้กุญแจคนละตัวในแต่ละครั้ง
    - decrypt.py ใช้ค่าเดียวกันนี้ทุกตัว จึงได้กุญแจดอกเดิมจากรหัสผ่าน + salt เดิม
    """
    kdf = Scrypt(salt=salt, length=length, n=2**15, r=8, p=1)
    return kdf.derive(password.encode("utf-8"))


# ---------------------------------------------------------------------------
# กลุ่มที่ 1: AEAD (Authenticated Encryption with Associated Data)
# ---------------------------------------------------------------------------
# AEAD คือการเข้ารหัสที่สร้าง tag ตรวจสอบความถูกต้องไปพร้อมกันในตัว
# ถ้ามีใครแก้ไขข้อมูลแม้แต่บิตเดียว การถอดรหัสจะล้มเหลวทันที
#
# ทุกโหมด AEAD ในไฟล์นี้ใช้งานเหมือนกันหมด: สร้างจากกุญแจ แล้วเรียก .encrypt(nonce, data, ad)
# จึงเขียนฟังก์ชันกลางชุดเดียว (_make_aead_encrypt) แล้วส่ง "วิธีสร้างตัวเข้ารหัส" เข้าไป
#
#   AES-GCM      : มาตรฐานที่ใช้มากที่สุด (HTTPS/TLS, Wi-Fi WPA3, VPN)
#   AES-GCM-SIV  : เหมือน GCM แต่ถ้าเผลอใช้ nonce ซ้ำ ความปลอดภัยเสียน้อยกว่ามาก (RFC 8452)
#   AES-CCM      : CTR + CBC-MAC ใช้ในอุปกรณ์เล็กๆ (Bluetooth LE, Zigbee, Wi-Fi WPA2)
#   AES-OCB3     : เข้ารหัสและสร้าง tag ในรอบเดียว จึงเร็วมาก (RFC 7253)
#   ChaCha20-Poly1305 : ไม่ใช่ AES เร็วบนเครื่องที่ไม่มีชิปช่วย AES (TLS 1.3, WireGuard)

AeadFactory = Callable[[bytes], object]  # รับกุญแจ แล้วคืนตัวเข้ารหัส เช่น AESGCM(key)
EncryptFunc = Callable[[bytes, bytes, bytes], bytes]  # (key, plaintext, header) -> body


def _make_aead_encrypt(factory: AeadFactory) -> EncryptFunc:
    """สร้างฟังก์ชัน encrypt สำหรับโหมด AEAD จากตัวสร้าง เช่น AESGCM"""

    def encrypt(key: bytes, plaintext: bytes, header: bytes) -> bytes:
        nonce = os.urandom(AEAD_NONCE_SIZE)  # ห้ามใช้ nonce ซ้ำกับกุญแจเดิม จึงสุ่มใหม่ทุกครั้ง
        # header ถูกส่งเป็น "associated data": ไม่ถูกเข้ารหัส แต่ถูกรวมในการคำนวณ tag
        # ถ้ามีใครแก้ algo_id หรือ salt ใน header การถอดรหัสก็จะล้มเหลวเช่นกัน
        ciphertext_and_tag = factory(key).encrypt(nonce, plaintext, header)
        return nonce + ciphertext_and_tag

    return encrypt


# ---------------------------------------------------------------------------
# กลุ่มที่ 2: AES แบบไม่มีการตรวจสอบในตัว + HMAC-SHA256 (Encrypt-then-MAC)
# ---------------------------------------------------------------------------
# CBC และ CTR "เข้ารหัสอย่างเดียว" ไม่ได้ตรวจว่าข้อมูลถูกแก้หรือไม่
# จึงต้องเพิ่ม HMAC-SHA256 เอง โดยใช้หลัก Encrypt-then-MAC:
#   1) เข้ารหัสข้อมูลด้วย AES
#   2) คำนวณ HMAC ทับ header + iv/nonce + ciphertext
# ตอนถอดรหัส (ใน decrypt.py) จะตรวจ HMAC ก่อนเสมอ ถ้าไม่ตรงก็ไม่ถอดรหัสเลย
#
# ต้องใช้กุญแจ 2 ดอก: กุญแจ AES (16/24/32 bytes ตามขนาด) + กุญแจ HMAC (32 bytes)
# จึงสร้างกุญแจยาว (ขนาด AES + 32) bytes จากรหัสผ่าน แล้วแบ่งเป็น 2 ส่วน

def _split_keys(key: bytes, aes_key_size: int) -> tuple[bytes, bytes]:
    """แบ่งกุญแจเป็น (กุญแจ AES, กุญแจ HMAC)"""
    return key[:aes_key_size], key[aes_key_size:]


def _hmac_sha256(mac_key: bytes, data: bytes) -> bytes:
    """คำนวณ HMAC-SHA256 ของข้อมูล ได้ผลยาว 32 bytes"""
    h = hmac.HMAC(mac_key, hashes.SHA256())
    h.update(data)
    return h.finalize()


# ---- AES-CBC + HMAC --------------------------------------------------------
# CBC: แต่ละ block ถูก XOR กับ block ก่อนหน้าก่อนเข้ารหัส เป็นโหมดดั้งเดิมที่ระบบเก่ารองรับ
# ต้องเติม padding (PKCS7) ให้ข้อมูลยาวครบทีละ 16 bytes

def _make_cbc_hmac_encrypt(aes_key_size: int) -> EncryptFunc:
    """สร้างฟังก์ชัน encrypt ของ AES-CBC + HMAC ตามขนาดกุญแจ AES"""

    def encrypt(key: bytes, plaintext: bytes, header: bytes) -> bytes:
        enc_key, mac_key = _split_keys(key, aes_key_size)
        iv = os.urandom(AES_BLOCK_SIZE)  # IV ของ CBC ต้องสุ่มและเดาไม่ได้

        padder = padding.PKCS7(AES_BLOCK_BITS).padder()
        padded = padder.update(plaintext) + padder.finalize()

        encryptor = Cipher(algorithms.AES(enc_key), modes.CBC(iv)).encryptor()
        ciphertext = encryptor.update(padded) + encryptor.finalize()

        # HMAC ครอบทั้ง header + iv + ciphertext เพื่อกันการแก้ไขทุกส่วน
        tag = _hmac_sha256(mac_key, header + iv + ciphertext)
        return iv + ciphertext + tag

    return encrypt


# ---- AES-CTR + HMAC --------------------------------------------------------
# CTR: เข้ารหัสตัวนับ (counter) แล้ว XOR กับข้อมูล ทำให้ AES ทำงานแบบ stream cipher
# ไม่ต้องมี padding ข้อมูลยาวเท่าไร ciphertext ก็ยาวเท่านั้น

def _make_ctr_hmac_encrypt(aes_key_size: int) -> EncryptFunc:
    """สร้างฟังก์ชัน encrypt ของ AES-CTR + HMAC ตามขนาดกุญแจ AES"""

    def encrypt(key: bytes, plaintext: bytes, header: bytes) -> bytes:
        enc_key, mac_key = _split_keys(key, aes_key_size)
        nonce = os.urandom(AES_BLOCK_SIZE)  # ค่าเริ่มต้นของตัวนับ ห้ามซ้ำกับกุญแจเดิม จึงสุ่มใหม่ทุกครั้ง

        encryptor = Cipher(algorithms.AES(enc_key), modes.CTR(nonce)).encryptor()
        ciphertext = encryptor.update(plaintext) + encryptor.finalize()

        tag = _hmac_sha256(mac_key, header + nonce + ciphertext)
        return nonce + ciphertext + tag

    return encrypt


# ---------------------------------------------------------------------------
# ทะเบียนอัลกอริทึม
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Algorithm:
    algo_id: int        # เลขที่เก็บในไบต์แรกของข้อมูล (ห้ามซ้ำ ห้ามเปลี่ยน และต้องตรงกับ decrypt.py)
    title: str          # ชื่อเต็มที่แสดงให้ผู้ใช้เห็น
    description: str    # คำอธิบายสั้นๆ ของอัลกอริทึม
    key_size: int       # ความยาวกุญแจที่ต้องสร้างจากรหัสผ่าน (bytes)
    encrypt: EncryptFunc


# ข้อมูลของแต่ละโหมด AES:
#   ชื่อโหมดในชื่อสั้น, ชื่อโหมดในชื่อเต็ม, คำอธิบาย, ฟังก์ชันสร้าง encrypt
#   และ algo_id ของขนาด 128 / 192 / 256 bit ตามลำดับ
#
# algo_id 1 (aes-256-gcm) และ 3 (aes-256-cbc) เป็นเลขเดิมจากเวอร์ชันก่อน ห้ามเปลี่ยน
# เพื่อให้ Ciphertext เก่ายังถอดรหัสได้ (algo_id 2 คือ chacha20)
_AES_MODES = [
    # (ชื่อสั้น, ชื่อเต็ม, คำอธิบาย, วิธีสร้าง encrypt จากขนาดกุญแจ, (id 128, id 192, id 256))
    ("gcm", "GCM", "AEAD มาตรฐานที่ใช้มากที่สุด",
     lambda size: _make_aead_encrypt(AESGCM), (4, 5, 1)),
    ("gcm-siv", "GCM-SIV", "AEAD ทนต่อการใช้ nonce ซ้ำ",
     lambda size: _make_aead_encrypt(AESGCMSIV), (14, 15, 16)),
    ("ccm", "CCM", "AEAD ใช้ใน IoT, Bluetooth, Wi-Fi WPA2",
     lambda size: _make_aead_encrypt(lambda k: AESCCM(k, tag_length=AEAD_TAG_SIZE)), (11, 12, 13)),
    ("ocb3", "OCB3", "AEAD เร็วมาก ทำงานรอบเดียว",
     lambda size: _make_aead_encrypt(AESOCB3), (17, 18, 19)),
    ("cbc", "CBC + HMAC-SHA256", "แบบดั้งเดิม เข้ากันได้กับระบบเก่า",
     lambda size: _make_cbc_hmac_encrypt(size), (6, 7, 3)),
    ("ctr", "CTR + HMAC-SHA256", "แบบ stream ไม่มี padding",
     lambda size: _make_ctr_hmac_encrypt(size), (8, 9, 10)),
]


def _build_algorithms() -> dict[str, Algorithm]:
    """สร้างทะเบียนอัลกอริทึมทั้งหมด: AES ทุกโหมด x ทุกขนาดกุญแจ + ChaCha20-Poly1305"""
    table: dict[str, Algorithm] = {}

    for mode, mode_title, description, make, ids in _AES_MODES:
        for bits, algo_id in zip(AES_KEY_BITS, ids):
            size = bits // 8                              # 128 -> 16, 192 -> 24, 256 -> 32 bytes
            needs_hmac_key = "HMAC" in mode_title         # CBC/CTR ต้องมีกุญแจ HMAC เพิ่มอีก 32 bytes
            table[f"aes-{bits}-{mode}"] = Algorithm(
                algo_id=algo_id,
                title=f"AES-{bits}-{mode_title}",         # เช่น AES-128-GCM, AES-256-CBC + HMAC-SHA256
                description=description,
                key_size=size + (HMAC_KEY_SIZE if needs_hmac_key else 0),
                encrypt=make(size),
            )

    table["chacha20"] = Algorithm(
        algo_id=2,
        title="ChaCha20-Poly1305",
        description="AEAD ไม่ใช่ AES เร็วบนอุปกรณ์ที่ไม่มีชิปช่วย AES",
        key_size=32,
        encrypt=_make_aead_encrypt(ChaCha20Poly1305),
    )
    return table


ALGORITHMS: dict[str, Algorithm] = _build_algorithms()
assert len({algo.algo_id for algo in ALGORITHMS.values()}) == len(ALGORITHMS), "algo_id ซ้ำกัน"


# ---------------------------------------------------------------------------
# แปลงชื่อ Alg ที่ผู้ใช้พิมพ์ ให้เป็นชื่อหลัก (เช่น "AES-256-GCM" -> "aes-256-gcm")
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
# ฟังก์ชันหลัก: ข้อความ -> เข้ารหัส -> Base64
# ---------------------------------------------------------------------------
def encrypt_bytes(plaintext: bytes, password: str, algo_name: str) -> bytes:
    """เข้ารหัส bytes ด้วยอัลกอริทึมที่เลือก แล้วคืนค่า header + ข้อมูลที่เข้ารหัส"""
    name = resolve_algo_name(algo_name)
    if name is None:
        raise ValueError(f"ไม่รู้จักอัลกอริทึม: {algo_name}")
    algo = ALGORITHMS[name]

    salt = os.urandom(SALT_SIZE)                  # salt ใหม่ทุกครั้ง
    header = bytes([algo.algo_id]) + salt         # ไบต์แรกบอกอัลกอริทึม ตามด้วย salt
    key = derive_key(password, salt, algo.key_size)
    return header + algo.encrypt(key, plaintext, header)


def encrypt_to_base64(text: str, password: str, algo_name: str) -> str:
    """เข้ารหัสข้อความ แล้วแปลงผลเป็น Base64 เพื่อให้คัดลอก/ส่งต่อเป็นตัวอักษรธรรมดาได้"""
    blob = encrypt_bytes(text.encode("utf-8"), password, algo_name)
    return base64.b64encode(blob).decode("ascii")


# ===========================================================================
# ส่วนที่ 2: โปรแกรม (ถามข้อมูลจากผู้ใช้ แล้วเรียกโค้ดเข้ารหัสในส่วนที่ 1)
# ===========================================================================
def ask_plaintext() -> str:
    """ถาม Plaintext (ข้อความที่ต้องการเข้ารหัส)"""
    return input("Plaintext (ข้อความที่ต้องการเข้ารหัส): ")


def ask_key() -> str:
    """
    ถาม Key 2 ครั้งเพื่อกันพิมพ์ผิด
    ใช้ getpass เพื่อไม่ให้ Key แสดงบนหน้าจอขณะพิมพ์ (กันคนข้างๆ แอบดู)
    """
    key = getpass("Key (รหัสผ่าน ตัวอักษรจะไม่แสดงขณะพิมพ์): ")
    if not key:
        sys.exit("ต้องใส่ Key")
    if getpass("Key อีกครั้ง (ยืนยัน): ") != key:
        sys.exit("Key ทั้งสองครั้งไม่ตรงกัน")
    return key


ALG_NAMES = ", ".join(ALGORITHMS)            # ชื่อหลักทั้งหมด ใช้ในข้อความ error ของ -a
ALG_EXAMPLES = "aes-256-gcm, aes-128-cbc, chacha20"  # ตัวอย่างสั้นๆ ที่แสดงตอนถาม Alg
LIST_COMMANDS = ("list", "?")              # พิมพ์คำเหล่านี้ตอนถาม Alg เพื่อดูชื่อทั้งหมด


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


ALG_HELP = f"เช่น {ALG_EXAMPLES} (ดูทั้งหมดใน README หรือพิมพ์ list ตอนโปรแกรมถาม Alg)"


def main() -> None:
    # ---- อ่านค่าจาก command line ----
    parser = argparse.ArgumentParser(
        description="เข้ารหัสแบบ Symmetric: Plaintext + Key + Alg -> Ciphertext (Base64)",
    )
    parser.add_argument("plaintext", nargs="?", help="Plaintext: ข้อความที่ต้องการเข้ารหัส")
    parser.add_argument(
        "-a", "--alg", "--algo",
        dest="alg",
        metavar="ALG",
        type=alg_arg,  # ตรวจและแปลงชื่อด้วยกฎเดียวกับตอนพิมพ์
        help=f"Alg: ชื่ออัลกอริทึม {ALG_HELP} ถ้าไม่ระบุ โปรแกรมจะให้พิมพ์ชื่อ",
    )
    parser.add_argument("-o", "--output", help="บันทึก Ciphertext (Base64) ลงไฟล์")
    args = parser.parse_args()

    # ---- เตรียมข้อมูล 3 อย่าง: Plaintext, Key, Alg (ถามเฉพาะที่ยังไม่ได้ระบุมา) ----
    plaintext = args.plaintext if args.plaintext is not None else ask_plaintext()
    key = ask_key()
    alg_name = args.alg or ask_alg()

    # ---- เข้ารหัส ----
    ciphertext = encrypt_to_base64(plaintext, key, alg_name)

    # ---- แสดงผลสรุป ----
    # Key แสดงเป็น * แทน เพื่อไม่ให้รหัสผ่านค้างอยู่บนหน้าจอหรือใน log
    print("\n========== ผลการเข้ารหัส ==========")
    print(f"Plaintext  : {plaintext}")
    print(f"Key        : {'*' * len(key)} (ซ่อนไว้ {len(key)} ตัวอักษร)")
    print(f"Alg        : {ALGORITHMS[alg_name].title}")
    print("Ciphertext (Base64):")
    print(ciphertext)

    # ---- บันทึกลงไฟล์ ถ้าผู้ใช้ระบุ -o ----
    if args.output:
        with open(args.output, "w", encoding="ascii") as f:  # Base64 เป็นตัวอักษร ASCII ล้วน
            f.write(ciphertext)
        print(f"\nบันทึก Ciphertext ลงไฟล์แล้ว: {args.output}")


if __name__ == "__main__":
    main()
