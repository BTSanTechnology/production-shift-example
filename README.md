# Machine heartbeat gaps during a production shift

ตัวอย่าง Python สำหรับแยกเวลาเครื่องเดิน เครื่องหยุด และช่วงที่ไม่ทราบสถานะจากข้อมูลจำลองของเครื่องจักรหนึ่งเครื่อง ใช้อ่านไฟล์ CSV ในเครื่องเท่านั้น

## ทำไมต้องแยกช่วงที่สัญญาณหาย

หากเครื่องส่งสถานะ RUN ต่อเนื่องแล้วหยุดส่งข้อมูล เรารู้แค่ว่าสถานะล่าสุดคือ RUN เมื่อเกินเวลาที่กำหนด ให้บันทึกเป็น UNKNOWN จนกว่าจะได้รับสถานะใหม่ การนับช่วงนี้เป็นเวลาหยุดอาจทำให้ทีมวิเคราะห์สาเหตุผิดจุด

## ทดลองด้วย Python 3.11 ขึ้นไป

```sh
python3 shift.py samples.csv --start 2026-01-01T08:00:00+07:00 --end 2026-01-01T08:04:00+07:00 --timeout 30
python3 -m unittest -v
```

ข้อมูลตัวอย่างยาว 240 วินาที เมื่อกำหนดอายุสัญญาณ 30 วินาที จะได้ RUN 80 วินาที STOP 50 วินาที และ UNKNOWN 110 วินาที รวมกันครบ 240 วินาที

- ใช้ข้อมูลที่ส่งเป็นระยะ พร้อมเขตเวลาและเรียงเวลาก่อนหลัง ห้ามมีเวลาซ้ำ
- ช่วงคำนวณรวมเวลาเริ่มและตัดเวลาสิ้นสุดออก สัญญาณก่อนเริ่มกะยังใช้ได้จนหมดอายุ
- เลือกอายุสัญญาณให้สัมพันธ์กับรอบส่งและความหน่วงของระบบ หากบันทึกเฉพาะตอนเปลี่ยนสถานะ ต้องมีข้อมูลยืนยันการเชื่อมต่อเพิ่ม
- ตัวอย่างนี้ไม่เชื่อมต่อ PLC และไม่ส่งคำสั่งไปยังเครื่องจักร

This offline example separates confirmed runtime, confirmed stops and missing telemetry. It uses synthetic periodic heartbeats from one machine. The timeout is a teaching parameter. This is not an OEE calculation.

[BT San Technology · ระบบติดตามการผลิตและ SCADA](https://www.btsantech.com/th/factory/production-monitoring?utm_source=github&utm_medium=referral&utm_campaign=shift_example)
