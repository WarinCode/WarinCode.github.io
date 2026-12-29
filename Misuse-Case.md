# Misuse Case 

## 1. มี Actors กับ Use cases

![Shot 1: Actors and use cases](imgs/misuse-case/shot1.png)

_ภาพนี้แสดงการทำงานปกติของระบบ ยังไม่มีผู้ไม่หวังดี_

**Actors**

- **User**: คือผู้ใช้งานที่ต้องการเข้าสู่ระบบ
- **Application / Server**: คือระบบที่ตรวจสอบตัวตนของผู้ใช้

**Use cases**

- **Enter username and password**: ผู้ใช้กรอกชื่อผู้ใช้และรหัสผ่าน
- **User authentication**: ระบบตรวจสอบว่าชื่อผู้ใช้และรหัสผ่านถูกต้องหรือไม่ ถ้าถูกต้องจึงให้เข้าใช้งาน

## 2. เพิ่ม Misactors กับ Misuse cases

![Shot 2: Misactor and misuse cases](imgs/misuse-case/shot2.png)

_ภาพนี้เพิ่มผู้ไม่หวังดีและวิธีที่ใช้โจมตีระบบ เพื่อดูว่า Use case ปกติถูกนำไปใช้ในทางที่ผิดได้อย่างไร_

**Misactor**

- **Hacker / Malicious User**: คือผู้ที่ต้องการเข้าบัญชีของคนอื่นโดยไม่ได้รับอนุญาต

**Misuse cases**

- **Brute force authentication**: ลองรหัสผ่านไปเรื่อย ๆ จนกว่าจะเข้าได้ เป็นการคุกคาม (Threatens) **User authentication** โดยตรง
- **Harvest (guess) valid user accounts**: เดาว่ามีชื่อผู้ใช้ใดอยู่ในระบบจริง โดยสังเกตจากข้อความ error เช่น ถ้าระบบตอบว่า "รหัสผ่านผิด" แปลว่าชื่อผู้ใช้นั้นมีอยู่จริง
- **Dictionary attacks**: ลองรหัสผ่านจากรายการคำที่คนนิยมใช้ เช่น `123456` หรือ `password` ซึ่งเร็วกว่าการลองทุกแบบ

## 3. เพิ่ม Security use cases (ที่รับมือ Misuse cases)

![Shot 3: Security use cases](imgs/misuse-case/shot3.png)

_ภาพนี้เพิ่มสิ่งที่ระบบต้องทำเพื่อรับมือกับ Misuse cases ใน shot ที่ 2 โดยมี **Application / Server** เป็นผู้ทำงานทั้งหมด_

**Security use cases**

- **Show generic error message**: แสดงข้อความกลาง ๆ เช่น "ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง" ทำให้ผู้โจมตีไม่รู้ว่าชื่อผู้ใช้นั้นมีอยู่จริงหรือไม่ จึงช่วยลดความเสี่ยงจาก **Harvest (guess) valid user accounts**
- **Lock account after N failed login attempts**: ล็อกบัญชีเมื่อกรอกผิดครบจำนวนครั้งที่กำหนด ทำให้ลองรหัสผ่านต่อเนื่องหลาย ๆ คำไม่ได้ จึงช่วยลดความเสี่ยงจาก **Dictionary attacks**
- **Validate password minimum length and complexity**: บังคับให้ตั้งรหัสผ่านที่ยาวและซับซ้อน ทำให้มีรูปแบบที่ต้องลองมากขึ้น และไม่ใช่คำที่คนนิยมใช้ จึงช่วยลดความเสี่ยงจากทั้ง **Brute force authentication** และ **Dictionary attacks**

## รายชื่อสมาชิกในกลุ่ม Chill Guy

|  No  | Fullname              | Student ID | Github Page                                               |
| :--: | :---                  | :-------:  | :---:                                                     |
|  1   | Pannawat Ningcharoen  | 6630250231 | [Misuse Case](https://pannawat1233.github.io/Misuse-Case) |
|  2   | Phantat Suwanwatthana | 6630250281 | [Misuse Case](https://phantats.github.io/Misuse-Case)     |
|  3   | Warin Saipanya        | 6630250435 | [Misuse Case](https://warincode.github.io/Misuse-Case)    |
|  4   | Punnaphop Meerit      | 6630250591 | [Misuse Case](https://thirdbot.github.io/Misuse-Case)     |

## แหล่งอ้างอิง

- Misuse case ต้นแบบ: [Figure 2: Misuse Case representation of spoofing attack (Source: Testing Guide)](https://www.researchgate.net/figure/Figure-2-Misuse-Case-representation-of-spoofing-attack-Source-Testing-Guide_fig2_292996956)