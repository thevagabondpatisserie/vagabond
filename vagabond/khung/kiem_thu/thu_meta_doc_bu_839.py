"""Ca kiểm v839: lượt đọc chi phí Meta không còn hết giờ vì phần đọc bù của bản tin sáng.

Sự cố 15/12, 16/12/2026: từ v805 lượt 07:13 đọc thêm actions và đọc bù số hội thoại,
lượt mua từ ngày 1 tháng trước. Phần bù gộp vào đầu MỘT khoảng chia cửa sổ 31 ngày nên
lời gọi đầu (nặng nhất) hết 25 giây (ReadTimeout), cả lượt không về số, ngày mới cũng
"Chưa đọc". Dữ liệu trong ca là dữ liệu giả.
"""

import unittest.mock as um
from datetime import date, datetime, timezone

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import quang_cao_meta as Q  # noqa: E402

TK = "act_1000000000000001"
TN = date(2026, 11, 1)


@ca("v839 kế hoạch đọc: ngày mới đọc trước, phần bù 7 ngày mỗi lần từ mới về cũ, không cửa sổ nào quá 7 ngày")
def _ke_hoach():
	kh = Q.ke_hoach_doc(date(2026, 12, 15), TN, 3, date(2026, 12, 13), date(2026, 11, 1))
	la("phần chính chỉ ngày mới", kh["chinh"], [(date(2026, 12, 12), date(2026, 12, 15))])
	la("phần bù bắt đầu sát ngày mới, lùi dần", (kh["bu"][0], kh["bu"][-1]),
		((date(2026, 12, 6), date(2026, 12, 11)), (date(2026, 11, 1), date(2026, 11, 7))))
	dung("không cửa sổ nào quá 7 ngày", all((b - a).days < Q.CUA_SO_KQ for a, b in kh["chinh"] + kh["bu"]))
	ngay = set()
	for a, b in kh["chinh"] + kh["bu"]:
		ngay |= {date.fromordinal(x) for x in range(a.toordinal(), b.toordinal() + 1)}
	la("phủ đủ 01/11 tới 15/12, không trùng", (len(ngay), min(ngay), max(ngay)), (45, date(2026, 11, 1), date(2026, 12, 15)))
	la("không thiếu số: không có phần bù", Q.ke_hoach_doc(date(2026, 12, 15), TN, 3, date(2026, 12, 14))["bu"], [])
	la("thiếu nằm trong phần chính: không đọc hai lần", Q.ke_hoach_doc(date(2026, 12, 15), TN, 3, date(2026, 12, 14), date(2026, 12, 13))["bu"], [])
	lo = Q.ke_hoach_doc(date(2026, 12, 15), TN, 1, date(2026, 11, 20))
	la("lỡ nhiều ngày: phần chính tăng dần, 7 ngày mỗi lần", (lo["chinh"][0], lo["chinh"][-1], len(lo["chinh"])),
		((date(2026, 11, 21), date(2026, 11, 27)), (date(2026, 12, 12), date(2026, 12, 15)), 4))
	la("chưa tới ngày bắt đầu", Q.ke_hoach_doc(date(2026, 10, 31), TN, 3, None, date(2026, 10, 1)), {"chinh": [], "bu": []})


def _chay(loi_o):
	"""Chạy dong_bo_tai_khoan với Meta giả: cửa sổ bắt đầu ở ngày trong loi_o thì hết giờ."""
	goi, ghi, tt = [], [], {}

	def doc(tk, ma, phien, a, b):
		goi.append((a, b))
		if a in loi_o:
			raise Q.LoiMeta(Q.LOI_MANG, "ReadTimeout")
		return []

	def sql(q, *x, **k):
		if "get_lock" in q:
			return [[1]]
		if "min(ngay)" in q:
			return [[date(2026, 11, 1)]]
		return []

	with um.patch.object(Q, "_thong_tin_tk", lambda tk, ma, phien: {"mui_gio": "Asia/Ho_Chi_Minh", "tien_te": "VND", "ten": "Giả"}), \
			um.patch.object(Q, "_trang_thai", lambda: {TK: {"moc": "2026-12-13"}}), \
			um.patch.object(Q, "doc_insights", doc), \
			um.patch.object(Q, "_ghi_cua_so", lambda tk, info, dong, a, b: ghi.append((a, b)) or (1, 0)), \
			um.patch.object(Q, "_luu_trang_thai", lambda tk, **k: tt.update(k)), \
			um.patch.object(Q.frappe.db, "sql", sql, create=True), \
			um.patch.object(Q.frappe.db, "commit", lambda: None, create=True), \
			um.patch.object(Q.frappe.db, "rollback", lambda: None, create=True), \
			um.patch.object(Q.frappe, "log_error", lambda *a, **k: None, create=True):
		kq = Q.dong_bo_tai_khoan(TK, {"tu_ngay": TN, "doc_lai": 3}, "ma-gia", "v25.0",
			bay_gio=datetime(2026, 12, 16, 0, 13, tzinfo=timezone.utc))
	return kq, goi, ghi, tt


@ca("v839 sự cố 16/12: phần bù hết giờ thì ngày mới vẫn về số, mốc vẫn dời, lượt không ném lỗi")
def _bu_het_gio():
	kq, goi, ghi, tt = _chay({date(2026, 12, 6)})
	la("đọc phần chính trước", goi[0], (date(2026, 12, 12), date(2026, 12, 15)))
	la("ngày mới đã ghi", ghi, [(date(2026, 12, 12), date(2026, 12, 15))])
	la("mốc dời tới hôm qua, không báo lỗi lượt", (tt.get("moc"), tt.get("loi")), ("2026-12-15", ""))
	la("ghi nhận phần bù dừng, không đọc tiếp cửa sổ cũ hơn", (kq["bu_loi"], len(goi)), (Q.LOI_MANG, 2))


@ca("v839 phần bù đọc đủ khi Meta trả kịp; phần chính hết giờ thì vẫn báo lỗi như cũ")
def _bu_du():
	kq, goi, ghi, tt = _chay(set())
	la("đọc đủ 7 cửa sổ (1 chính + 6 bù), không lỗi", (len(goi), kq["bu_loi"]), (7, None))
	nem = None
	try:
		_chay({date(2026, 12, 12)})
	except Q.LoiMeta as e:
		nem = e.loai
	la("phần chính hết giờ: ném lỗi mạng cho lượt báo", nem, Q.LOI_MANG)
