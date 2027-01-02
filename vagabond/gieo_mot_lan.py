"""Mốc riêng cho dữ liệu gieo, không dùng 0, ô trống hay bảng rỗng làm dấu.

Phân biệt lô Patch Log cài mới với nâng cấp, không chỉ nhìn tên patch.
Lô cài trước v1123 có thể đã được mã cũ gieo: giữ phần người dùng đã xoá.
Patch Log chỉ chứng minh site đã qua bản đó, không chứng minh từng bước đã
thành công. Nếu lượt cũ từng lỗi, cần đối chiếu riêng thay vì phục hồi dữ liệu
người dùng có thể đã chủ ý bỏ. Site mới ghi mốc sau khi gieo thành công.
"""
from datetime import datetime
import re

import frappe


MAU_PATCH = re.compile(r"^vagabond\.patches\.dong_bo_cau_truc #v(\d+)$")


def da_qua(khoa, tu_ban):
    if frappe.db.get_global(khoa):
        return True
    # Frappe installer ghi sẵn mọi patch khi cài app, không chạy chúng.
    # Đọc mọi patch của app, không chỉ dòng đồng bộ; 0 bỏ phân trang mặc định.
    rows = frappe.get_all("Patch Log", filters={"skipped": 0,
        "patch": ["like", "vagabond.patches.%"]},
        fields=["patch", "creation", "skipped"], limit_page_length=0)
    rows = [d for d in rows if not d.get("skipped") and
            (d.get("patch") or "").startswith("vagabond.patches.")]
    versions = [(int(m.group(1)), d) for d in rows
                if (m := MAU_PATCH.fullmatch(d.get("patch") or ""))]
    eligible = [(v, d) for v, d in versions if v >= tu_ban]
    if not eligible:
        return False
    # Log thiếu/hỏng ngày không chứng minh được cài mới: giữ dữ liệu cũ.
    try:
        dates = {id(d): datetime.fromisoformat(str(d["creation"])) for d in rows}
        first = min(dates.values())
        earliest_version = min(v for v, d in eligible)
        reached = min(dates[id(d)] for v, d in eligible if v == earliest_version)
        if (reached - first).total_seconds() > 3600:
            return True
        # Lô cài đã có mốc v1123: đây là site dùng cơ chế mốc riêng từ đầu.
        # Nâng thêm bản không được biến lượt gieo chưa thành công thành đã gieo.
        installed = [v for v, d in versions if (dates[id(d)] - first).total_seconds() <= 3600]
        return bool(installed) and max(installed) < 1123
    except (KeyError, ValueError, TypeError):
        return True


def xong(khoa):
    # Chỉ chạy khi migrate, không commit riêng: gieo và dấu cùng giao dịch.
    from vagabond.ghi_moc import ghi

    ghi(khoa, "1")
