#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="471"
SKILL_SLUG="aia-google-sheets-appscript-erp"
REPO_URL="https://github.com/vbc-official/aia-google-sheets-appscript-erp.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Cấu trúc các file Sheets hiện tại" "Danh sách các sheet, số lượng dòng trung bình/tháng, công thức nặng đang dùng (IMPORTRANGE, QUERY)."
  printf '  - %s: %s\n' "Danh sách tác vụ cần tự động hóa" "Ví dụ: tự sinh mã chứng từ, khóa dòng sau khi duyệt, gửi thông báo Zalo/Telegram/Email khi đổi trạng thái."
  printf '  - %s: %s\n' "Phân quyền người dùng" "Ai được nhập, ai được duyệt, ai chỉ được xem báo cáo."
  printf '  - %s: %s\n' "Tài khoản Google (Cá nhân hay Google Workspace)" "Xác định hạn mức gửi email (100 vs 1,500 email/ngày) và giới hạn thời gian chạy trigger."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Cấu trúc Google Sheets 3 lớp chuẩn hóa (không merged cells ở bảng dữ liệu)."
  printf '%s\n' "2. [ ] Mã nguồn Google Apps Script sử dụng Batch I/O, `LockService` và `headerMap` động."
  printf '%s\n' "3. [ ] Cơ chế khóa vùng dữ liệu đã duyệt và ghi `Audit_Log` tự động."
  printf '%s\n' "4. [ ] Lịch sao lưu định kỳ và tài liệu hướng dẫn bảo trì khi cần mở rộng."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
