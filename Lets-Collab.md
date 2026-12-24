# Let's Collab

## Infrastructure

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
| pannawat     | **Windows Terminal (Windows PowerShell)** | `158.108.228.70` |
| phantat      | **Git Bash** | `158.108.229.217` |
| warin        | **Google Cloud (Cloud Shell)** | `35.187.237.58` |
| punnaphop    | **PuTTY** | `158.108.229.128` |
| root         | **Microsoft Azure (Cloud Shell)** | `135.171.36.90` |

## คำสั่งที่ใช้
```bash
# สร้างผู้ใช้งานและตั้งรหัสผ่าน
useradd -m -c "<fullname>" <username>
passwd <username>

# เชื่อมต่อเครื่อง VM ปลายทาง
ssh <username>@20.2.221.135

# แสดงชื่อผู้ใช้งานที่ทำการ shell อยู่ในปัจจุบัน
whoami

# แสดงชื่อผู้ใช้งานที่เข้ามาเชื่อมต่อทั้งหมด
who
```

## user ที่สร้างขึ้นมาเอง
![Create User](imgs/lets-collab/create-user.png)

## ssh มาอยู่ร่วมกัน
![Who](imgs/lets-collab/who.png)

## ssh มาจากต่างแอป/ระบบ

### 1. [pannawat](https://pannawat1233.github.io) ทำการ ssh จาก **`Windows Terminal (Windows PowerShell)`** 
![ssh1](imgs/lets-collab/ssh1.png)

### 2. [phantat](https://phantats.github.io) ทำการ ssh จาก **`Git Bash`**
![ssh2](imgs/lets-collab/ssh2.png)

### 3. [warin](https://warincode.github.io) ทำการ ssh จาก **`Google Cloud (Cloud Shell)`**
![ssh3](imgs/lets-collab/ssh3.png)

### 4. [punnaphop](https://thirdbot.github.io) ทำการ ssh จาก **`PuTTY`** 
![ssh4](imgs/lets-collab/ssh4.png)

## รายชื่อสมาชิกในกลุ่ม Chill Guy

| No | Fullname | Student ID | Github Page |
|:--:| :---     | :-------:  | :---:        |
| 1  | Pannawat Ningcharoen | 6630250231 | [Let's Collab](https://pannawat1233.github.io/Lets-Collab) |
| 2  | Phantat Suwanwatthana | 6630250281 | [Let's Collab](https://phantats.github.io/Lets-Collab) |
| 3  | Warin Saipanya | 6630250435 | [Let's Collab](https://warincode.github.io/Lets-Collab) |
| 4  | Punnaphop Meerit | 6630250591 | [Let's Collab](https://thirdbot.github.io/Lets-Collab) |