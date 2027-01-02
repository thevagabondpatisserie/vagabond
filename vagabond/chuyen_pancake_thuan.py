"""Chép đơn và ảnh còn nằm bên Pancake về ERP (anh Việt 01/01/2027: "pancake là dẹp rồi nha"). Phần THUẦN.

Đơn cũ giữ nguyên mã số, vào cùng sổ với đơn VGB (Vagabond So Don). Hai dạng lưu:
  - đơn còn phải giao hay còn phải thu: đổi sang đúng dạng của sổ đơn ERP (chuan), để sửa, thu tiền, in đều chạy như đơn VGB;
  - đơn đã giao đủ tiền, đã hoàn hay đã huỷ: giữ nguyên bản Pancake (nguyen), chỉ để đọc lại. Có người sửa thì lúc đó mới đổi dạng.
Tổng khách phải trả và số khách đã trả lấy theo Pancake tới từng đồng, không tính lại theo giá hôm nay."""

import datetime
import hashlib
import json

from vagabond import gia_pancake
from vagabond import so_don_erp_thuan as S

# 4, 5 đang hoàn, đã hoàn; 6, 7 đã huỷ, đã xoá; 16 đã thu tiền (coi như đã nhận).
TT_XONG = (S.TT_DA_NHAN, 4, 5, S.TT_HUY, S.TT_XOA, 16)
# Trạng thái riêng của Pancake (chờ hàng, đang đóng gói, chờ chuyển hàng...) không có bên ERP: đều là đơn đã chốt, chưa giao.
TT_DOI = {16: S.TT_DA_NHAN}
# Các khối nặng, không chỗ nào trong app đọc. Nhật ký sửa của một đơn có thể dài hơn cả đơn.
BO = ("histories", "activated_promotion_advances", "activated_combo_products", "link", "order_link", "link_confirm_order", "tracking_link")
KHOA = "cu_pancake"
# Đơn còn mở mà cả năm không ai đụng tới thì coi như bỏ.
NGAY_MO = 365
# Đơn đã giao lùi tới đây: còn phải soát, lập bù hoá đơn cho đơn quý 4/2026 và tháng 9 sau khi ngắt.
NGAY_LUI = 125


def _int(v):
	try:
		return int(float(v))
	except (TypeError, ValueError):
		return 0


def ma(o):
	"""Mã số của đơn bên Pancake, rỗng khi không phải mã số."""
	m = str((o or {}).get("id") or "").strip()
	return m if m.isdigit() and m.isascii() else ""


def da_xong(o):
	return _int(o.get("status")) in TT_XONG


def rong(o):
	"""Đơn nháp chưa có món, chưa có đồng nào."""
	return not (o.get("items") or []) and gia_pancake.tong_khach_tra(o) < 1 and not any(S.so(o.get(k)) for k in ("prepaid",) + S.O_TIEN)


def giu_nguyen(o):
	"""Đơn không còn việc gì: chỉ để đọc lại. Đơn đã giao mà khách còn nợ thì chưa xong, tiền về vẫn phải ghi."""
	return da_xong(o) and (_int(o.get("status")) not in (S.TT_DA_NHAN, 16) or gia_pancake.con_phai_thu(o) < 1)


def chu_ky(o):
	"""Dấu của những gì người đọc đơn quan tâm. Tiền ngân hàng không tính: ERP tự đọc sao kê."""
	sa = o.get("shipping_address") or {}
	mon = [[str((x.get("variation_info") or {}).get("display_id") or ""), S.so(x.get("quantity")), str(x.get("note_product") or "")]
		for x in o.get("items") or []]
	tien = [S._tron(o.get(k)) for k in S.O_TIEN if k != "transfer_money"]
	phan = [_int(o.get("status")), str(o.get("estimate_delivery_date") or "")[:19], S._tron(gia_pancake.tong_khach_tra(o)), mon,
		str(sa.get("full_address") or sa.get("address") or ""), str(sa.get("phone_number") or ""), str(o.get("bill_phone_number") or ""),
		str(o.get("note") or ""), str(o.get("note_print") or ""), [str((t or {}).get("name") or "") for t in o.get("tags") or [] if isinstance(t, dict)], tien]
	return hashlib.sha256(json.dumps(phan, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]


def gon(o):
	"""Bỏ các khối nặng, thêm dấu nguồn gốc. Mã hiện và mã hệ thống bên Pancake vẫn tìm ra đơn."""
	ra = {k: v for k, v in json.loads(json.dumps(o, default=str)).items() if k not in BO and k != KHOA}
	m = ma(o)
	ra[KHOA] = {"ma_hien": str(o.get("display_id") or m), "ma_he": str(o.get("system_id") or m), "luc": str(o.get("updated_at") or ""),
		"chu_ky": chu_ky(o), "nguyen": 1, "da_sua": 0}
	return ra


def ma_tim(o):
	"""Các mã khác của cùng đơn, cách nhau dấu phẩy, để tìm bằng find_in_set."""
	cu = o.get(KHOA) or {}
	return ",".join(sorted({x.upper().replace(",", "") for x in (cu.get("ma_hien") or "", cu.get("ma_he") or "") if x}))[:140]


def _dong(x, i):
	vi = dict(x.get("variation_info") or {})
	m = str(vi.get("display_id") or x.get("variation_id") or "").strip()
	sl, gia = S.so(x.get("quantity")), S._tron(vi.get("retail_price"))
	qua = bool(x.get("is_bonus_product"))
	giam, pt = (100, True) if qua else (S.so(x.get("discount_each_product")), gia_pancake.la_phan_tram(x))
	vi.update(id=m, display_id=m, product_id=m, name=vi.get("name") or m, retail_price=gia, images=vi.get("images") or [])
	return dict(x, id=i + 1, variation_id=m, product_id=m, quantity=int(sl) if sl == int(sl) else sl, discount_each_product=giam, is_discount_percent=pt,
		is_bonus_product=qua, note_product=str(x.get("note_product") or ""), variation_info=vi,
		total_discount=S._tron(gia_pancake.giam_moi_don_vi(gia, giam, pt) * sl))


def _khoan_pancake(o):
	"""[(số tiền, giờ Việt Nam)] các khoản ngân hàng mà chính Pancake đã ghi trên đơn và có giờ."""
	from vagabond.ngay_pancake import unix_tu_iso

	ra = []
	for g in gia_pancake.lich_su_thanh_toan(o):
		giay = unix_tu_iso(g["luc"]) if g["kieu"] != "onepay" else None
		if giay:
			ra.append((S._tron(g["tien"]), S.tu_unix_vn(giay)))
	return ra


def _pancake_da_ghi(g, khoan):
	"""Cùng số tiền VÀ cách nhau không quá 10 phút mới là cùng một khoản. Khách có thể chuyển hai lần cùng số tiền."""
	try:
		gio = datetime.datetime.strptime(str(g.get("gio") or "")[:19], "%Y-%m-%d %H:%M:%S")
	except ValueError:
		return False
	x = next((x for x in khoan if x[0] == S._tron(g["tien"]) and abs((x[1] - gio).total_seconds()) <= 600), None)
	if x:
		khoan.remove(x)
	return bool(x)


def chuan(o, gd=(), moc=""):
	"""Đơn dạng Pancake -> dạng sổ đơn ERP. gd: [{name, tien, luc, gio, ngay}] các dòng sao kê đã về mang mã đơn này.
	moc: giờ Việt Nam của bản đơn đang đọc. Tiền chuyển sau mốc mà Pancake chưa ghi thì là tiền thêm, không nằm trong số đã trả.

	Tiền ngân hàng ghi lại theo TÊN dòng sao kê của ERP: nhịp dò tiền thấy đúng các dòng đó thì không cộng lần nữa. Phần Pancake
	ghi là đã trả mà sao kê không thấy thì nằm ở ô Chuyển khoản, như khi Sales ghi tay."""
	o = json.loads(json.dumps(o))
	cu = dict(o.get(KHOA) or {}, nguyen=0)
	tong, tra = S._tron(gia_pancake.tong_khach_tra(o)), S._tron(gia_pancake.da_tra(o))
	# Bản thiếu ô tổng thì tính từ món: đừng coi là đơn 0 đồng.
	co_tong = any(o.get(k) not in (None, "") for k in ("total_price_after_sub_discount", "total_price"))
	tt = _int(o.get("status"))
	tt = TT_DOI.get(tt, tt if tt in S.TEN_TT else S.TT_XAC_NHAN)
	o.update(status=tt, status_name=S.TEN_TT[tt], shipping_fee=S._tron(gia_pancake.phi_thu_khach(o)))
	o["items"] = [_dong(x, i) for i, x in enumerate(x for x in o.get("items") or [] if S.so(x.get("quantity")) > 0)]
	ngan_hang = {g["name"]: S._tron(g["tien"]) for g in gd or [] if S._tron(g["tien"]) > 0}
	khac = sum(max(0, S._tron(o.get(k))) for k in S.O_TIEN if k != "transfer_money")
	khoan, sau, mo_ho = _khoan_pancake(o), 0, []
	for g in gd or []:
		v, moi = ngan_hang.get(g["name"]), S.sau_moc(g, moc)
		if not v or _pancake_da_ghi(g, khoan):
			continue
		sau += v if moi else 0
		if moi is None and moc:
			mo_ho.append(v)  # coi là khoản Pancake đã tính; cuối hàm mới xét có phải nhờ người xem không
	ck = max(0, tra - khac - (sum(ngan_hang.values()) - sau))
	cu.update(ck_chot=ck, moc=str(moc or "")[:19])
	o.update(bank_payments=ngan_hang, transfer_money=ck, tra_truoc=0,
		payment_purchase_histories=[{"type": "mbbank", "amount": ngan_hang[g["name"]], "date": str(g.get("luc") or ""), "result_code": "00",
			"transaction_id": g["name"]} for g in gd or [] if g["name"] in ngan_hang])
	o["total_discount"], o["surcharge"] = max(0, S._tron(o.get("total_discount"))), max(0, S._tron(o.get("surcharge")))
	S.tinh_tien(o)
	lech = o["total_price_after_sub_discount"] - tong
	if lech and co_tong:
		# Khách đã được báo số của Pancake: giữ đúng số đó, phần chênh vào giảm giá hay phụ thu của đơn.
		o["total_discount" if lech > 0 else "surcharge"] += abs(lech)
		S.tinh_tien(o)
		cu["lech"] = lech
	cu.pop("chua_ro", None)
	cu["mo"] = {"ds": mo_ho, "da": max(0, tra - khac - (sum(ngan_hang.values()) - sau - sum(mo_ho)))}
	if S.phai_hoi(mo_ho, cu["mo"]["da"], o["con_thu"]):
		cu["chua_ro"] = 1  # Việc cần làm của Kế toán đọc dấu này (cua_don.don_cho_soat)
	o[KHOA] = cu
	return o


def tim_cot(o):
	"""Các cột tìm của một đơn cũ giữ nguyên bản (đơn đã đổi dạng dùng so_don_erp_thuan.o_tim)."""
	return S.o_tim(dict(o, status=_int(o.get("status")), total_price_after_sub_discount=S._tron(gia_pancake.tong_khach_tra(o)),
		prepaid=S._tron(gia_pancake.da_tra(o))))


def viec(cu, moi):
	"""Gặp lại một đơn bên Pancake thì làm gì. cu: nội dung đang giữ trong ERP, None là chưa có.
	'them' chép mới, 'ghi' chép đè vì ERP chưa ai đụng, 'bao' hai bên cùng sửa nên người phải xem, '' là thôi."""
	if cu is None:
		return "them"
	d = cu.get(KHOA) or {}
	if str(moi.get("updated_at") or "") <= str(d.get("luc") or ""):
		return ""
	if not d.get("da_sua"):
		return "ghi"
	return "bao" if chu_ky(moi) != d.get("chu_ky") else ""


# ---------------------------------------------------------------- ảnh

def la_anh_pancake(url):
	u = str(url or "").strip().lower()
	return u.startswith("https://") and u.split("/")[2].endswith((".pancake.vn", ".pages.fm"))


def doi_anh(gia_tri, theo):
	"""Đổi địa chỉ ảnh Pancake trong một ô (một địa chỉ, hay danh sách JSON) theo {cũ: mới}. Trả (giá trị mới, số địa chỉ đã đổi)."""
	s = str(gia_tri or "")
	n = 0
	for cu in sorted((x for x in theo if x in s), key=len, reverse=True):
		n += s.count(cu)
		s = s.replace(cu, theo[cu])
	return s, n


def anh_trong(gia_tri):
	"""Các địa chỉ ảnh Pancake trong một ô."""
	import re

	return [u for u in re.findall(r"https://[^\s\"'\\,\]<>]+", str(gia_tri or "")) if la_anh_pancake(u)]


def tach_ma(gia_tri):
	"""Các mã món trong ô Mã hàng của thẻ Bánh (cách nhau bằng xuống dòng, dấu phẩy hay khoảng trắng)."""
	import re

	return [x for x in re.split(r"[\s,;]+", str(gia_tri or "")) if x]


# ---------------------------------------------------------------- mốc thời gian

def unix(luc):
	"""Giờ Việt Nam -> giây Unix mà API Pancake nhận."""
	return int((luc - S.VN - datetime.datetime(1970, 1, 1)).total_seconds())


def khuc(luc):
	"""Các khoảng phải chép, [(kiểu ngày, từ, tới, chi_mo)]. Chia nhỏ vì một lượt kéo chỉ lấy tối đa 1.000 đơn (kiem_banh.MAX_TRANG):
	5 ngày một khoảng. Khoảng theo ngày sửa nhặt nốt đơn chưa có ngày giao; lùi quá 30 ngày thì chỉ lấy đơn còn mở (chi_mo), để
	đơn khách hẹn để đó, chưa ghi ngày giao, không bị bỏ lại khi ngắt."""
	ngay = datetime.datetime(luc.year, luc.month, luc.day)

	def moc(a, b, buoc):
		ra = [ngay + datetime.timedelta(days=i) for i in range(a, b, buoc)]
		return list(zip(ra, ra[1:] + [ngay + datetime.timedelta(days=b)]))
	return ([("estimate_delivery_date", a, b, 0) for a, b in moc(-NGAY_LUI, 60, 5) + moc(60, 400, 85)]
		+ [("updated_at", a, b, 1) for a, b in moc(-NGAY_MO, -30, 5)] + [("updated_at", a, b, 0) for a, b in moc(-30, 1, 5)])
