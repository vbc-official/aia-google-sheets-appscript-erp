# Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Kho độc lập:** `vbc-official/aia-google-sheets-appscript-erp` | **Giấy phép:** MIT

Thiết kế hệ thống quản trị dữ liệu gọn nhẹ cho doanh nghiệp vừa và nhỏ (SME) trên Google Sheets kết hợp Google Apps Script: phân quyền vùng dữ liệu, chống trùng ghi đồng thời bằng LockService, tối ưu đọc/ghi theo mảng (Batch I/O) và tích hợp Webhook/Email tự động.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Doanh nghiệp SME đang vận hành đơn hàng, kho, công nợ trên Google Sheets nhưng file ngày càng chậm, hay bị nhân viên lỡ tay xóa công thức hoặc sửa nhầm dữ liệu cũ.
- Cần tự động hóa các tác vụ ngay trong Google Sheets như gửi email xác nhận, tạo mã đơn hàng duy nhất, đồng bộ dữ liệu giữa các file theo chi nhánh mà chưa cần đầu tư ERP đắt tiền.
- Script Apps Script hiện tại thường bị lỗi timeout 6 phút hoặc ghi đè dữ liệu khi nhiều nhân viên bấm nút chạy cùng một lúc.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `aia-google-sheets-appscript-erp` để thực hiện: Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Chuẩn kỹ thuật Google Apps Script hiệu năng cao: đọc/ghi mảng 2 chiều một lần (`getValues`/`setValues`) thay vì gọi API từng ô trong vòng lặp.
- Kiểm soát đồng thời (Concurrency Control) bằng `LockService` và tuân thủ hạn mức Google Workspace Quotas (6 phút/lần chạy, giới hạn gửi email/ngày).
- Nguyên tắc thiết kế bảng dữ liệu chuẩn trên Sheets: tách riêng Sheet Nhập liệu (Raw/Input), Sheet Danh mục (Master) và Sheet Báo cáo (Report/Dashboard).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Cấu trúc các file Sheets hiện tại** | Danh sách các sheet, số lượng dòng trung bình/tháng, công thức nặng đang dùng (IMPORTRANGE, QUERY). |
| **Danh sách tác vụ cần tự động hóa** | Ví dụ: tự sinh mã chứng từ, khóa dòng sau khi duyệt, gửi thông báo Zalo/Telegram/Email khi đổi trạng thái. |
| **Phân quyền người dùng** | Ai được nhập, ai được duyệt, ai chỉ được xem báo cáo. |
| **Tài khoản Google (Cá nhân hay Google Workspace)** | Xác định hạn mức gửi email (100 vs 1,500 email/ngày) và giới hạn thời gian chạy trigger. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Cấu trúc các file Sheets hiện tại": "<Danh sách các sheet, số lượng dòng trung bình/th>",
  "Danh sách tác vụ cần tự động hóa": "<Ví dụ: tự sinh mã chứng từ, khóa dòng sau khi du>",
  "Phân quyền người dùng": "<Ai được nhập, ai được duyệt, ai chỉ được xem báo>",
  "Tài khoản Google (Cá nhân hay Google Workspace)": "<Xác định hạn mức gửi email (100 vs 1,500 email/n>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Tái cấu trúc 3 lớp (Input - Master - Report) và giảm công thức nặng
  - Tách dữ liệu thô dạng bảng phẳng (1 dòng = 1 bản ghi, không gộp ô) khỏi các sheet báo cáo tổng hợp.
  - Thay thế các chuỗi công thức `IMPORTRANGE` lồng nhau hoặc `VLOOKUP` cả cột (A:Z) bằng vùng dữ liệu giới hạn hoặc đồng bộ định kỳ qua Apps Script.

### Bước 2: Viết Apps Script theo chuẩn Batch I/O và LockService
  - Đọc toàn bộ vùng dữ liệu vào bộ nhớ bằng `range.getValues()`, xử lý logic trên mảng JavaScript rồi ghi ra 1 lần duy nhất bằng `setValues()`.
  - Bọc các hàm ghi dữ liệu hoặc sinh mã tăng dần trong `LockService.getScriptLock().waitLock(10000)` để tránh 2 nhân viên bấm cùng lúc bị trùng mã.

### Bước 3: Cài đặt Trigger thông minh và xử lý giới hạn 6 phút
  - Phân biệt Simple Trigger (`onEdit` bị hạn chế quyền gọi API ngoài) với Installable Trigger (`onEdit`/`Time-driven` có quyền gửi Email/Webhook).
  - Nếu xử lý lô lớn có nguy cơ vượt 5 phút, lưu tiến độ vào `PropertiesService` và tự động lên lịch chạy tiếp phần còn lại.

### Bước 4: Bảo vệ dữ liệu, phân quyền vùng và Audit Log
  - Khóa các cột công thức, cột mã tự sinh và các dòng đã chuyển trạng thái 'Đã duyệt/Chốt sổ' bằng `Protection`.
  - Ghi lại lịch sử thay đổi các trường nhạy cảm (ai sửa giá, sửa lúc mấy giờ, giá trị cũ -> mới) vào một sheet ẩn `Audit_Log`.

### Bước 5: Sao lưu định kỳ và hướng dẫn bàn giao
  - Thiết lập script tự động sao lưu bản copy file Sheets sang thư mục Backup theo tuần/tháng.
  - Viết tài liệu hướng dẫn xử lý khi thêm cột mới (tránh làm lệch chỉ số cột trong code bằng cách đọc theo tên tiêu đề cột).

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Quy tắc hiệu năng 100x: Cấm gọi `getValue()`/`setValue()` bên trong vòng lặp `for`; luôn dùng `getValues()`/`setValues()` theo lô.
- Quy tắc chống gãy code khi chèn cột: Tham chiếu cột theo `headerMap[columnName]` đọc từ dòng tiêu đề thay vì gán cứng số thứ tự cột (ví dụ `row[4]`).
- Giới hạn an toàn Google Apps Script: Thời gian thực thi tối đa 6 phút/lần; thiết kế mỗi batch xử lý dưới 4 phút để an toàn.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Dùng hàng chục hàm `IMPORTRANGE` và `ARRAYFORMULA` trên file 50.000 dòng khiến file quay vòng tròn 2-3 phút mỗi lần mở.
- [!] Quên `LockService` khi sinh mã đơn hàng tự tăng dẫn đến 2 nhân viên tạo ra 2 đơn trùng mã nhau.
- [!] Gán cứng chỉ số cột trong script khiến chỉ cần nhân viên chèn thêm 1 cột ghi chú là toàn bộ dữ liệu bị ghi lệch cột.

### Checklist đầu ra bắt buộc
- [ ] Cấu trúc Google Sheets 3 lớp chuẩn hóa (không merged cells ở bảng dữ liệu).
- [ ] Mã nguồn Google Apps Script sử dụng Batch I/O, `LockService` và `headerMap` động.
- [ ] Cơ chế khóa vùng dữ liệu đã duyệt và ghi `Audit_Log` tự động.
- [ ] Lịch sao lưu định kỳ và tài liệu hướng dẫn bảo trì khi cần mở rộng.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/aia-google-sheets-appscript-erp.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\aia-google-sheets-appscript-erp` (Windows) hoặc `~/.gemini/config/plugins/aia-google-sheets-appscript-erp` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/aia-google-sheets-appscript-erp/` vào `.agents/skills/aia-google-sheets-appscript-erp` hoặc `.claude/skills/aia-google-sheets-appscript-erp`.

### Cấu trúc tệp trong Repository
```text
aia-google-sheets-appscript-erp/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/aia-google-sheets-appscript-erp/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
