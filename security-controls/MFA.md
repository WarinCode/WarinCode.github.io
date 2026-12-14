# Security Controls in Daily Life
## MFA (Multi-Factor Authentication)

## รูปภาพสมาชิกในกลุ่ม
![Group](../imgs/temp.jpg)

_ยังไม่ใช่รูปจริง_

## รายชื่อสมาชิกในกลุ่ม
1. [Pannawat Ningcharoen 6630250231](https://pannawat1233.github.io)
2. [Phantat Suwanwatthana 6630250281](https://phantats.github.io)
3. [Warin Saipanya 6630250435](https://warincode.github.io)
4. [Punnaphop Meerit 6630250591](https://thirdbot.github.io)

## MFA (การยืนยันตัวตนแบบหลายปัจจัย)
**MFA (Multi-Factor Authentication)** คือการยืนยันตัวตนตั้งแต่ 2 ปัจจัยขึ้นไปก่อนเข้าใช้งานระบบ โดยแต่ละปัจจัยต้องมาจากคนละกลุ่ม ได้แก่ สิ่งที่รู้ (Something you know) เช่น รหัสผ่านหรือ PIN, สิ่งที่มี (Something you have) เช่น โทรศัพท์ที่รับรหัส OTP หรือแอป Authenticator และสิ่งที่เป็น (Something you are) เช่น ลายนิ้วมือหรือใบหน้า ตัวอย่างที่เห็นบ่อยคือการใส่รหัสผ่านแล้วต้องกรอก OTP ที่ส่งมาทางโทรศัพท์อีกครั้ง

### สถานที่พบเห็น
- แอปธนาคารบนมือถือ (รหัส PIN ร่วมกับ OTP ทาง SMS หรือสแกนใบหน้า)
- บัญชี Google / Gmail (2-Step Verification)
- GitHub (Two-Factor Authentication ด้วยแอป Authenticator หรือ Passkey)
- Facebook และ Instagram เมื่อเข้าสู่ระบบจากอุปกรณ์ใหม่

### Type of Security Control 
**Technical Controls**

เหตุผล: เป็นกลไกที่ทำงานผ่านซอฟต์แวร์และระบบคอมพิวเตอร์ ระบบเป็นผู้ตรวจสอบปัจจัยยืนยันตัวตนแต่ละตัวโดยอัตโนมัติ ไม่ใช่อุปกรณ์ที่ปกป้องสถานที่ทางกายภาพ (Physical) และไม่ใช่นโยบายหรือข้อบังคับที่เป็นเอกสาร (Administrative)

### Control Function
**Preventative**

เหตุผล: MFA ทำงาน **ก่อน** ที่ผู้ไม่หวังดีจะเข้าถึงระบบได้ ถึงแม้รหัสผ่านจะรั่วไหล เช่น โดนหลอกด้วยอีเมลฟิชชิงหรือข้อมูลหลุดจากเว็บไซต์อื่น ผู้โจมตีก็ยังเข้าสู่ระบบไม่ได้ เพราะไม่มีปัจจัยที่สอง จึง **ป้องกัน (Prevent)** การเข้าถึงโดยไม่ได้รับอนุญาตตั้งแต่แรก