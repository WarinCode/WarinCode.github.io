# Symmetric Encryption (Base64)

โปรแกรม Python สำหรับเข้ารหัสและถอดรหัสข้อความแบบ **Symmetric** ผลลัพธ์เป็น **Base64**
เลือกอัลกอริทึมได้ 19 ตัว: AES ขนาดกุญแจ 128 / 192 / 256 bit ใน 6 โหมด (GCM, GCM-SIV, CCM, OCB3, CBC, CTR) และ ChaCha20-Poly1305
ดูรายชื่อทั้งหมดที่ [อัลกอริทึมที่เลือกได้](#อัลกอริทึมที่เลือกได้)

```
encrypt.py :  Plaintext  + Key + Alg  ->  Ciphertext (Base64)
decrypt.py :  Ciphertext + Key + Alg  ->  Plaintext
```

## เริ่มใช้งานเร็วๆ

```powershell
python -m pip install -r requirements.txt
```
```powershell
python encrypt.py "ข้อความลับ" -a aes-256-gcm -o out.txt
```
```powershell
python decrypt.py -i out.txt -a aes-256-gcm
```

ทั้งสองคำสั่งจะถาม **Key** ก่อนทำงาน ต้องใช้ Key เดียวกันทั้งตอนเข้ารหัสและถอดรหัส

---

## คำที่ใช้ในโปรแกรม

| คำ | ความหมาย |
|---|---|
| **Plaintext** | ข้อความที่ต้องการเข้ารหัส หรือข้อความเดิมที่ได้หลังถอดรหัส |
| **Key** | รหัสผ่านที่ใช้ทั้งเข้ารหัสและถอดรหัส ต้องเป็นตัวเดียวกัน เพราะเป็น Symmetric |
| **Alg** | อัลกอริทึมที่ใช้เข้ารหัส ต้องเลือกตัวเดียวกันทั้งตอน encrypt และ decrypt |
| **Ciphertext** | ผลลัพธ์ที่เข้ารหัสแล้ว อยู่ในรูป Base64 |

## ไฟล์ในโปรเจค

| ไฟล์ | ใช้ทำอะไร | รันเองได้ไหม |
|---|---|---|
| [`encrypt.py`](encrypt.py) | เข้ารหัส: Plaintext + Key + Alg → Ciphertext | ✅ `python encrypt.py` |
| [`decrypt.py`](decrypt.py) | ถอดรหัส: Ciphertext + Key + Alg → Plaintext | ✅ `python decrypt.py` |
| [`requirements.txt`](requirements.txt) | รายชื่อ package ที่ต้องติดตั้ง (`cryptography`) | ❌ ใช้กับ `pip install -r` |
| `.gitignore` | บอก git ไม่ให้เก็บ `__pycache__` และ `out.txt` | ❌ |

`encrypt.py` และ `decrypt.py` รวมโค้ดเข้ารหัสไว้ครบในตัวเอง ไม่ต้องใช้ไฟล์อื่น
ส่งหรือคัดลอกแค่ 2 ไฟล์นี้ (พร้อม `requirements.txt` ถ้าต้องการ) ก็รันได้เลย
และแต่ละไฟล์รันแยกกันได้: เครื่องที่ถอดรหัสอย่างเดียวมีแค่ `decrypt.py` ก็พอ

---

## การติดตั้ง

ต้องมี Python 3.10 ขึ้นไป (ทดสอบแล้วกับ Python 3.15) แล้วติดตั้ง package:

```powershell
python -m pip install -r requirements.txt
```

ใช้ `python -m pip` แทน `pip` เฉยๆ เพื่อให้ package ถูกติดตั้งลงใน Python ตัวเดียวกับที่คำสั่ง `python` เปิด

---

## `encrypt.py` — เข้ารหัส

### รูปแบบคำสั่ง

```
python encrypt.py [Plaintext] [-a ALG] [-o ไฟล์]
```

| ส่วน | ต้องใส่ไหม | ความหมาย |
|---|---|---|
| `Plaintext` | ไม่ต้อง | ข้อความที่จะเข้ารหัส ถ้ามีช่องว่างให้ใส่ใน `"..."` ถ้าไม่ใส่ โปรแกรมจะถาม |
| `-a`, `--alg`, `--algo` | ไม่ต้อง | ชื่อ Alg เช่น `aes-256-gcm`, `aes-128-cbc`, `chacha20` ([ดูทั้งหมด](#อัลกอริทึมที่เลือกได้)) ถ้าไม่ใส่ โปรแกรมจะให้พิมพ์ชื่อ |
| `-o`, `--output` | ไม่ต้อง | บันทึก Ciphertext ลงไฟล์ด้วย (นอกจากแสดงบนจอ) |
| `-h`, `--help` | ไม่ต้อง | แสดงวิธีใช้ |

**Key ต้องพิมพ์ตอนโปรแกรมถามเสมอ** โปรแกรมไม่รับ Key จาก command line เพราะคำสั่งที่พิมพ์จะถูกเก็บในประวัติของเทอร์มินัล
ตอนพิมพ์ Key ตัวอักษรจะไม่แสดงบนจอ และต้องพิมพ์ 2 ครั้งเพื่อยืนยัน

### ลำดับที่โปรแกรมถาม
1. **Plaintext** (ถ้ายังไม่ได้ใส่ในคำสั่ง)
2. **Key** และ Key อีกครั้งเพื่อยืนยัน
3. **Alg** (ถ้ายังไม่ได้ใส่ `-a`) พิมพ์ชื่ออัลกอริทึม ดูหัวข้อ [การพิมพ์ชื่อ Alg](#การพิมพ์ชื่อ-alg)

### ตัวอย่าง

ถามทุกอย่างทีละขั้น:
```powershell
python encrypt.py
```

ใส่ Plaintext มาเลย แล้วพิมพ์ชื่อ Alg ตอนโปรแกรมถาม:
```powershell
python encrypt.py "สวัสดีครับ"
```

ใส่ Plaintext และ Alg มาเลย (ถามแค่ Key):
```powershell
python encrypt.py "สวัสดีครับ" -a aes-128-gcm
```

บันทึก Ciphertext ลงไฟล์ `out.txt` ด้วย:
```powershell
python encrypt.py "สวัสดีครับ" -a aes-256-cbc -o out.txt
```

### ตัวอย่างหน้าจอ

```
> python encrypt.py
Plaintext (ข้อความที่ต้องการเข้ารหัส): สวัสดีครับ
Key (รหัสผ่าน ตัวอักษรจะไม่แสดงขณะพิมพ์):
Key อีกครั้ง (ยืนยัน):
Alg (พิมพ์ชื่อ เช่น aes-256-gcm, aes-128-cbc, chacha20 หรือพิมพ์ list เพื่อดูทั้งหมด): aes-192-ctr

========== ผลการเข้ารหัส ==========
Plaintext  : สวัสดีครับ
Key        : ******** (ซ่อนไว้ 8 ตัวอักษร)
Alg        : AES-192-CTR + HMAC-SHA256
Ciphertext (Base64):
CSWENvhLa35VvVdPOQPJvBlmp5yn6clrX1Ztoq5x06g8...
```

ถ้าจำชื่อไม่ได้ พิมพ์ `list` ตอนโปรแกรมถาม Alg จะได้รายชื่อทั้งหมด แล้วโปรแกรมถามใหม่:
```
Alg (พิมพ์ชื่อ เช่น aes-256-gcm, aes-128-cbc, chacha20 หรือพิมพ์ list เพื่อดูทั้งหมด): list
ชื่อ Alg ที่พิมพ์ได้:
  aes-128-gcm      AES-128-GCM                  AEAD มาตรฐานที่ใช้มากที่สุด
  aes-192-gcm      AES-192-GCM                  AEAD มาตรฐานที่ใช้มากที่สุด
  aes-256-gcm      AES-256-GCM                  AEAD มาตรฐานที่ใช้มากที่สุด
  ...
  aes-256-ctr      AES-256-CTR + HMAC-SHA256    แบบ stream ไม่มี padding
  chacha20         ChaCha20-Poly1305            AEAD ไม่ใช่ AES เร็วบนอุปกรณ์ที่ไม่มีชิปช่วย AES
  (ไม่บอกขนาด เช่น aes, aes-gcm, aes-cbc = 256 bit)
Alg (พิมพ์ชื่อ เช่น aes-256-gcm, aes-128-cbc, chacha20 หรือพิมพ์ list เพื่อดูทั้งหมด):
```

**สิ่งที่ต้องจำไว้ใช้ตอนถอดรหัส:** Ciphertext, Key และ Alg
การเข้ารหัสข้อความเดิมด้วย Key เดิมจะได้ Ciphertext **ไม่ซ้ำกันทุกครั้ง** ซึ่งเป็นเรื่องปกติ (มีการสุ่ม salt และ nonce ทุกครั้ง)

### ข้อความแจ้งข้อผิดพลาด

| ข้อความ | สาเหตุ |
|---|---|
| `ต้องใส่ Key` | กด Enter โดยไม่พิมพ์ Key |
| `Key ทั้งสองครั้งไม่ตรงกัน` | พิมพ์ Key ครั้งที่สองไม่เหมือนครั้งแรก |
| `ไม่รู้จัก Alg '...' พิมพ์ list เพื่อดูชื่อทั้งหมด` | พิมพ์ชื่อ Alg ผิดตอนโปรแกรมถาม (โปรแกรมจะถามใหม่) |
| `argument -a/--alg/--algo: ไม่รู้จัก Alg '...' ชื่อที่ใช้ได้: ...` | ใส่ชื่อ Alg ผิดใน `-a` (โปรแกรมหยุด และแสดงชื่อที่ใช้ได้ทั้งหมด) |
| `ต้องพิมพ์ชื่อ Alg` | กด Enter โดยไม่พิมพ์ชื่อ Alg (โปรแกรมจะถามใหม่) |

---

## `decrypt.py` — ถอดรหัส

### รูปแบบคำสั่ง

```
python decrypt.py [Ciphertext] [-i ไฟล์] [-a ALG]
```

| ส่วน | ต้องใส่ไหม | ความหมาย |
|---|---|---|
| `Ciphertext` | ไม่ต้อง | ข้อความ Base64 ที่ได้จาก `encrypt.py` ถ้าไม่ใส่ (และไม่ใช้ `-i`) โปรแกรมจะถาม |
| `-i`, `--input` | ไม่ต้อง | อ่าน Ciphertext จากไฟล์ เช่นไฟล์ที่สร้างด้วย `encrypt.py -o` (ถ้าใส่ทั้ง `-i` และ Ciphertext จะใช้ไฟล์) |
| `-a`, `--alg`, `--algo` | ไม่ต้อง | ชื่อ Alg ที่ใช้ตอนเข้ารหัส ถ้าไม่ใส่ โปรแกรมจะให้พิมพ์ชื่อ |
| `-h`, `--help` | ไม่ต้อง | แสดงวิธีใช้ |

Key ต้องพิมพ์ตอนโปรแกรมถามเสมอเหมือน `encrypt.py` (พิมพ์ครั้งเดียว ไม่ต้องยืนยัน)

### ลำดับที่โปรแกรมถาม
1. **Ciphertext** (ถ้ายังไม่ได้ใส่ในคำสั่ง หรือใช้ `-i`)
2. **Key**
3. **Alg** (ถ้ายังไม่ได้ใส่ `-a`) พิมพ์ชื่อเดียวกับตอนเข้ารหัส

### ตัวอย่าง

ถามทุกอย่างทีละขั้น (วาง Ciphertext ที่คัดลอกมา):
```powershell
python decrypt.py
```

อ่าน Ciphertext จากไฟล์ แล้วพิมพ์ชื่อ Alg ตอนโปรแกรมถาม:
```powershell
python decrypt.py -i out.txt
```

อ่านจากไฟล์ และระบุ Alg มาเลย (ถามแค่ Key):
```powershell
python decrypt.py -i out.txt -a aes-192-ctr
```

ใส่ Ciphertext ในคำสั่งโดยตรง:
```powershell
python decrypt.py "CSWENvhLa35VvVdPOQPJvBlm..." -a aes-192-ctr
```

### ตัวอย่างหน้าจอ

```
> python decrypt.py -i out.txt
Key (รหัสผ่าน ตัวอักษรจะไม่แสดงขณะพิมพ์):
Alg (พิมพ์ชื่อ เช่น aes-256-gcm, aes-128-cbc, chacha20 หรือพิมพ์ list เพื่อดูทั้งหมด): aes-192-ctr

========== ผลการถอดรหัส ==========
Ciphertext : CSWENvhLa35VvVdPOQPJvBlmp5yn6clrX1Ztoq5x06g8...
Key        : ******** (ซ่อนไว้ 8 ตัวอักษร)
Alg        : AES-192-CTR + HMAC-SHA256
Plaintext  : สวัสดีครับ
```

พิมพ์ `list` ตอนโปรแกรมถาม Alg เพื่อดูชื่อทั้งหมดได้เหมือน `encrypt.py`

### ข้อความแจ้งข้อผิดพลาด

| ข้อความ | สาเหตุ | แก้อย่างไร |
|---|---|---|
| `Alg ไม่ตรงกับที่ใช้เข้ารหัส: ใส่ ... แต่ Ciphertext นี้เข้ารหัสด้วย ...` | พิมพ์ชื่อ Alg ไม่ตรงกับตอนเข้ารหัส | พิมพ์ชื่อ Alg ตามที่ข้อความบอก |
| `ไม่รู้จัก Alg '...' พิมพ์ list เพื่อดูชื่อทั้งหมด` | พิมพ์ชื่อ Alg ผิดตอนโปรแกรมถาม | พิมพ์ `list` แล้วพิมพ์ชื่อใหม่ |
| `argument -a/--alg/--algo: ไม่รู้จัก Alg '...' ชื่อที่ใช้ได้: ...` | ใส่ชื่อ Alg ผิดใน `-a` | รันคำสั่งใหม่ด้วยชื่อที่ถูก |
| `ถอดรหัสไม่สำเร็จ: Key ผิด หรือ Ciphertext ถูกแก้ไข` | Key ผิด หรือ Ciphertext ถูกแก้/คัดลอกมาไม่ครบ | ตรวจ Key และคัดลอก Ciphertext ใหม่ทั้งหมด |
| `ข้อมูลไม่ใช่ Base64 ที่ถูกต้อง` | Ciphertext มีตัวอักษรที่ไม่ใช่ Base64 | คัดลอก Ciphertext ใหม่ |
| `ข้อมูลสั้นเกินไป ไม่ใช่ข้อมูลที่ได้จาก encrypt.py` | Ciphertext สั้นเกินไป หรือไม่ได้มาจากโปรแกรมนี้ | ใช้ Ciphertext จาก `encrypt.py` |
| `ไม่รู้จักอัลกอริทึมหมายเลข ...` | ไบต์แรกของ Ciphertext เสีย หรือมาจากโปรแกรมอื่น | ใช้ Ciphertext จาก `encrypt.py` |
| `อ่านไฟล์ไม่ได้: ...` | ไฟล์ที่ใส่ใน `-i` ไม่มีอยู่ หรือเปิดไม่ได้ | ตรวจชื่อไฟล์และตำแหน่ง |
| `ต้องใส่ Key` | กด Enter โดยไม่พิมพ์ Key | พิมพ์ Key |

---

## โครงสร้างโค้ดใน `encrypt.py` และ `decrypt.py`

แต่ละไฟล์แบ่งเป็น 2 ส่วน:
- **ส่วนที่ 1: โค้ดเข้ารหัส / ถอดรหัส** (ฟังก์ชันเข้ารหัสจริง ทะเบียนอัลกอริทึม การแปลงชื่อ Alg)
- **ส่วนที่ 2: โปรแกรม** (ถาม Plaintext/Ciphertext, Key, Alg แล้วเรียกส่วนที่ 1)

| ส่วน | อยู่ใน | หน้าที่ |
|---|---|---|
| `derive_key()` | ทั้งสองไฟล์ | แปลง Key ที่ผู้ใช้พิมพ์เป็นกุญแจด้วย Scrypt |
| `_make_aead_encrypt()` / `_make_aead_decrypt()` | encrypt / decrypt | เข้ารหัส / ถอดรหัสโหมด AEAD (GCM, GCM-SIV, CCM, OCB3, ChaCha20) จากฟังก์ชันชุดเดียว |
| `_make_cbc_hmac_encrypt()` / `_make_cbc_hmac_decrypt()` | encrypt / decrypt | AES-CBC + HMAC ตามขนาดกุญแจ |
| `_make_ctr_hmac_encrypt()` / `_make_ctr_hmac_decrypt()` | encrypt / decrypt | AES-CTR + HMAC ตามขนาดกุญแจ |
| `_AES_MODES` | ทั้งสองไฟล์ | ตารางโหมด AES: ชื่อ คำอธิบาย และ `algo_id` ของขนาด 128 / 192 / 256 bit |
| `_build_algorithms()` | ทั้งสองไฟล์ | สร้าง `ALGORITHMS` จาก `_AES_MODES` x 3 ขนาด + ChaCha20 |
| `_EXTRA_ALIASES`, `resolve_algo_name()` | ทั้งสองไฟล์ | แปลงชื่อที่พิมพ์เป็นชื่อหลัก เช่น `aes-gcm` → `aes-256-gcm` |
| `encrypt_to_base64(text, password, algo_name)` | encrypt | เข้ารหัสข้อความ คืน Ciphertext (Base64) |
| `decrypt_from_base64(token, password, expected_algo=None)` | decrypt | ถอดรหัส Base64 ถ้าใส่ `expected_algo` จะตรวจว่า Alg ตรงกัน คืน `(plaintext, algo_name)` |
| `DecryptionError` | decrypt | error ที่เกิดเมื่อถอดรหัสไม่สำเร็จ (Key ผิด, Alg ไม่ตรง, ข้อมูลเสีย) |

### ตัวอย่างการเรียกใช้จากโค้ด Python อื่น

วางไฟล์ไว้ในโฟลเดอร์เดียวกับ `encrypt.py` และ `decrypt.py` แล้ว:

```python
from encrypt import encrypt_to_base64
from decrypt import DecryptionError, decrypt_from_base64

# เข้ารหัส
ciphertext = encrypt_to_base64("สวัสดีครับ", "my-key", "aes-128-gcm")
print(ciphertext)

# ถอดรหัส (ตรวจว่า Alg ตรงกับตอนเข้ารหัสด้วย)
try:
    plaintext, alg = decrypt_from_base64(ciphertext, "my-key", expected_algo="aes-128-gcm")
    print(plaintext, alg)   # สวัสดีครับ aes-128-gcm
except DecryptionError as e:
    print("ถอดรหัสไม่ได้:", e)
```

### แก้หรือเพิ่มอัลกอริทึม

โค้ดของแต่ละอัลกอริทึมมี 2 ชุด (ชุดเข้ารหัสใน `encrypt.py` และชุดถอดรหัสใน `decrypt.py`)
**ต้องแก้ทั้งสองไฟล์ให้ตรงกันเสมอ** ทั้ง `algo_id`, ขนาดกุญแจ, ชื่อ และค่าคงที่ (ขนาด salt, nonce, ค่า Scrypt)

- **เพิ่มโหมด AES:** เพิ่มแถวใน `_AES_MODES` ของทั้งสองไฟล์ พร้อม `algo_id` ใหม่ 3 ตัว (ของ 128 / 192 / 256 bit) ที่ไม่ซ้ำกับตัวเดิม
  - ถ้าเป็นโหมด AEAD ใช้ `_make_aead_encrypt()` / `_make_aead_decrypt()` ได้เลย ถ้าไม่ใช่ ให้เขียนฟังก์ชันแบบ `_make_ctr_hmac_encrypt()` / `_make_ctr_hmac_decrypt()`
- **เพิ่มอัลกอริทึมที่ไม่ใช่ AES:** เพิ่มใน `_build_algorithms()` ของทั้งสองไฟล์ แบบเดียวกับ `chacha20`
- **ห้ามเปลี่ยน `algo_id` ของตัวเดิม** ไม่อย่างนั้น Ciphertext เก่าจะถอดรหัสไม่ได้ (ถ้ามี id ซ้ำ โปรแกรมจะหยุดตั้งแต่ตอนเริ่ม)
- ถ้าอยากให้พิมพ์ชื่ออื่นได้ด้วย ให้เพิ่มใน `_EXTRA_ALIASES` ของทั้งสองไฟล์

---

## อัลกอริทึมที่เลือกได้

### AES (19 ตัวรวม ChaCha20)

AES มี 3 ขนาดกุญแจในทุกโหมด ชื่อที่พิมพ์คือ `aes-<ขนาด>-<โหมด>` เช่น `aes-128-gcm`, `aes-192-ccm`, `aes-256-cbc`

| โหมด | 128 bit | 192 bit | 256 bit | แบบ | จุดเด่น |
|---|---|---|---|---|---|
| GCM | `aes-128-gcm` | `aes-192-gcm` | `aes-256-gcm` | AEAD | มาตรฐานที่ใช้มากที่สุด (HTTPS/TLS, WPA3) **แนะนำ `aes-256-gcm`** |
| GCM-SIV | `aes-128-gcm-siv` | `aes-192-gcm-siv` | `aes-256-gcm-siv` | AEAD | เหมือน GCM แต่ถ้า nonce ซ้ำโดยบังเอิญ ความปลอดภัยเสียน้อยกว่ามาก |
| CCM | `aes-128-ccm` | `aes-192-ccm` | `aes-256-ccm` | AEAD | ใช้ในอุปกรณ์เล็ก เช่น Bluetooth LE, Zigbee, Wi-Fi WPA2 |
| OCB3 | `aes-128-ocb3` | `aes-192-ocb3` | `aes-256-ocb3` | AEAD | เข้ารหัสและสร้าง tag ในรอบเดียว จึงเร็วมาก |
| CBC | `aes-128-cbc` | `aes-192-cbc` | `aes-256-cbc` | + HMAC-SHA256 | แบบดั้งเดิม ใช้เมื่อต้องทำงานกับระบบเก่าที่รองรับแค่ CBC |
| CTR | `aes-128-ctr` | `aes-192-ctr` | `aes-256-ctr` | + HMAC-SHA256 | ทำงานแบบ stream ไม่ต้องเติม padding |

ตัวที่ไม่ใช่ AES: `chacha20` (ChaCha20-Poly1305, AEAD) เร็วบนอุปกรณ์ที่ไม่มีชิปช่วย AES ใช้ใน TLS 1.3 และ WireGuard

**AEAD vs + HMAC-SHA256:**
- **AEAD** (GCM, GCM-SIV, CCM, OCB3, ChaCha20) เข้ารหัสและสร้าง tag ตรวจสอบไปพร้อมกันในตัว ถ้าข้อมูลถูกแก้แม้แต่บิตเดียว การถอดรหัสจะล้มเหลว
- **CBC และ CTR** เข้ารหัสได้อย่างเดียว ตรวจไม่ได้ว่าข้อมูลถูกแก้หรือเปล่า โปรแกรมจึงเพิ่ม HMAC-SHA256 แบบ Encrypt-then-MAC (เข้ารหัสก่อน แล้วค่อยเซ็น HMAC) และตอนถอดรหัสจะตรวจ HMAC ก่อนเสมอ
  - ต้องใช้กุญแจ 2 ดอก คือกุญแจ AES กับกุญแจ HMAC (32 bytes) โปรแกรมสร้างกุญแจยาวพอสำหรับทั้งสองดอกจาก Key แล้วแบ่งออก

**ขนาดกุญแจ 128 / 192 / 256 bit:** กุญแจยาวขึ้นแปลว่าเดายากขึ้น ทุกขนาดยังปลอดภัยสำหรับงานทั่วไป
256 bit เป็นขนาดที่แนะนำ ส่วน 128 bit เร็วกว่าเล็กน้อย
AES ทุกขนาดเข้ารหัสทีละ block 16 bytes เท่ากัน ขนาดกุญแจจึงไม่ทำให้ Ciphertext ยาวขึ้น

### การพิมพ์ชื่อ Alg

พิมพ์ชื่อ Alg ได้ 2 ทาง และใช้กฎเดียวกันทั้ง `encrypt.py` และ `decrypt.py`:
- **ตอนโปรแกรมถาม:** `Alg (พิมพ์ชื่อ เช่น aes-256-gcm, aes-128-cbc, chacha20 หรือพิมพ์ list เพื่อดูทั้งหมด):`
- **ใส่มาในคำสั่ง:** ด้วย `-a`

ตอนโปรแกรมถาม พิมพ์ `list` (หรือ `?`) เพื่อดูชื่อทั้งหมดพร้อมคำอธิบาย

กฎการพิมพ์:
- **ไม่สนตัวพิมพ์เล็ก/ใหญ่ ช่องว่าง ขีด `-` และ `_`:** `AES-256-GCM`, `aes 256 gcm`, `aes256gcm` ได้ผลเหมือนกัน
- **พิมพ์ชื่อเต็มได้:** เช่น `AES-128-CBC + HMAC-SHA256`, `ChaCha20-Poly1305`
- **ไม่บอกขนาดกุญแจ = 256 bit:**

| พิมพ์ | ได้ |
|---|---|
| `aes`, `aes-256`, `aes-gcm`, `gcm` | `aes-256-gcm` |
| `aes-128` | `aes-128-gcm` |
| `aes-192` | `aes-192-gcm` |
| `aes-gcm-siv`, `gcm-siv` | `aes-256-gcm-siv` |
| `aes-ccm`, `ccm` | `aes-256-ccm` |
| `aes-ocb3`, `ocb3`, `aes-ocb`, `ocb` | `aes-256-ocb3` |
| `aes-cbc`, `cbc` | `aes-256-cbc` |
| `aes-ctr`, `ctr` | `aes-256-ctr` |
| `chacha`, `ChaCha20-Poly1305` | `chacha20` |

ถ้าพิมพ์ชื่อที่ไม่รู้จักตอนโปรแกรมถาม โปรแกรมจะบอกให้พิมพ์ `list` แล้วถามใหม่ ถ้าใส่ผิดใน `-a` โปรแกรมจะหยุดและแสดงชื่อที่ใช้ได้ทั้งหมด

## การทำงานภายใน (โดยย่อ)

**ตอนเข้ารหัส:** สุ่ม salt 16 bytes → สร้างกุญแจจาก Key + salt ด้วย Scrypt → สุ่ม nonce/IV แล้วเข้ารหัสด้วย Alg ที่เลือก → ต่อข้อมูลแล้วแปลงเป็น Base64

**ตอนถอดรหัส:** แปลง Base64 กลับเป็น bytes → เทียบ Alg ที่เลือกกับไบต์แรกของข้อมูล → สร้างกุญแจดอกเดิมจาก Key + salt เดิม → ตรวจ tag/HMAC แล้วถอดรหัส

Key ที่พิมพ์ไม่ได้ถูกใช้เข้ารหัสตรงๆ แต่ถูกแปลงเป็นกุญแจด้วย **Scrypt** ซึ่งตั้งใจให้ช้าและใช้หน่วยความจำมาก เพื่อให้การเดา Key ทีละมากๆ ทำได้ยาก

รูปแบบข้อมูล (ก่อนแปลงเป็น Base64):
```
[ algo_id 1 ][ salt 16 ][ ส่วนของแต่ละอัลกอริทึม ]

AEAD (GCM, GCM-SIV, CCM, OCB3, ChaCha20) : [ nonce 12 ][ ciphertext ][ tag 16 ]
AES-CBC + HMAC                           : [ iv 16 ][ ciphertext + padding ][ hmac 32 ]
AES-CTR + HMAC                           : [ nonce 16 ][ ciphertext ][ hmac 32 ]
```
`algo_id` ของแต่ละอัลกอริทึมเป็นเลข 1–19 ที่ตั้งไว้ใน `_AES_MODES` ของ `encrypt.py` และ `decrypt.py` (ต้องตรงกัน)
เลข 1 (`aes-256-gcm`), 2 (`chacha20`) และ 3 (`aes-256-cbc`) เป็นเลขเดิมจากเวอร์ชันก่อน Ciphertext ที่สร้างไว้ก่อนเพิ่ม AES ตัวอื่นจึงยังถอดรหัสได้
`algo_id` และ `salt` ไม่ได้เป็นความลับ แต่ถูกรวมในการตรวจ tag/HMAC ถ้าถูกแก้ การถอดรหัสจะล้มเหลว

---

## แก้ปัญหาที่พบบ่อย

| อาการ | วิธีแก้ |
|---|---|
| `ModuleNotFoundError: No module named 'cryptography'` | รัน `python -m pip install -r requirements.txt` (ใช้ `python -m pip` ให้ตรงกับ Python ที่รันโปรแกรม) |
| พิมพ์ `python` แล้วเปิด Microsoft Store | ปิดแล้วเปิดเทอร์มินัลใหม่ หรือเช็คว่าติดตั้ง Python และอยู่ใน PATH แล้ว |
| ตัวอักษรไทยแสดงเป็นตัวแปลกๆ | ใช้ Windows Terminal หรือรัน `$env:PYTHONIOENCODING = 'utf-8'` ก่อน |
| ถอดรหัสไม่ได้ ทั้งที่ Key ถูก | ตรวจว่าพิมพ์ชื่อ Alg ถูก และคัดลอก Ciphertext มาครบทุกตัว (รวม `=` ท้ายสุด) |

## หมายเหตุ

- **ถ้าลืม Key จะกู้ข้อมูลคืนไม่ได้เลย**
- Ciphertext จาก `encrypt.py` เวอร์ชันแรกสุด (ก่อนมีการเลือก Alg) ใช้กับ `decrypt.py` เวอร์ชันนี้ไม่ได้ ให้เข้ารหัสใหม่
- `out.txt` ถูกใส่ไว้ใน `.gitignore` จึงไม่ถูกเก็บใน git
