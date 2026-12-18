<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-google-sheets-appscript-erp.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-google-sheets-appscript-erp'
)

$ErrorActionPreference = 'Stop'
$SkillId = '471'
$SkillSlug = 'aia-google-sheets-appscript-erp'
$RepoUrl = 'https://github.com/vbc-official/aia-google-sheets-appscript-erp.git'

$RequiredInputs = @(
    @{ Field = 'Cấu trúc các file Sheets hiện tại'; Detail = 'Danh sách các sheet, số lượng dòng trung bình/tháng, công thức nặng đang dùng (IMPORTRANGE, QUERY).' },
    @{ Field = 'Danh sách tác vụ cần tự động hóa'; Detail = 'Ví dụ: tự sinh mã chứng từ, khóa dòng sau khi duyệt, gửi thông báo Zalo/Telegram/Email khi đổi trạng thái.' },
    @{ Field = 'Phân quyền người dùng'; Detail = 'Ai được nhập, ai được duyệt, ai chỉ được xem báo cáo.' },
    @{ Field = 'Tài khoản Google (Cá nhân hay Google Workspace)'; Detail = 'Xác định hạn mức gửi email (100 vs 1,500 email/ngày) và giới hạn thời gian chạy trigger.' }
)
$Checklist = @(
    'Cấu trúc Google Sheets 3 lớp chuẩn hóa (không merged cells ở bảng dữ liệu).',
    'Mã nguồn Google Apps Script sử dụng Batch I/O, `LockService` và `headerMap` động.',
    'Cơ chế khóa vùng dữ liệu đã duyệt và ghi `Audit_Log` tự động.',
    'Lịch sao lưu định kỳ và tài liệu hướng dẫn bảo trì khi cần mở rộng.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tự động hóa quản trị dữ liệu trên Google Sheets và Apps Script cho SME'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
