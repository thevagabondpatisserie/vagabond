"""v1060 Cổng nhà cung cấp, các mục Đơn mua hàng, Thanh toán, Lịch nghỉ, Quà: phần THUẦN, không chạm Frappe."""
import datetime
import hashlib
import json

from vagabond.don_mua_cho import hen_hieu_luc, kiem_ngay_hen_lai

CHO, GIAO, XONG, HUY = "cho", "giao", "xong", "huy"
NHAN, NGAY, THIEU = "Nhận đơn", "Ngày giao khác", "Thiếu món"
DA_NHAN, CHO_TM, DONG_Y, KHONG, DA_THAY = "Đã nhận", "Chờ Thu mua", "Đã đồng ý", "Không đồng ý", "Đã thay"
NGAY_CHO_XAC_NHAN = 14  # đơn cũ hơn mà chưa trả lời thì coi như đang giao, không bắt bấm bù
NGHI_TOI_DA = 60
QUA_HAN_NGAY = 60
EPS = 0.0001


def so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def _d(x):
	try:
		return datetime.date.fromisoformat(str(x or "")[:10])
	except ValueError:
		return None


def dau_don(d):
	"""Dấu nội dung đơn mà nhà cung cấp trả lời. Đổi món, lượng, giá hay ngày hẹn gốc thì dấu đổi, phải trả lời lại."""
	mon = [[m["dong"], m["ten"], m["dvt"], round(so(m["sl"]), 4), round(so(m["gia"]), 2)] for m in d["mon"]]
	return hashlib.sha256(json.dumps([d["name"], d["hen_goc"], round(so(d["tong"]), 2), mon], ensure_ascii=False).encode()).hexdigest()[:24]


def nhom_don(d, tra_loi, hom_nay):
	"""Một đơn thuộc đúng một nhóm trên trang. tra_loi: câu trả lời đúng dấu hiện tại, chưa có thì None."""
	nhan = so(d.get("per_received"))
	if int(d.get("docstatus") or 0) == 2 or int(d.get("vgb_huy") or 0) or (d.get("status") == "Closed" and nhan <= EPS):
		return HUY
	if nhan >= 99.99 or d.get("status") in ("Closed", "Completed"):
		return XONG
	dat, hn = _d(d.get("transaction_date")), _d(hom_nay)
	if not tra_loi and nhan <= EPS and dat and hn and (hn - dat).days <= NGAY_CHO_XAC_NHAN:
		return CHO
	return GIAO


def kiem_ngay(ngay, hen_goc, hen_lai, hom_nay):
	"""(ngày, câu lỗi) cho ngày giao nhà cung cấp đề nghị."""
	n, loi = kiem_ngay_hen_lai(ngay, hom_nay)
	if loi:
		return None, "Chọn ngày giao từ hôm nay trở đi, không quá 60 ngày."
	if n == hen_hieu_luc(hen_goc, hen_lai):
		return None, "Ngày này trùng ngày giao đang hẹn. Giao đúng hẹn thì bấm Nhận đơn."
	if hen_goc and n < str(hen_goc)[:10]:
		return None, "Giao sớm hơn hẹn thì nhắn bộ phận Thu mua để kho chuẩn bị."
	return n, None


def kiem_thieu(gui, mon):
	"""(danh sách món thiếu, câu lỗi). gui: [{dong, co}], co là lượng giao được trong phần còn chờ."""
	theo = {m["dong"]: m for m in mon}
	ra = []
	for x in gui if isinstance(gui, list) else []:
		m = theo.get(x.get("dong")) if isinstance(x, dict) else None
		if not m or m["con"] <= EPS:
			return None, "Đơn vừa đổi. Tải lại trang rồi chọn lại món."
		try:
			co = float(str(x.get("co") if x.get("co") is not None else 0).replace(",", ".") or 0)
		except ValueError:
			return None, "Số lượng giao được chưa đúng."
		if co != co or co < 0 or co >= m["con"] - EPS:
			return None, "Số giao được của %s phải nhỏ hơn số còn chờ giao." % m["ten"]
		ra.append({"dong": m["dong"], "ten": m["ten"], "dvt": m["dvt"], "con": m["con"], "co": round(co, 4)})
	if not ra or len({x["dong"] for x in ra}) != len(ra):
		return None, "Chọn món không giao đủ."
	return ra, None


def so_chu(x):
	"""1500.5 -> 1.500,5"""
	s = ("%.3f" % so(x)).rstrip("0").rstrip(".").split(".")
	return "{:,}".format(int(s[0])).replace(",", ".") + ("," + s[1] if len(s) > 1 else "")


def cau_tra_loi(loai, ngay, mon):
	"""Một câu tóm tắt cho tin nhắn, vết và màn Thu mua."""
	if loai == NGAY:
		return "Xin giao ngày %s" % "/".join(reversed(str(ngay)[:10].split("-")))
	if loai == THIEU:
		return "; ".join("%s: %s" % (x["ten"], "hết hàng" if x["co"] <= EPS else "chỉ giao được %s trên %s %s" % (so_chu(x["co"]), so_chu(x["con"]), x["dvt"])) for x in mon)
	return "Đã nhận đơn"


def gom_tra(dong):
	"""{hoá đơn: [{ngay, tien, loai}]} từ sổ thanh toán, mỗi chứng từ trả một dòng. dong: against, ma, loai_ct, ngay, tien (âm là đã trả)."""
	ra = {}
	for r in dong:
		tien = -so(r["tien"])
		if abs(tien) >= 0.005:
			ra.setdefault(r["hd"], []).append({"ngay": str(r["ngay"])[:10], "tien": round(tien, 2),
				"loai": "Trừ hàng trả lại" if r["loai_ct"] == "Purchase Invoice" else "Thanh toán" if r["loai_ct"] == "Payment Entry" else "Bù trừ, thanh toán khác"})
	for v in ra.values():
		v.sort(key=lambda x: x["ngay"])
	return ra


def tt_hd(tong, con):
	"""Trạng thái trả tiền của một hoá đơn: xong, mot_phan, chua."""
	return "xong" if abs(so(con)) < 0.5 else "chua" if abs(so(con) - so(tong)) < 0.5 else "mot_phan"


def kiem_lich(tu, den, chot, hom_nay):
	"""((từ, đến, chốt), câu lỗi). Để trống cả hai ngày nghỉ là xoá lịch."""
	if not str(tu or "").strip() and not str(den or "").strip():
		return (None, None, None), None
	a, b, c, hn = _d(tu), _d(den), _d(chot), _d(hom_nay)
	if not a or not b:
		return None, "Chọn đủ ngày bắt đầu nghỉ và ngày cuối cùng nghỉ."
	if b < a:
		return None, "Ngày cuối cùng nghỉ phải sau ngày bắt đầu nghỉ."
	if b < hn:
		return None, "Kỳ nghỉ này đã qua. Chọn kỳ nghỉ sắp tới."
	if (b - a).days >= NGHI_TOI_DA:
		return None, "Kỳ nghỉ dài quá %d ngày. Kiểm lại ngày, hoặc nhắn bộ phận Thu mua." % NGHI_TOI_DA
	if str(chot or "").strip() and (not c or c > a):
		return None, "Ngày nhận đơn cuối phải trước hoặc đúng ngày bắt đầu nghỉ."
	return (str(a), str(b), str(c) if c else None), None


def cham_nghi(ngay_giao, tu, den):
	n, a, b = _d(ngay_giao), _d(tu), _d(den)
	return bool(n and a and b and a <= n <= b)
