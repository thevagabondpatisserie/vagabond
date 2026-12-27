"""Mốc riêng cho dữ liệu gieo, không dùng 0, ô trống hay bảng rỗng làm dấu.

Site đã qua bản giới thiệu thì không đoán rằng phần bị xoá là chưa gieo.
Patch Log chỉ chứng minh site đã qua bản đó, không chứng minh từng bước đã
thành công. Nếu lượt cũ từng lỗi, cần đối chiếu riêng thay vì phục hồi dữ liệu
người dùng có thể đã chủ ý bỏ. Site mới ghi mốc sau khi gieo thành công.
"""
import re

import frappe


MAU_PATCH = re.compile(r"^vagabond\.patches\.dong_bo_cau_truc #v(\d+)$")


def da_qua(khoa, tu_ban):
    if frappe.db.get_global(khoa):
        return True
    for d in frappe.get_all("Patch Log", filters={"skipped": 0,
            "patch": ["like", "vagabond.patches.dong_bo_cau_truc #v%"]},
            fields=["patch"], limit_page_length=0):
        m = MAU_PATCH.fullmatch(d.get("patch") or "")
        if m and int(m.group(1)) >= tu_ban:
            return True
    return False


def xong(khoa):
    # Chỉ chạy khi migrate, không commit riêng: gieo và dấu cùng giao dịch.
    from vagabond.ghi_moc import ghi

    ghi(khoa, "1")
