# Let's Collab

## infrastructure

| Properties | Value  |
| :--- | :-- |
| Cloud Provider | **Microsoft Azure** |
| OS   | **Ubuntu 24.04 LTS** |
| Public IP | `20.2.221.135` |
| VM Name | vm-ubuntu |
| VM Port | 22 |
| VM architecture | x64 |
| Location | East Asia (Zone 1) |
| Size | Standard B2ats v2 (2 vcpus, 1 GiB memory) |
| Source Image | ubuntu-24_04-lts |

## ผู้ใช้งานในระบบ

|   Username   | App / System |  IP   |
|    :---:     |   :---:      | :---: |
| pannawat     | **Docker Container** | `49.237.34.25` |
| phantat      | **Git Bash** | `20.2.64.146` |
| warin        | **Google Cloud Console** | `34.124.128.170` |
| punnaphop    | **Windows Terminal** | `20.2.65.217` |
| azure (root) | **Cloud Shell** | `135.171.36.90` |

## คำสั่งที่ใช้
```bash
# สร้างผู้ใช้งานและตั้งรหัสผ่าน
useradd -m -c "<fullname>" <username>
passwd <username>

# เชื่อมต่อเครื่อง VM ปลายทาง
ssh <username>@20.2.221.135

# แสดงผู้ใช้งานที่เข้ามาเชื่อมต่อทั้งหมด
who
```

## ssh มาอยู่ร่วมกัน
![Who](imgs/lets-collab/who.png)

## ssh มาจากต่างแอป/ระบบ

### 1. [warin](https://warincode.github.io) ทำการ ssh จาก **`Google Cloud (Google Cloud Console)`**
![ssh1](imgs/lets-collab/ssh1.png)

### 2. [phantat](https://phantats.github.io) ทำการ ssh จาก **`Git Bash`**
![ssh2](imgs/lets-collab/ssh2.png)

### 3. [punnaphop](https://thirdbot.github.io) ทำการ ssh จาก **`Windows Terminal (Windows PowerShell)`** 
![ssh3](imgs/lets-collab/ssh3.png)

### 4. [pannawat](https://pannawat1233.github.io) ทำการ ssh จาก **`Docker (รันใน Container ด้วย Image debian:trixie)`** 
![ssh4](imgs/lets-collab/ssh4.png)

## user ที่สร้างขึ้นมาเอง
![Create User](imgs/lets-collab/create-user.png)

## รายชื่อสมาชิกในกลุ่ม Chill Guy

| No | Fullname | Student ID | Github Page |
|:-- | :---     | :-------:  | :---        |
| 1  | Pannawat Ningcharoen | 6630250231 | [pannawat1233.github.io](https://pannawat1233.github.io/Lets-Collab) |
| 2  | Phantat Suwanwatthana | 6630250281 | [phantats.github.io](https://phantats.github.io/Lets-Collab) |
| 3  | Warin Saipanya | 6630250435 | [warincode.github.io](https://warincode.github.io/Lets-Collab) |
| 4  | Punnaphop Meerit | 6630250591 | [thirdbot.github.io](https://thirdbot.github.io/Lets-Collab) |