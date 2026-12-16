# -*- coding: utf-8 -*-
"""v859 Nhập phiếu Đề xuất công thức từ Excel (anh Việt 16/12/2026).

Người làm công thức thích ngồi máy tính, tính thử trên bảng tính. Thay vì gõ lại
từng dòng trên app, tải tệp mẫu, điền hai sheet rồi bấm Nhập từ Excel trên phiếu:

  Sheet "Thành phần":    Thành phần (mã hoặc tên) | Vào đâu | Size 16 | Size 18...
  Sheet "Công thức con": Thành phần mới | Một mẻ ra (gram) | Nguyên liệu (mã hoặc tên) | Số lượng

Máy chỉ ĐỌC tệp thành dữ liệu của phiếu và trả về cho màn; chưa lưu gì. Người
dùng xem lại trên phiếu rồi mới bấm Lưu nháp, mọi phép kiểm của phiếu
(de_xuat_cong_thuc.kiem_phieu) vẫn chạy như gõ tay.

Ô Thành phần, Nguyên liệu: gõ đúng mã thì lấy mã; gõ tên trùng đúng MỘT mã đang
dùng thì lấy mã đó; tên có ở cột Thành phần mới của sheet Công thức con thì là
thành phần mới; còn lại là lỗi, kèm vài mã gần giống để sửa tệp.
"""

import frappe

TEN_SHEET_TP = "Thành phần"
TEN_SHEET_CON = "Công thức con"
TEN_SHEET_VD = "Ví dụ"


def doc_dich(o):
	"""Ô Vào đâu thành khoá của phiếu. Nhận "Cấp 1", "Ruột (cấp 1)", "Khuôn", "Thành phẩm", "Trang trí"... THUẦN."""
	c = _chuan(o)
	if "thanh pham" in c or "trang tri" in c:
		return "thanh_pham"
	if "ruot" in c or c in ("1", "1.0") or "cap 1" in c or "cap1" in c:
		return "cap1"
	if "khuon" in c or c in ("2", "2.0") or "cap 2" in c or "cap2" in c:
		return "cap2"
	return None


SO_DONG_TOI_DA = 300


def _chu(v):
	return " ".join(str(v if v is not None else "").split())


def _chuan(s):
	from vagabond.de_xuat_cong_thuc import chuan_hoa

	return chuan_hoa(_chu(s))


def _so(v):
	"""Số dương người gõ; trống trả None; sai trả chuỗi lỗi."""
	if v is None or _chu(v) == "":
		return None
	if isinstance(v, bool):
		return "không phải số"
	if isinstance(v, (int, float)):
		so = float(v)
	else:
		try:
			so = float(_chu(v).replace(" ", "").replace(",", "."))
		except ValueError:
			return "không phải số"
	if so != so or so < 0 or so > 10000000:
		return "không phải số từ 0 trở lên"
	return so


def doc_size(o):
	"""Tên size từ chữ đầu cột: "Size 16", "16cm", "16" ra "16"; "Slice" giữ nguyên."""
	s = _chu(o)
	if _chuan(s).startswith("size "):
		s = s[5:].strip()
	if s.lower().endswith("cm"):
		s = s[:-2].strip()
	if s.endswith(".0"):
		s = s[:-2]
	return s


def doc_bang(hang_tp, hang_con, tra):
	"""Hai sheet thành dữ liệu phiếu. THUẦN.

	hang_tp, hang_con: list các dòng (list ô), dòng đầu là tên cột.
	tra(chu): tra một ô mã hoặc tên trong danh mục. Trả {"ma","ten","dvt"} khi
	khớp đúng một mã; {"nhieu": [tên...]} khi tên trùng nhiều mã; {"goi_y":
	[...]} hoặc None khi không thấy.

	Trả {"du_lieu": {"sizes", "dong"}, "loi": [...], "so_co_san", "so_moi"}.
	"""
	loi = []
	ra = {"du_lieu": {"sizes": [], "dong": []}, "loi": loi, "so_co_san": 0, "so_moi": 0}
	hang_tp = [list(r or []) for r in (hang_tp or [])]
	hang_con = [list(r or []) for r in (hang_con or [])]
	if len(hang_tp) < 2:
		loi.append("Sheet %s chưa có dòng nào. Mỗi thành phần của bánh ghi một dòng." % TEN_SHEET_TP)
		return ra
	if len(hang_tp) + len(hang_con) > SO_DONG_TOI_DA:
		loi.append("Tệp dài quá %d dòng. Mỗi tệp chỉ dùng cho một bánh." % SO_DONG_TOI_DA)
		return ra
	dau = hang_tp[0]
	sizes = []
	for i, o in enumerate(dau[2:], start=2):
		s = doc_size(o)
		if not s:
			continue
		if s in [x[1] for x in sizes]:
			loi.append("Sheet %s: size %s có hai cột." % (TEN_SHEET_TP, s))
			continue
		sizes.append((i, s))
	if not sizes:
		loi.append("Sheet %s: từ cột thứ ba trở đi, mỗi cột là một size (ví dụ Size 16). Chưa thấy cột size nào." % TEN_SHEET_TP)
		return ra

	# Công thức con gom theo tên thành phần mới (đã chuẩn hoá).
	con = {}
	ten_con = {}
	for i, r in enumerate(hang_con[1:], start=2):
		ten, nl = _chu(r[0] if r else ""), _chu(r[2] if len(r) > 2 else "")
		if not ten and not nl:
			continue
		if not ten or not nl:
			loi.append("Sheet %s dòng %d: phải có cả Thành phần mới và Nguyên liệu." % (TEN_SHEET_CON, i))
			continue
		k = _chuan(ten)
		o = con.setdefault(k, {"me": None, "dong": [], "dong_so": i})
		ten_con.setdefault(k, ten)
		me = _so(r[1] if len(r) > 1 else None)
		if isinstance(me, str):
			loi.append("Sheet %s dòng %d (%s): Một mẻ ra %s." % (TEN_SHEET_CON, i, ten, me))
		elif me is not None:
			if o["me"] is not None and abs(o["me"] - me) > 0.000001:
				loi.append("Sheet %s dòng %d (%s): Một mẻ ra ghi hai số khác nhau." % (TEN_SHEET_CON, i, ten))
			o["me"] = me
		sl = _so(r[3] if len(r) > 3 else None)
		if isinstance(sl, str) or not sl:
			loi.append("Sheet %s dòng %d (%s, %s): Số lượng %s." % (TEN_SHEET_CON, i, ten, nl, sl if isinstance(sl, str) else "chưa ghi"))
			continue
		o["dong"].append({"chu": nl, "sl": sl, "dong_so": i})

	def bao_khong_thay(noi, chu, kq):
		if kq and kq.get("nhieu"):
			loi.append("%s: tên \"%s\" trùng %d mã (%s). Ghi mã thay cho tên." % (noi, chu, len(kq["nhieu"]), ", ".join(kq["nhieu"][:4])))
		else:
			gy = (kq or {}).get("goi_y") or []
			loi.append("%s: không thấy \"%s\" trong danh mục%s" % (noi, chu,
				(". Gần giống: " + "; ".join(gy[:3]) + ". Ghi lại đúng mã.") if gy
				else ". Nếu là thành phần mới, ghi công thức của nó ở sheet %s." % TEN_SHEET_CON))

	dong, theo_ten_moi, da_ma = [], {}, set()
	n = 0
	for i, r in enumerate(hang_tp[1:], start=2):
		chu = _chu(r[0] if r else "")
		if not chu:
			continue
		n += 1
		idd = "x%d" % n
		dich = doc_dich(r[1] if len(r) > 1 else "")
		if not dich:
			loi.append("Sheet %s dòng %d (%s): cột Vào đâu ghi Cấp 1, Cấp 2 hoặc Thành phẩm." % (TEN_SHEET_TP, i, chu))
		gram = {}
		for c, s in sizes:
			g = _so(r[c] if c < len(r) else None)
			if isinstance(g, str):
				loi.append("Sheet %s dòng %d (%s): size %s %s." % (TEN_SHEET_TP, i, chu, s, g))
			elif g is not None:
				gram[s] = g
		k = _chuan(chu)
		if k in con:
			if k in theo_ten_moi:
				loi.append("Sheet %s dòng %d: thành phần mới \"%s\" có hai dòng." % (TEN_SHEET_TP, i, chu))
				continue
			x = {"id": idd, "ten": chu, "dvt": "Gram", "dich": dich or "", "gram": gram, "con": {"me": con[k]["me"] or 0, "dong": []}}
			theo_ten_moi[k] = x
			ra["so_moi"] += 1
		else:
			kq = tra(chu)
			if not kq or not kq.get("ma"):
				bao_khong_thay("Sheet %s dòng %d" % (TEN_SHEET_TP, i), chu, kq)
				continue
			if kq["ma"] in da_ma:
				loi.append("Sheet %s dòng %d: %s có hai dòng. Gộp lại một dòng." % (TEN_SHEET_TP, i, kq.get("ten") or kq["ma"]))
				continue
			da_ma.add(kq["ma"])
			x = {"id": idd, "ma": kq["ma"], "ten": kq.get("ten") or kq["ma"], "dvt": kq.get("dvt") or "Gram", "dich": dich or "", "gram": gram}
			ra["so_co_san"] += 1
		dong.append(x)

	# Thành phần mới chỉ có ở sheet Công thức con (không vào bánh trực tiếp, là
	# nguyên liệu của thành phần mới khác): vẫn là một dòng của phiếu, chưa có gram.
	for k, o in con.items():
		if k not in theo_ten_moi:
			n += 1
			x = {"id": "x%d" % n, "ten": ten_con[k], "dvt": "Gram", "dich": "cap2", "gram": {}, "con": {"me": o["me"] or 0, "dong": []}}
			theo_ten_moi[k] = x
			dong.append(x)
			ra["so_moi"] += 1
	for k, o in con.items():
		x = theo_ten_moi[k]
		if not o["me"]:
			loi.append("Sheet %s (%s): chưa ghi Một mẻ ra bao nhiêu gram." % (TEN_SHEET_CON, x["ten"]))
		for y in o["dong"]:
			ky = _chuan(y["chu"])
			if ky == k:
				loi.append("Sheet %s dòng %d: %s không được dùng lại chính nó." % (TEN_SHEET_CON, y["dong_so"], x["ten"]))
			elif ky in theo_ten_moi:
				x["con"]["dong"].append({"dong_id": theo_ten_moi[ky]["id"], "ten": theo_ten_moi[ky]["ten"], "sl": y["sl"], "dvt": "Gram"})
			else:
				kq = tra(y["chu"])
				if not kq or not kq.get("ma"):
					bao_khong_thay("Sheet %s dòng %d" % (TEN_SHEET_CON, y["dong_so"]), y["chu"], kq)
					continue
				x["con"]["dong"].append({"ma": kq["ma"], "ten": kq.get("ten") or kq["ma"], "sl": y["sl"], "dvt": kq.get("dvt") or "Gram"})
	if not dong and not loi:
		loi.append("Sheet %s chưa có dòng nào." % TEN_SHEET_TP)
	ra["du_lieu"] = {"sizes": [s for _i, s in sizes], "dong": dong}
	return ra


# ------------------------------------------------------------------ CHẠM HỆ

def _tra_danh_muc():
	"""Hàm tra một ô mã hoặc tên trong Item đang dùng. Đọc danh mục một lần."""
	from vagabond.de_xuat_cong_thuc import xep_goi_y

	ds = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "item_name", "stock_uom"], limit_page_length=0)
	theo_ma = {str(r["name"]).upper(): r for r in ds}
	theo_ten = {}
	for r in ds:
		theo_ten.setdefault(_chuan(r.get("item_name") or ""), []).append(r)
	uv = [{"ma": r["name"], "ten": r.get("item_name") or r["name"], "dvt": r.get("stock_uom")} for r in ds]

	def tra(chu):
		r = theo_ma.get(_chu(chu).upper())
		if not r:
			tr = theo_ten.get(_chuan(chu)) or []
			if len(tr) > 1:
				return {"nhieu": ["%s (%s)" % (x.get("item_name"), x["name"]) for x in tr]}
			r = tr[0] if tr else None
		if r:
			return {"ma": r["name"], "ten": r.get("item_name") or r["name"], "dvt": r.get("stock_uom") or "Gram"}
		return {"goi_y": ["%s (%s)" % (x["ten"], x["ma"]) for x in xep_goi_y(chu, uv)[:3]]}

	return tra


@frappe.whitelist()
def mau_excel():
	"""Tệp mẫu hai sheet, kèm sheet Ví dụ đã điền (máy không đọc sheet Ví dụ)."""
	import base64
	import io

	from openpyxl import Workbook
	from openpyxl.styles import Font

	from vagabond.de_xuat_cong_thuc import _kiem_lap

	_kiem_lap()
	wb = Workbook()
	ws = wb.active
	ws.title = TEN_SHEET_TP
	ws.append(["Thành phần (mã hoặc tên)", "Vào đâu (Cấp 1, Cấp 2, Thành phẩm)", "Size 16", "Size 18", "Size 20"])
	w2 = wb.create_sheet(TEN_SHEET_CON)
	w2.append(["Thành phần mới", "Một mẻ ra (gram)", "Nguyên liệu (mã hoặc tên)", "Số lượng"])
	w3 = wb.create_sheet(TEN_SHEET_VD)
	for r in (
		["Sheet Thành phần: mỗi thành phần của bánh một dòng, số là gram cho từng size."],
		["Thành phần (mã hoặc tên)", "Vào đâu (Cấp 1, Cấp 2, Thành phẩm)", "Size 16", "Size 18"],
		["Bạt bánh vani mẫu", "Cấp 1", 100, 130],
		["Kem bưởi mẫu", "Cấp 2", 90, 114],
		["Lá bạc trang trí mẫu", "Thành phẩm", 0.005, 0.005],
		[],
		["Sheet Công thức con: chỉ ghi cho thành phần CHƯA có mã (ở đây là Kem bưởi mẫu). Mỗi nguyên liệu một dòng."],
		["Thành phần mới", "Một mẻ ra (gram)", "Nguyên liệu (mã hoặc tên)", "Số lượng"],
		["Kem bưởi mẫu", 1000, "Kem sữa mẫu", 600],
		["Kem bưởi mẫu", 1000, "Nước ép bưởi mẫu", 400],
		[],
		["Ô mã hoặc tên: ghi đúng mã hàng là chắc nhất. Ghi tên thì tên phải trùng đúng một mã đang dùng."],
		["Thêm size: thêm cột Size 12, Size 20, Slice... ở sheet Thành phần. Máy không đọc sheet Ví dụ này."],
	):
		w3.append(r)
	for w in (ws, w2):
		for c in w[1]:
			c.font = Font(bold=True)
			w.column_dimensions[c.column_letter].width = 38 if c.column < 3 else 14
	for cot, rong in (("A", 44), ("B", 38), ("C", 30), ("D", 12)):
		w3.column_dimensions[cot].width = rong
	buf = io.BytesIO()
	wb.save(buf)
	return {"ten_file": "Mau-de-xuat-cong-thuc.xlsx", "b64": base64.b64encode(buf.getvalue()).decode(),
		"kieu": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}


@frappe.whitelist()
def doc_excel(b64=None):
	"""Đọc tệp thành dữ liệu phiếu. Không lưu gì: màn nạp vào phiếu đang mở, người
	dùng xem rồi bấm Lưu nháp."""
	import base64
	import io

	from openpyxl import load_workbook

	from vagabond.de_xuat_cong_thuc import _kiem_lap

	_kiem_lap()
	if not b64:
		frappe.throw("Chưa chọn tệp Excel.")
	try:
		wb = load_workbook(io.BytesIO(base64.b64decode(b64)), read_only=True, data_only=True)
	except Exception:
		frappe.throw("Không đọc được tệp. Tệp phải là Excel đuôi .xlsx, lấy từ nút Tải tệp mẫu.")
	sheet = {_chuan(w.title): [list(r) for r in w.iter_rows(values_only=True)] for w in wb.worksheets}
	if _chuan(TEN_SHEET_TP) not in sheet:
		frappe.throw("Tệp không có sheet %s. Bấm Tải tệp mẫu để lấy đúng mẫu." % TEN_SHEET_TP)
	kq = doc_bang(sheet.get(_chuan(TEN_SHEET_TP)), sheet.get(_chuan(TEN_SHEET_CON)) or [], _tra_danh_muc())
	kq["so_loi"] = len(kq["loi"])
	kq["loi"] = kq["loi"][:40]
	return kq
