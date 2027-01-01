# Public Key Encryption (RSA)

โปรแกรม Python สำหรับ **เข้ารหัสแบบ Asymmetric** และ **ลายเซ็นดิจิทัล (Digital Signature)** ด้วย RSA
ใช้กุญแจ 2 ดอกที่เป็นคู่กัน: **Public Key** (แจกให้ใครก็ได้) และ **Private Key** (เก็บเป็นความลับ)

```
generate_keys.py :  สร้างคู่กุญแจ                 ->  public_key.pem + private_key.pem
encrypt.py       :  ข้อมูล    + Public Key        ->  ไฟล์ .enc
decrypt.py       :  ไฟล์ .enc + Private Key       ->  ข้อมูลเดิม
sign.py          :  ข้อมูล    + Private Key       ->  ไฟล์ลายเซ็น .sig
verify.py        :  ข้อมูล    + .sig + Public Key ->  ถูกต้อง / ไม่ถูกต้อง
```

## เริ่มใช้งานเร็วๆ

```powershell
python -m pip install -r requirements.txt
```
```powershell
python generate_keys.py
```
```powershell
python encrypt.py -m "สวัสดีครับ" -o message.enc
```
```powershell
python decrypt.py -i message.enc
```

---

## คำที่ใช้ในโปรแกรม

| คำ | ความหมาย |
|---|---|
| **Public Key** | กุญแจสาธารณะ แจกให้คนอื่นได้ ใช้ **เข้ารหัส** ข้อมูลที่จะส่งมาหาเรา และใช้ **ตรวจลายเซ็น** ของเรา |
| **Private Key** | กุญแจส่วนตัว ต้องเก็บเป็นความลับ ใช้ **ถอดรหัส** และ **เซ็น** ข้อมูล |
| **Key Pair** | คู่กุญแจ Public + Private ที่สร้างมาด้วยกัน ใช้ข้ามคู่ไม่ได้ |
| **Ciphertext** | ข้อมูลที่เข้ารหัสแล้ว เก็บเป็นไฟล์ไบนารี `.enc` |
| **Signature** | ลายเซ็นดิจิทัล เก็บเป็นไฟล์ไบนารี `.sig` |

ทิศทางการใช้กุญแจของ 2 งานนี้ **กลับกัน**:

| งาน | ผู้ส่งใช้ | ผู้รับใช้ | ได้อะไร |
|---|---|---|---|
| เข้ารหัส | Public Key **ของผู้รับ** | Private Key ของตัวเอง | ความลับ: มีแต่ผู้รับที่อ่านได้ |
| ลายเซ็น | Private Key **ของผู้ส่ง** | Public Key ของผู้ส่ง | ยืนยันตัวตนผู้ส่ง และรู้ว่าข้อมูลไม่ถูกแก้ |

## ไฟล์ในโปรเจค

| ไฟล์ | ใช้ทำอะไร | ต้องมีไฟล์อื่นด้วยไหม |
|---|---|---|
| [`generate_keys.py`](generate_keys.py) | สร้างคู่กุญแจ RSA (2048 / 3072 / 4096 bit) | ไม่ต้อง |
| [`encrypt.py`](encrypt.py) | เข้ารหัสข้อความหรือไฟล์ด้วย Public Key | ไม่ต้อง |
| [`decrypt.py`](decrypt.py) | ถอดรหัสไฟล์ `.enc` ด้วย Private Key | ไม่ต้อง |
| [`sign.py`](sign.py) | สร้างลายเซ็นด้วย Private Key | ต้องมี `decrypt.py` อยู่โฟลเดอร์เดียวกัน (ใช้ `load_private_key`) |
| [`verify.py`](verify.py) | ตรวจลายเซ็นด้วย Public Key | ต้องมี `encrypt.py` อยู่โฟลเดอร์เดียวกัน (ใช้ `load_public_key`) |
| [`requirements.txt`](requirements.txt) | รายชื่อ package ที่ต้องติดตั้ง (`cryptography`) | ใช้กับ `pip install -r` |

ไฟล์ที่โปรแกรมสร้างขึ้น (`*.pem`, `*.enc`, `*.sig`) ถูกใส่ไว้ใน `.gitignore` จึงไม่ถูกเก็บใน git

---

## การติดตั้ง

ต้องมี Python 3.10 ขึ้นไป แล้วติดตั้ง package:

```powershell
python -m pip install -r requirements.txt
```

ใช้ `python -m pip` แทน `pip` เฉยๆ เพื่อให้ package ถูกติดตั้งลงใน Python ตัวเดียวกับที่คำสั่ง `python` เปิด

---

## `generate_keys.py` — สร้างคู่กุญแจ

```
python generate_keys.py [--bits {2048,3072,4096}] [--out-dir โฟลเดอร์] [--password]
```

| ส่วน | ค่าเริ่มต้น | ความหมาย |
|---|---|---|
| `--bits` | `2048` | ขนาดกุญแจ ยิ่งใหญ่ยิ่งปลอดภัย แต่สร้างและทำงานช้ากว่า |
| `--out-dir` | `.` | โฟลเดอร์ที่จะบันทึก `public_key.pem` และ `private_key.pem` |
| `--password` | ปิด | ล็อกไฟล์ Private Key ด้วยรหัสผ่าน (โปรแกรมจะถามรหัส 2 ครั้ง) |

```powershell
python generate_keys.py --bits 4096 --out-dir keys --password
```

ถ้า Private Key ถูกล็อกด้วยรหัสผ่าน `decrypt.py` และ `sign.py` จะถามรหัสผ่านตอนเปิดกุญแจ
**ระวัง:** รันซ้ำในโฟลเดอร์เดิมจะเขียนทับกุญแจเก่า ไฟล์ที่เข้ารหัสด้วยกุญแจเก่าจะถอดไม่ได้อีก

## `encrypt.py` — เข้ารหัส

```
python encrypt.py (-m ข้อความ | -i ไฟล์) [-o ไฟล์ผลลัพธ์] [-k public_key.pem]
```

| ส่วน | ความหมาย |
|---|---|
| `-m`, `--message` | ข้อความที่จะเข้ารหัส (ใส่ `-m` หรือ `-i` อย่างใดอย่างหนึ่ง) |
| `-i`, `--input` | ไฟล์ที่จะเข้ารหัส ไฟล์อะไรก็ได้ ขนาดเท่าไหร่ก็ได้ |
| `-o`, `--output` | ไฟล์ผลลัพธ์ ค่าเริ่มต้น `message.enc` หรือ `<ชื่อไฟล์>.enc` |
| `-k`, `--key` | ไฟล์ Public Key ค่าเริ่มต้น `public_key.pem` |

```powershell
python encrypt.py -i secret.pdf -o secret.pdf.enc
```

## `decrypt.py` — ถอดรหัส

```
python decrypt.py -i ไฟล์.enc [-o ไฟล์ผลลัพธ์] [-k private_key.pem]
```

| ส่วน | ความหมาย |
|---|---|
| `-i`, `--input` | ไฟล์ `.enc` ที่จะถอดรหัส (ต้องใส่) |
| `-o`, `--output` | บันทึกผลลงไฟล์ ถ้าไม่ใส่จะแสดงเป็นข้อความบนจอ (ใช้ได้เฉพาะข้อความ UTF-8) |
| `-k`, `--key` | ไฟล์ Private Key ค่าเริ่มต้น `private_key.pem` |

```powershell
python decrypt.py -i secret.pdf.enc -o secret.pdf
```

## `sign.py` — สร้างลายเซ็น

```
python sign.py (-m ข้อความ | -i ไฟล์) [-o ไฟล์.sig] [-k private_key.pem]
```

```powershell
python sign.py -m "โอนเงิน 500 บาท" -o message.sig
```

ส่ง **ข้อมูลต้นฉบับ + ไฟล์ `.sig` + Public Key** ให้ผู้รับ เพื่อให้ตรวจด้วย `verify.py`
ลายเซ็นไม่ได้ซ่อนข้อมูล ถ้าต้องการทั้งความลับและการยืนยันตัวตน ให้เซ็นก่อนแล้วค่อยเข้ารหัส

## `verify.py` — ตรวจลายเซ็น

```
python verify.py (-m ข้อความ | -i ไฟล์) [-s ไฟล์.sig] [-k public_key.pem]
```

```powershell
python verify.py -m "โอนเงิน 500 บาท" -s message.sig
```

ผลลัพธ์จะเป็นอย่างใดอย่างหนึ่ง:
- `ลายเซ็นถูกต้อง: ข้อมูลมาจากเจ้าของกุญแจจริง และไม่ถูกแก้ไข`
- `ลายเซ็นไม่ถูกต้อง: ข้อมูลถูกแก้ไข หรือไม่ได้เซ็นด้วยกุญแจคู่นี้` (โปรแกรมจบด้วย exit code 1)

ลองเปลี่ยนข้อความแค่ตัวเดียว เช่น `"โอนเงิน 900 บาท"` แล้วรัน `verify.py` อีกครั้ง จะเห็นว่าลายเซ็นไม่ผ่าน

---

## ตัวอย่าง: ส่งข้อความลับระหว่าง 2 คน

1. **ผู้รับ** รัน `python generate_keys.py` แล้วส่ง `public_key.pem` ให้ผู้ส่ง (เก็บ `private_key.pem` ไว้เอง)
2. **ผู้ส่ง** รัน `python encrypt.py -m "ข้อความลับ" -k public_key.pem` แล้วส่ง `message.enc` กลับไป
3. **ผู้รับ** รัน `python decrypt.py -i message.enc` ก็อ่านข้อความได้

ระหว่างทางใครได้ `public_key.pem` หรือ `message.enc` ไปก็ถอดรหัสไม่ได้ เพราะไม่มี Private Key

---

## การทำงานภายใน (โดยย่อ)

**เข้ารหัส (Hybrid Encryption):** RSA ล้วนๆ เข้ารหัสได้แค่ข้อมูลสั้นๆ (กุญแจ 2048 bit ได้ประมาณ 190 bytes) โปรแกรมจึงทำ 2 ชั้น
1. สุ่มกุญแจ **AES-256** ใหม่ทุกครั้ง แล้วเข้ารหัสข้อมูลจริงด้วย **AES-GCM**
2. เข้ารหัสกุญแจ AES นั้นด้วย RSA Public Key แบบ **RSA-OAEP + SHA-256**

ตอนถอดรหัสทำย้อนกลับ: ใช้ Private Key ถอดกุญแจ AES ออกมาก่อน แล้วใช้กุญแจนั้นถอดข้อมูล
AES-GCM ตรวจ tag ไปด้วย ถ้าไฟล์ถูกแก้แม้แต่บิตเดียว การถอดรหัสจะล้มเหลว

รูปแบบไฟล์ `.enc`:
```
[ "RSA1" 4 ][ ความยาว encrypted key 2 ][ encrypted AES key ][ nonce 12 ][ ciphertext + tag 16 ]
```

**ลายเซ็น:** หา Hash ของข้อมูลด้วย **SHA-256** แล้วเซ็นด้วย Private Key แบบ **RSA-PSS**
ไฟล์ `.sig` มีขนาดเท่ากับขนาดกุญแจ (2048 bit = 256 bytes)

---

## แก้ปัญหาที่พบบ่อย

| อาการ | วิธีแก้ |
|---|---|
| `ModuleNotFoundError: No module named 'cryptography'` | รัน `python -m pip install -r requirements.txt` |
| `ไม่พบไฟล์ public key` / `ไม่พบไฟล์ private key` | รัน `generate_keys.py` ก่อน หรือระบุตำแหน่งกุญแจด้วย `-k` |
| `ถอดรหัสไม่สำเร็จ: กุญแจไม่ตรงคู่ หรือข้อมูลถูกแก้ไข` | ใช้ Private Key ที่คู่กับ Public Key ตอนเข้ารหัส และตรวจว่าไฟล์ `.enc` ไม่เสีย |
| `ข้อมูลเป็นไฟล์ไบนารี กรุณาใช้ -o` | ไฟล์ที่ถอดออกมาไม่ใช่ข้อความ ให้ใส่ `-o ชื่อไฟล์` เพื่อบันทึก |
| `ModuleNotFoundError: No module named 'decrypt'` (หรือ `encrypt`) | `sign.py` / `verify.py` ต้องอยู่โฟลเดอร์เดียวกับ `decrypt.py` / `encrypt.py` |
| ตัวอักษรไทยแสดงเป็นตัวแปลกๆ | ใช้ Windows Terminal หรือรัน `$env:PYTHONIOENCODING = 'utf-8'` ก่อน |

## หมายเหตุ

- **ห้ามแชร์หรือ commit `private_key.pem`** ใครได้ไฟล์นี้ไปจะถอดรหัสและปลอมลายเซ็นของเราได้
- **ถ้าทำ Private Key หาย จะถอดรหัสไฟล์ `.enc` ที่มีอยู่ไม่ได้อีกเลย**
- ถ้าตั้งรหัสผ่านให้ Private Key แล้วลืมรหัส ก็ใช้กุญแจนั้นไม่ได้เช่นกัน
