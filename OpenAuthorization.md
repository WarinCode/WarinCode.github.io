# Open Authorization (OAuth)

## คำนิยามจาก CISSP
_The OAuth 2.0 authorization framework enables a third-party application to obtain limited access to an HTTP service, either on behalf of a resource owner by orchestrating an approval interaction between the resource owner and the HTTP service, or by allowing the third-party application to obtain access on its own behalf._

## คำนิยามจาก IETF
_The OAuth 2.0 authorization framework enables a third-party
   application to obtain limited access to an HTTP service, either on
   behalf of a resource owner by orchestrating an approval interaction
   between the resource owner and the HTTP service, or by allowing the
   third-party application to obtain access on its own behalf.  This
   specification replaces and obsoletes the OAuth 1.0 protocol described
   in [RFC 5849](https://datatracker.ietf.org/doc/html/rfc5849)_

## คำแปลจาก AI

### Claude
_OAuth (Open Authorization) คือมาตรฐานเปิดสำหรับการมอบสิทธิ์ ที่ให้แอปพลิเคชันภายนอกเข้าถึงข้อมูลหรือบริการของผู้ใช้ได้ตามขอบเขตที่ผู้ใช้อนุญาต ผ่าน access token แทนการเปิดเผยรหัสผ่าน_

### Chat GPT
_OAuth คือมาตรฐานที่ช่วยให้เราสามารถอนุญาตให้แอปพลิเคชันหนึ่งเข้าถึงข้อมูลหรือบริการของอีกแอปพลิเคชันหนึ่งได้อย่างปลอดภัย โดยผู้ใช้เป็นผู้กำหนดสิทธิ์ในการเข้าถึง_

> [!TIP]
> ตัวอย่างเหล่านี้จะทำให้เห็นภาพการใช้งานจริงมากขึ้น

## ตัวอย่างในโลกความเป็นจริง
1. **แอปนัดหมายอย่าง Zoom ขอเข้าถึง Google Calendar**
ตอนเชื่อมต่อบัญชี Google จะแสดงหน้าขออนุญาตขึ้นมา บอกว่าแอปจะดูและแก้ไขปฏิทินของเรา พอผู้ใช้งานกดอนุญาต แอปจะได้ access token ที่ใช้กับปฏิทินได้อย่างเดียว ไม่ได้รหัสผ่าน และเข้า Gmail หรือ Drive ไม่ได้

2. **แพลตฟอร์มสำหรับ deploy เว็บไซต์อย่าง Vercel เชื่อมต่อบัญชีด้วย GitHub**
นักพัฒนาทำการกดปุุ่มเชื่อมต่อบัญชี GitHub แล้ว GitHub จะถามคำถามว่าอนุญาตให้เข้าถึง repository ไหนได้บ้าง จะให้ทั้งหมดหรือเลือกเฉพาะบางตัวก็ได้ จากนั้นแพลตฟอร์มจะดึงโค้ดเราไป build และ deploy ให้อัตโนมัติ โดยไม่จำเป็นต้องรู้รหัสผ่าน GitHub ของเรา


## แหล่งข้อมูลอ้างอิง
- [CISSP Glossary](https://www.isc2.org/certifications/cissp/cissp-student-glossary#o)
- [Internet Engineering Task Force (IETF), RFC6749](https://datatracker.ietf.org/doc/html/rfc6749)