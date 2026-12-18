#!/usr/bin/env python3
"""Python runner and input validator for aia-google-sheets-appscript-erp."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
