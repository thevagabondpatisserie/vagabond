"""v731 (anh Việt duyệt plan 07/12/2026): khách chọn MÀU BÁNH cho bánh Candle trên web.

Danh mục món đã có sẵn mỗi màu, mỗi cỡ một món "Chọn bánh màu <màu>, Size <cỡ> cm"
(nhóm Topping cho món bánh), Sales vẫn thêm thành một dòng riêng dưới bánh Candle.
Web làm đúng như vậy: mỗi CHIẾC bánh Candle lên đơn kèm MỘT dòng món màu.

  - Bảng màu đọc từ danh mục món, không có ô cài đặt nào: kế toán đổi giá hay thêm
    màu trong danh mục thì web theo.
  - Màu gốc là món màu giá 0 đ của cỡ đó. Cỡ nào chưa có món màu gốc thì web chưa
    mở chọn màu cho cỡ đó (hiện là cỡ 30 cm và bánh 2 tầng).
  - Số dòng màu do máy chủ CHỐT lại từ đầu theo từng chiếc (như thiệp ép kim ở
    chiec_banh): bằng đúng số chiếc Candle của cỡ đó, chiếc không chọn hoặc chọn
    sai thì về màu gốc. Dòng màu trình duyệt gửi không được tin.

Phần trên THUẦN, không chạm Frappe; hai hàm cuối tệp đọc danh mục.
"""

import re
import unicodedata

# Bánh được chọn màu: khoá tên bánh (banh_web.khoa_banh). Bánh khác muốn có màu sau
# này thì thêm khoá vào đây, món màu dùng chung theo cỡ.
BANH_CO_MAU = ("candle",)

RE_MON_MAU = re.compile(r"^\s*chọn\s+bánh\s+màu\s+(.+?)\s*,\s*size\s*(\d+)\s*cm\s*$", re.IGNORECASE)
# Thứ tự hiện trên web theo tờ menu; màu chưa có trong danh sách xếp sau, theo tên.
THU_TU_MAU = ("xanh dương", "đỏ", "hồng", "xanh lá", "vàng", "đen", "tím")


def _nfc(s):
	return unicodedata.normalize("NFC", str(s or ""))


def tach_mon_mau(ten_mon):
	"""'Chọn bánh màu Đỏ, Size 16 cm' -> ('Đỏ', 16). Tên khác trả None."""
	m = RE_MON_MAU.match(_nfc(ten_mon))
	if not m:
		return None
	mau = " ".join(m.group(1).split())
	return (mau, int(m.group(2))) if mau else None


def _thu_tu(mau):
	k = _nfc(mau).casefold()
	return (THU_TU_MAU.index(k) if k in THU_TU_MAU else len(THU_TU_MAU), k)


def bang_theo_co(ds_mon_mau):
	"""{cỡ cm: [{"ma", "mau", "gia"}]}, màu gốc (giá 0 đ) đứng đầu.

	ds_mon_mau: [{"item_code", "item_name", "standard_rate"}]. Cỡ không có món màu
	gốc bị bỏ: chưa biết màu sẵn của bánh thì không mở chọn màu. Hai món cùng màu
	cùng cỡ thì giữ mã nhỏ hơn (danh mục nhập trùng)."""
	theo_co = {}
	for x in sorted(ds_mon_mau or [], key=lambda d: str(d.get("item_code") or "")):
		tach = tach_mon_mau(x.get("item_name"))
		ma = str(x.get("item_code") or "").strip()
		if not tach or not ma:
			continue
		mau, co = tach
		try:
			gia = int(float(x.get("standard_rate") or 0))
		except (TypeError, ValueError):
			continue
		if gia < 0:
			continue
		dong = theo_co.setdefault(co, {})
		dong.setdefault(_nfc(mau).casefold(), {"ma": ma, "mau": mau, "gia": gia})
	ra = {}
	for co, dong in theo_co.items():
		ds = sorted(dong.values(), key=lambda d: (0 if d["gia"] == 0 else 1, _thu_tu(d["mau"])))
		if ds and ds[0]["gia"] == 0:
			ra[co] = ds
	return ra


def bang_theo_ma(co_theo_ma, theo_co):
	"""{mã bánh: [{"ma", "mau", "gia"}]} cho các bánh được chọn màu.

	co_theo_ma: {mã bánh: cỡ cm} của các bánh trong BANH_CO_MAU."""
	return {ma: [dict(d) for d in theo_co[co]] for ma, co in (co_theo_ma or {}).items() if co in (theo_co or {})}


def ma_mau(bang):
	"""Mọi mã món màu có trong bảng."""
	return {d["ma"] for ds in (bang or {}).values() for d in ds}


def ma_mau_goc(bang):
	"""Mã các món màu gốc (giá 0 đ, đứng đầu mỗi bảng)."""
	return {ds[0]["ma"] for ds in (bang or {}).values() if ds}


def bo_dong_mau(hang, bang):
	"""Giỏ đã bỏ mọi dòng món màu trình duyệt gửi (máy chủ tự chốt lại)."""
	bo = ma_mau(bang)
	return [dict(h) for h in hang or [] if h["variation_id"] not in bo]


def chot(hang, chiec, bang):
	"""Giỏ kèm dòng món màu tính lại TỪ ĐẦU và danh sách chiếc đã ghi màu.

	hang: giỏ đã làm sạch, đã bỏ dòng màu (bo_dong_mau). chiec: danh sách chiếc đã
	chuẩn (chiec_banh.chuan_chiec) hoặc None khi trang cũ không gửi. bang: bang_theo_ma.
	Mỗi chiếc của bánh có bảng màu nhận đúng một màu: mã màu khách chọn nếu thuộc
	bảng của ĐÚNG bánh đó, không thì màu gốc. Chiếc không được máy khách gửi (trang
	cũ, gửi thiếu) cũng tính màu gốc, nên số dòng màu luôn bằng số chiếc."""
	hang = [dict(h) for h in hang or []]
	if not bang:
		return hang, (None if chiec is None else [{k: v for k, v in c.items() if k not in ("mau", "mau_ten")} for c in chiec])
	con = {}
	for h in hang:
		if h["variation_id"] in bang:
			con[h["variation_id"]] = con.get(h["variation_id"], 0) + int(h.get("quantity") or 0)
	dem = {}
	chiec_moi = None
	if chiec is not None:
		chiec_moi = []
		for c in chiec:
			c = dict(c)
			ds = bang.get(c.get("ma"))
			if ds and con.get(c["ma"], 0) > 0:
				con[c["ma"]] -= 1
				chon = next((d for d in ds if d["ma"] == c.get("mau")), ds[0])
				c["mau"], c["mau_ten"] = chon["ma"], chon["mau"]
				dem[chon["ma"]] = dem.get(chon["ma"], 0) + 1
			else:
				c.pop("mau", None)
				c.pop("mau_ten", None)
			chiec_moi.append(c)
	for ma, sl in con.items():
		if sl > 0:
			goc = bang[ma][0]["ma"]
			dem[goc] = dem.get(goc, 0) + sl
	# Thứ tự dòng ổn định (khoá chống trùng và Pancake đọc theo thứ tự này).
	thu_tu = [d["ma"] for ma in sorted(bang) for d in bang[ma]]
	for ma in dict.fromkeys(thu_tu):
		if dem.get(ma):
			hang.append({"variation_id": ma, "quantity": dem[ma]})
	return hang, chiec_moi


def cho_web(bang):
	"""Bảng gửi trang khách: {mã bánh: [{"ma", "mau", "gia"}]}."""
	return {ma: [{"ma": d["ma"], "mau": d["mau"], "gia": int(d["gia"])} for d in ds] for ma, ds in (bang or {}).items()}


# ------------------------------------------------------------------ CHẠM HỆ

def doc_bang():
	"""Bảng màu theo mã bánh, đọc từ danh mục món. Khách vãng lai gọi nên dùng
	get_all (không soi quyền), chỉ đọc ba cột của món đang bán."""
	import frappe

	from vagabond.banh_web import khoa_banh
	from vagabond.kiem_banh import _tach_ten_size

	cot = ["item_code", "item_name", "standard_rate"]
	mon_mau = frappe.get_all("Item", filters={"item_name": ["like", "Chọn bánh màu%"], "disabled": 0},
		fields=cot, limit_page_length=0)
	theo_co = bang_theo_co(mon_mau)
	if not theo_co:
		return {}
	co_theo_ma = {}
	for khoa in BANH_CO_MAU:
		for x in frappe.get_all("Item", filters={"item_name": ["like", "%" + khoa + "%"], "disabled": 0},
				fields=cot, limit_page_length=0):
			if tach_mon_mau(x.get("item_name")):
				continue
			ten, co = _tach_ten_size(x.get("item_name"))
			if co and khoa_banh(ten) == khoa:
				co_theo_ma[x["item_code"]] = co
	return bang_theo_ma(co_theo_ma, theo_co)


def doc_bang_an_toan():
	"""Như doc_bang, đọc hỏng thì ghi lỗi và trả bảng rỗng: bánh vẫn đặt được,
	chỉ không có dòng màu (không để một lỗi phụ chặn đơn thường)."""
	import frappe

	try:
		return doc_bang()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được bảng màu bánh")
		return {}
