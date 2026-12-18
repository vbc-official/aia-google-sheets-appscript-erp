#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
  "id": "471",
  "slug": "aia-google-sheets-appscript-erp",
  "title": "Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME",
  "description": "Thiết kế hệ thống quản trị dữ liệu gọn nhẹ cho doanh nghiệp vừa và nhỏ (SME) trên Google Sheets kết hợp Google Apps Script: phân quyền vùng dữ liệu, chống trùng ghi đồng thời bằng LockService, tối ưu đọc/ghi theo mảng (Batch I/O) và tích hợp Webhook/Email tự động.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Cấu trúc các file Sheets hiện tại",
      "detail": "Danh sách các sheet, số lượng dòng trung bình/tháng, công thức nặng đang dùng (IMPORTRANGE, QUERY)."
    },
    {
      "field": "Danh sách tác vụ cần tự động hóa",
      "detail": "Ví dụ: tự sinh mã chứng từ, khóa dòng sau khi duyệt, gửi thông báo Zalo/Telegram/Email khi đổi trạng thái."
    },
    {
      "field": "Phân quyền người dùng",
      "detail": "Ai được nhập, ai được duyệt, ai chỉ được xem báo cáo."
    },
    {
      "field": "Tài khoản Google (Cá nhân hay Google Workspace)",
      "detail": "Xác định hạn mức gửi email (100 vs 1,500 email/ngày) và giới hạn thời gian chạy trigger."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Tái cấu trúc 3 lớp (Input - Master - Report) và giảm công thức nặng",
      "actions": [
        "Tách dữ liệu thô dạng bảng phẳng (1 dòng = 1 bản ghi, không gộp ô) khỏi các sheet báo cáo tổng hợp.",
        "Thay thế các chuỗi công thức `IMPORTRANGE` lồng nhau hoặc `VLOOKUP` cả cột (A:Z) bằng vùng dữ liệu giới hạn hoặc đồng bộ định kỳ qua Apps Script."
      ]
    },
    {
      "stepTitle": "Viết Apps Script theo chuẩn Batch I/O và LockService",
      "actions": [
        "Đọc toàn bộ vùng dữ liệu vào bộ nhớ bằng `range.getValues()`, xử lý logic trên mảng JavaScript rồi ghi ra 1 lần duy nhất bằng `setValues()`.",
        "Bọc các hàm ghi dữ liệu hoặc sinh mã tăng dần trong `LockService.getScriptLock().waitLock(10000)` để tránh 2 nhân viên bấm cùng lúc bị trùng mã."
      ]
    },
    {
      "stepTitle": "Cài đặt Trigger thông minh và xử lý giới hạn 6 phút",
      "actions": [
        "Phân biệt Simple Trigger (`onEdit` bị hạn chế quyền gọi API ngoài) với Installable Trigger (`onEdit`/`Time-driven` có quyền gửi Email/Webhook).",
        "Nếu xử lý lô lớn có nguy cơ vượt 5 phút, lưu tiến độ vào `PropertiesService` và tự động lên lịch chạy tiếp phần còn lại."
      ]
    },
    {
      "stepTitle": "Bảo vệ dữ liệu, phân quyền vùng và Audit Log",
      "actions": [
        "Khóa các cột công thức, cột mã tự sinh và các dòng đã chuyển trạng thái 'Đã duyệt/Chốt sổ' bằng `Protection`.",
        "Ghi lại lịch sử thay đổi các trường nhạy cảm (ai sửa giá, sửa lúc mấy giờ, giá trị cũ -> mới) vào một sheet ẩn `Audit_Log`."
      ]
    },
    {
      "stepTitle": "Sao lưu định kỳ và hướng dẫn bàn giao",
      "actions": [
        "Thiết lập script tự động sao lưu bản copy file Sheets sang thư mục Backup theo tuần/tháng.",
        "Viết tài liệu hướng dẫn xử lý khi thêm cột mới (tránh làm lệch chỉ số cột trong code bằng cách đọc theo tên tiêu đề cột)."
      ]
    }
  ],
  "rules": [
    "Quy tắc hiệu năng 100x: Cấm gọi `getValue()`/`setValue()` bên trong vòng lặp `for`; luôn dùng `getValues()`/`setValues()` theo lô.",
    "Quy tắc chống gãy code khi chèn cột: Tham chiếu cột theo `headerMap[columnName]` đọc từ dòng tiêu đề thay vì gán cứng số thứ tự cột (ví dụ `row[4]`).",
    "Giới hạn an toàn Google Apps Script: Thời gian thực thi tối đa 6 phút/lần; thiết kế mỗi batch xử lý dưới 4 phút để an toàn."
  ],
  "pitfalls": [
    "Dùng hàng chục hàm `IMPORTRANGE` và `ARRAYFORMULA` trên file 50.000 dòng khiến file quay vòng tròn 2-3 phút mỗi lần mở.",
    "Quên `LockService` khi sinh mã đơn hàng tự tăng dẫn đến 2 nhân viên tạo ra 2 đơn trùng mã nhau.",
    "Gán cứng chỉ số cột trong script khiến chỉ cần nhân viên chèn thêm 1 cột ghi chú là toàn bộ dữ liệu bị ghi lệch cột."
  ],
  "checklist": [
    "Cấu trúc Google Sheets 3 lớp chuẩn hóa (không merged cells ở bảng dữ liệu).",
    "Mã nguồn Google Apps Script sử dụng Batch I/O, `LockService` và `headerMap` động.",
    "Cơ chế khóa vùng dữ liệu đã duyệt và ghi `Audit_Log` tự động.",
    "Lịch sao lưu định kỳ và tài liệu hướng dẫn bảo trì khi cần mở rộng."
  ]
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
