# -*- coding: utf-8 -*-
"""v914: gói Giám đốc vận hành (anh Việt 19/12/2026).

Người điều hành cửa hàng, bếp, kho, thu mua, marketing, nhân sự nhưng không
xem tài chính, không duyệt chi. Vai = hợp sáu gói vận hành, bỏ mọi vai tài
chính. Ca chạy THẬT dat_goi trên lớp Frappe giả của thu_goi_nhieu_582.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_goi_nhieu_582 import CO_THAT, G, _dat, _vai, nd  # noqa: E402


@ca("v914 gói Giám đốc vận hành: đủ quyền sáu gói vận hành, không vai tài chính, không duyệt chi")
def _vai_goi():
	g = set(G["gdvh"]["vai"])
	la("đủ vai vận hành", sorted(_vai(*nd.GOI_GDVH) - nd.VAI_TAI_CHINH - g), [])
	for v in ("Accounts Manager", "Accounts User", "AP Kiểm soát (FIN)", "AP Giám đốc", nd.ROLE_GIAM_DOC, "System Manager"):
		dung("không có %s" % v, v not in g)
	dung("có quản lý người dùng", nd.VAI_QLND in g)
	dung("có quản lý cửa hàng và kho", {"VGB - Quản lý cửa hàng", "Stock Manager"} <= g)
	dung("giám đốc vẫn bao trùm", g <= set(G["giamdoc"]["vai"]))
	dung("không tự xếp cho người mới", "gdvh" not in nd.GOI_TU_DONG)


@ca("v914 xếp người đang giữ Quản lý cửa hàng + Kho + duyệt chi giám đốc vào Giám đốc vận hành thì gỡ duyệt chi")
def _xep_gdvh():
	dau = _vai("nhansu", "qlch", "kho") | {"AP Giám đốc", "Quầy Bar"}
	doc, kq = _dat("de@vgb", dau, "gdvh")
	sau = doc.vai()
	dung("đã gỡ AP Giám đốc", "AP Giám đốc" not in sau)
	dung("vai ngoài gói giữ nguyên", "Quầy Bar" in sau)
	la("vai sau", sau, set(G["gdvh"]["vai"]) | {"Quầy Bar"})
	la("tên gói", kq["goi_ten"], "Giám đốc vận hành")
	dung("site giả có đủ vai", set(G["gdvh"]["vai"]) <= CO_THAT)
