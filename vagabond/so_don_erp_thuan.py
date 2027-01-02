"""Sổ đơn ERP thay sổ đơn Pancake (anh Việt 22/12/2026: "bỏ qua Pancake luôn"). Phần THUẦN.

Hơn ba mươi chỗ trong app hỏi, tạo, sửa đơn qua API đơn của Pancake: Vận đơn, Kiểm bánh, hoá đơn
bán, đơn huỷ, đơn web, đơn chat, đơn tặng, trang thành viên, mùa vụ. Thay từng chỗ thì mỗi chỗ một
kiểu. Ở đây ERP giữ đơn và trả lời ĐÚNG dạng dữ liệu Pancake trả, nên mọi chỗ đó chạy nguyên.

Dạng dữ liệu theo những gì đã đo trên API thật (ghi ở các tệp đọc đơn):
  - giờ là UTC không khai múi giờ (ngay_pancake.py);
  - total_price là tổng giá niêm yết, CHƯA trừ giảm, CHƯA gồm phí giao (don_hang._tong_pancake);
  - total_discount của dòng đã nhân số lượng; discount_each_product có thể là phần trăm (gia_pancake.py);
  - tiền ngân hàng tự về nằm ở bank_payments, tách với transfer_money (thanh_toan_web_thuan.py);
  - lúc ghi tags là số, lúc đọc là {id, name} (van_don._tach_the)."""

import datetime
import json
import re

from vagabond import gia_pancake, hang_tang_don
from vagabond.ma_don_chat import MAU_SO_DON

DT = "Vagabond So Don"
# VGB + yymm + E + 4 số: chữ E tách với đơn chat (D, ma_don_chat.py). Tháng luôn có chữ số 0 hoặc
# 1 nên không trùng mã bill tại quầy (ma_bill.CHU_SINH không có 0, 1, 2).
MAU_TEN = "VGB.YY..MM.E.####"
RE_MA = re.compile(MAU_SO_DON)

TT_MOI, TT_XAC_NHAN, TT_DA_GUI, TT_DA_NHAN, TT_HUY, TT_XOA = 0, 1, 2, 3, 6, 7
TEN_TT = {0: "new", 1: "submitted", 2: "shipped", 3: "delivered", 4: "returning", 5: "returned", 6: "canceled", 7: "removed"}
CHU_TT = {0: "Mới", 1: "Đã xác nhận", 2: "Đang giao", 3: "Đã nhận", 4: "Đang hoàn", 5: "Đã hoàn", 6: "Đã huỷ", 7: "Đã xoá"}
DA_HUY = (TT_HUY, TT_XOA)

# Khung giờ của trang đặt bánh: mã thẻ 83 (7h - 9h) tới 96 (20h - 22h).
THE_GIO = {83 + i: "%dh - %dh" % (7 + i, 9 + i) for i in range(14)}
RE_THE_GIO = re.compile(r"^\d{1,2}h\s*-\s*\d{1,2}h$")
RE_PHUONG = re.compile(r"(?:^|,)\s*((?:Phường|Xã|Đặc khu)\s+[^,]+)", re.IGNORECASE)
VN = datetime.timedelta(hours=7)

O_TIEN = ("cash", "transfer_money", "charged_by_onepay", "charged_by_card", "charged_by_momo", "charged_by_vnpay", "charged_by_qrpay")
O_CHU = ("bill_full_name", "bill_phone_number", "note", "note_print", "account_name", "estimate_delivery_date")
O_SO = ("shipping_fee", "partner_fee", "total_discount", "prepaid", "surcharge") + O_TIEN
O_CO = ("received_at_shop", "is_free_shipping")
O_SUA = O_CHU + O_SO + O_CO + ("account", "invoice_info_list", "shipping_address", "items", "tags", "status", "bank_payments",
	"payment_purchase_histories", "hang_tang")


class LoiDon(Exception):
	"""Đơn không nhận được: câu nói rõ phải sửa gì."""


class LoiQua(LoiDon):
	"""Món Sales đã chọn vừa được đổi sang quà mà lúc lập đơn không giữ được quà."""


def la_ma(ma):
	"""Mã này là đơn của sổ đơn ERP (không phải đơn Pancake)."""
	return bool(RE_MA.fullmatch(str(ma or "").strip().upper()))


def so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def _tron(v):
	return int(round(so(v)))


def vnd(v):
	return "{:,}".format(_tron(v)).replace(",", ".") + " đ"


def dang_bat(cong_tac, tu_ngay, hom_nay):
	"""Công tắc bật và đã tới ngày bắt đầu. Ngày trống là có hiệu lực ngay khi bật."""
	if str(cong_tac or 0) not in ("1", "True"):
		return False
	tu = str(tu_ngay or "")[:10]
	return not tu or str(hom_nay)[:10] >= tu


def utc_iso(luc_vn):
	"""Giờ Việt Nam (datetime) -> chuỗi như Pancake trả: UTC, không khai múi giờ."""
	return (luc_vn - VN).strftime("%Y-%m-%dT%H:%M:%S") if luc_vn else None


def tu_unix_vn(giay):
	return datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=int(so(giay))) + VN


# ---------------------------------------------------------------- nội dung đơn

def dong_mon(items, sp):
	"""Các dòng gửi lên {variation_id: mã món, quantity, ...} -> dòng như Pancake trả.
	sp: {mã: {ten, gia, anh}} đọc ở máy chủ; giá KHÔNG lấy từ bên gửi."""
	ra = []
	for i, x in enumerate(items or []):
		ma = str((x or {}).get("variation_id") or "").strip()
		mon = sp.get(ma)
		if not mon:
			raise LoiDon("Món %s không có hoặc đã ngừng bán trong ERP." % (ma or "(trống)"))
		sl = so(x.get("quantity"))
		if sl <= 0:
			raise LoiDon("Số lượng món %s phải lớn hơn 0." % mon["ten"])
		sl = int(sl) if sl == int(sl) else sl
		gia = _tron(mon["gia"])
		dong = {"id": i + 1, "variation_id": ma, "product_id": ma, "quantity": sl,
			"discount_each_product": so(x.get("discount_each_product")), "is_discount_percent": bool(x.get("is_discount_percent")),
			"is_bonus_product": bool(x.get("is_bonus_product")), "note_product": str(x.get("note_product") or ""),
			"variation_info": {"id": ma, "display_id": ma, "product_id": ma, "name": mon["ten"], "retail_price": gia,
				"images": [mon["anh"]] if mon.get("anh") else []}}
		if x.get("qua_cho"):
			dong["qua_cho"] = str(x["qua_cho"])
		dong["total_discount"] = _tron(gia_pancake.giam_moi_don_vi(gia, dong["discount_each_product"], dong["is_discount_percent"]) * sl)
		ra.append(dong)
	if not ra:
		raise LoiDon("Đơn chưa có món nào.")
	return ra


def giu_qua(items, cu):
	"""THUẦN (v1161). Dòng quà máy thêm (ô qua_cho giữ mã chương trình, xem qua_tang_don.py) không do màn sửa đơn quyết: màn
	không gửi lại hay đổi số thì quà vẫn còn nguyên, cua_don xét lại điều kiện ngay sau đó. Trả (dòng mua, dòng quà cũ): hai bên
	có giá riêng, quán sỉ được tặng đúng món đang mua thì món mua vẫn giá sỉ (Codex #1156)."""
	qua = [x for x in cu or [] if x.get("qua_cho")]
	la_qua = lambda x: bool((x or {}).get("is_bonus_product")) and any(str(x.get("variation_id") or "") == g["variation_id"] for g in qua)  # noqa: E731
	return [x for x in items or [] if not la_qua(x)], qua


def dat_qua(o, qua, sp):
	"""THUẦN. Đơn mang đúng các dòng quà này [(mã, số lượng, chương trình)], giảm 100 phần trăm nên khách không trả thêm.
	Món khách mua giữ nguyên từng dòng. Quà không đổi thì trả nguyên đơn."""
	mua = [x for x in o.get("items") or [] if not x.get("qua_cho")]
	cu = [(x["variation_id"], so(x["quantity"]), x["qua_cho"]) for x in o.get("items") or [] if x.get("qua_cho")]
	if sorted(cu) == sorted((m, so(sl), ct) for m, sl, ct in qua or []):
		return o
	moi = dong_mon([{"variation_id": m, "quantity": sl, "discount_each_product": 100, "is_discount_percent": True, "is_bonus_product": True,
		"qua_cho": ct} for m, sl, ct in qua], sp) if qua else []
	dau = max([int(so(x.get("id"))) for x in mua] or [0])
	return tinh_tien(dict(o, items=mua + [dict(x, id=dau + i + 1) for i, x in enumerate(moi)]))


def doi_the(tags, ten_the):
	"""Thẻ gửi lên là số (hoặc {id, name}) -> [{id, name}]. Số lạ thì bỏ: thẻ không tên không ai đọc được."""
	ra, da = [], set()
	for x in tags or []:
		ten, ma = "", x
		if isinstance(x, dict):
			ten, ma = str(x.get("name") or "").strip(), x.get("id")
		try:
			ma = int(ma)
		except (TypeError, ValueError):
			ma = 0
		ten = ten or ten_the.get(ma) or ""
		if ten and ten not in da:
			da.add(ten)
			ra.append({"id": ma, "name": ten})
	return ra


def the_gio_tu_moc(giao_vn):
	"""Mốc giao đúng đầu giờ, từ 7h tới 20h -> thẻ khung giờ hai tiếng. Còn lại rỗng."""
	if not giao_vn or giao_vn.minute or giao_vn.hour not in range(7, 21):
		return None
	ma = 83 + giao_vn.hour - 7
	return {"id": ma, "name": THE_GIO[ma]}


def tinh_tien(o):
	"""Ghi lại các ô tổng của đơn từ dòng món và ô tiền. MỘT nơi tính."""
	niem_yet = sum(so(x["variation_info"]["retail_price"]) * so(x["quantity"]) for x in o["items"])
	giam = sum(so(x.get("total_discount")) for x in o["items"]) + so(o.get("total_discount")) + so(o.get("giam_diem"))
	phai_tra = max(0, niem_yet - giam + so(o.get("shipping_fee")) + so(o.get("surcharge")))
	da_tra = max(so(o.get("tra_truoc")), sum(so(o.get(k)) for k in O_TIEN) + tu_ngan_hang(o))
	o.update({"total_price": _tron(niem_yet), "total_price_after_sub_discount": _tron(phai_tra), "prepaid": _tron(da_tra),
		# Đơn tặng giữ nguyên giá để xuất hoá đơn, nhưng không thu khách đồng nào.
		"con_thu": 0 if o.get("hang_tang") and da_tra <= 0.5 else _tron(max(0, phai_tra - da_tra))})
	return o


def phuong_tu_dia_chi(dc):
	m = RE_PHUONG.search(str(dc or ""))
	return m.group(1).strip() if m else ""


def ap_than(o, than, sp, ten_the, giao_vn=None):
	"""Áp phần gửi lên (tạo mới hoặc sửa) vào đơn. Ô không gửi thì giữ. Trả đơn mới, không sửa bản cũ."""
	o, than = json.loads(json.dumps(o or {})), than or {}
	for k in O_CHU:
		if k in than:
			o[k] = str(than[k] or "").strip()
	for k in O_SO:
		if k in than:
			o["tra_truoc" if k == "prepaid" else k] = max(0, _tron(than[k]))
	for k in O_CO:
		if k in than:
			o[k] = bool(than[k])
	for k in ("account", "invoice_info_list", "bank_payments", "payment_purchase_histories"):
		if k in than:
			o[k] = than[k]
	if "hang_tang" in than:
		try:
			o["hang_tang"] = hang_tang_don.sach(than["hang_tang"])
		except ValueError as e:
			raise LoiDon(str(e)) from None
	if "shipping_address" in than:
		sa = dict(o.get("shipping_address") or {}, **(than["shipping_address"] or {}))
		moi = (than["shipping_address"] or {})
		if not moi.get("commune_name") and ("full_address" in moi or "address" in moi):
			sa["commune_name"] = phuong_tu_dia_chi(sa.get("full_address") or sa.get("address"))
		o["shipping_address"] = sa
	if "items" in than:
		# Món đã có trong đơn giữ giá, tên lúc lên đơn: bảng giá đổi hay món ngừng bán không đổi đơn cũ.
		cu = {x["variation_id"]: {"ten": x["variation_info"]["name"], "gia": x["variation_info"]["retail_price"],
			"anh": (x["variation_info"].get("images") or [""])[0]} for x in o.get("items") or [] if not x.get("qua_cho")}
		mua, qua = giu_qua(than["items"], o.get("items"))
		mua = dong_mon(mua, dict(sp, **cu))
		o["items"] = mua + [dict(x, id=len(mua) + i + 1) for i, x in enumerate(qua)]
	if not o.get("items"):
		raise LoiDon("Đơn chưa có món nào.")
	if "tags" in than:
		o["tags"] = doi_the(than["tags"], ten_the)
	the = o.get("tags") or []
	if "estimate_delivery_date" in than and "tags" not in than:
		# Đổi giờ mà không gửi thẻ: thẻ khung giờ cũ không còn đúng.
		the = [x for x in the if not RE_THE_GIO.match(x["name"])]
	moc = the_gio_tu_moc(giao_vn)
	if moc and not any(RE_THE_GIO.match(x["name"]) for x in the):
		the = the + [moc]
	o["tags"] = the
	if "status" in than:
		tt = int(so(than["status"]))
		if tt not in TEN_TT:
			raise LoiDon("Trạng thái đơn %s không có." % than["status"])
		o["status"] = tt
	o.setdefault("status", TT_MOI)
	o["status_name"] = TEN_TT[o["status"]]
	if (o.get("cu_pancake") or {}).get("ck_chot"):
		# Người sửa bớt ô Chuyển khoản, hay sao kê cũ vừa về: phần giữ từ Pancake không thể lớn hơn ô đó.
		o["cu_pancake"]["ck_chot"] = min(so(o["cu_pancake"]["ck_chot"]), so(o.get("transfer_money")))
	return tinh_tien(o)


def thieu_gi(o, co_ngay):
	"""Ô bắt buộc của một đơn mới."""
	ra = []
	sa = o.get("shipping_address") or {}
	if not (o.get("bill_full_name") or sa.get("full_name")):
		ra.append("tên khách")
	if not re.sub(r"\D", "", str(o.get("bill_phone_number") or sa.get("phone_number") or "")):
		ra.append("số điện thoại")
	if not co_ngay:
		ra.append("ngày giao")
	return ra


def hien(ma, o, tao_vn, sua_vn):
	"""Đơn như API Pancake trả về cho các chỗ đang đọc. Phần khách trả bằng điểm (diem_don_thuan) gộp vào total_discount: hoá đơn,
	đơn đặt trước, đối soát đọc ô đó nên không chỗ nào sót; tien_diem chỉ để hiện riêng."""
	cu = o.get("cu_pancake")
	# Đơn lên từ hồi còn Pancake (chuyen_pancake.py): id vẫn là mã số cũ, mã khách cầm (WOO2749) và mã hệ thống giữ nguyên.
	hai_ma = {"display_id": str(cu.get("ma_hien") or ma), "system_id": str(cu.get("ma_he") or ma)} if cu else {"display_id": ma, "system_id": ma}
	if cu and cu.get("nguyen"):
		# Đơn đã giao hay đã huỷ từ bên đó: trả đúng bản Pancake, không đóng dấu so_don_erp vì các ô tổng chưa tính lại.
		return dict({k: v for k, v in o.items() if k != "cu_pancake"}, id=ma, inserted_at=utc_iso(tao_vn), updated_at=utc_iso(sua_vn),
			con_thu=_tron(gia_pancake.con_phai_thu(o)), **hai_ma)
	o = dict(o, tien_diem=_tron(o.get("giam_diem")), total_discount=_tron(so(o.get("total_discount")) + so(o.get("giam_diem"))))
	o.pop("giam_diem", None)
	o.pop("diem_cho_lai", None)
	if o.pop("cu_pancake", None):
		o["pancake_chot"] = {"ck": so(cu.get("ck_chot")), "moc": str(cu.get("moc") or ""), "mo": cu.get("mo") or {}, "chua_ro": int(cu.get("chua_ro") or 0)}  # ghi_ngan_hang, soat_moi đọc
	return dict(o, id=ma, **hai_ma, inserted_at=utc_iso(tao_vn), updated_at=utc_iso(sua_vn),
		so_don_erp=1, customer={"name": o.get("bill_full_name") or ""})


def o_tim(o):
	"""Các ô rút ra để tìm và lọc bằng SQL."""
	sa = o.get("shipping_address") or {}

	def chu_so(v):
		return re.sub(r"\D", "", str(v or ""))[-15:]
	return {"trang_thai": o["status"], "ten_khach": str(o.get("bill_full_name") or sa.get("full_name") or "")[:140],
		"sdt": chu_so(o.get("bill_phone_number")), "sdt_nhan": chu_so(sa.get("phone_number")),
		"phai_tra": o["total_price_after_sub_discount"], "da_tra": o["prepaid"]}


# ---------------------------------------------------------------- tiền chuyển khoản

def ghi_ngan_hang(o, gd):
	"""Ghi các dòng sao kê mang mã đơn vào bank_payments. gd: [{name, tien, luc}].
	Khoá theo tên dòng sao kê nên chạy lại không cộng hai lần. Trả thân PUT hoặc None khi đã đủ."""
	cu = dict(o.get("bank_payments") or {})
	moi = {g["name"]: _tron(g["tien"]) for g in gd or [] if _tron(g["tien"]) > 0}
	if not moi or all(cu.get(k) == v for k, v in moi.items()):
		return None
	them = sum(max(0, v - so(cu.get(k))) for k, v in moi.items())
	cu.update(moi)
	ls = [x for x in o.get("payment_purchase_histories") or [] if x.get("transaction_id") not in moi]
	ls += [{"type": "mbbank", "amount": moi[g["name"]], "date": str(g.get("luc") or ""), "result_code": "00", "transaction_id": g["name"]}
		for g in gd if g["name"] in moi]
	ra = {"bank_payments": cu, "payment_purchase_histories": ls}
	# Khoản đã ghi trước ở ô Chuyển khoản (Sales ghi tay, web ghi) nay sao kê báo về: chuyển sang phần sao
	# kê chứ không cộng thêm. Khách chuyển thêm ngoài mã đơn thì Sales ghi lại tổng ở Ghi đã trả.
	tay = so(o.get("transfer_money"))
	# Đơn cũ chép từ Pancake (v1350): phần "ck" trong ô Chuyển khoản là tiền Pancake đã nhận từ trước mốc "moc". Tiền chuyển SAU
	# mốc là lần trả mới của khách, không trừ vào phần đó; chuyển trước mốc mà sao kê về muộn thì chính là khoản đó. Không đủ
	# giờ để biết thì coi là khoản cũ (không cộng hai lần); thật sự mơ hồ (phai_hoi) thì cua_don ghi dấu cho Kế toán.
	chot = o.get("pancake_chot") or {}
	them_cu = sum(max(0, moi[g["name"]] - so((o.get("bank_payments") or {}).get(g["name"]))) for g in gd
		if g["name"] in moi and not sau_moc(g, chot.get("moc"))) if chot else 0
	bo = min(tay, them_cu)
	bo += min(max(0, tay - bo - max(0, so(chot.get("ck")) - bo)), them - them_cu)
	if bo > 0:
		ra["transfer_money"] = _tron(tay - bo)
	return ra


def sau_moc(g, moc):
	"""Khách chuyển dòng sao kê này sau mốc (giờ của bản đơn Pancake mà ERP đã chép) hay không. None là không đủ giờ để biết.
	gio: giờ giao dịch ngân hàng ghi, rỗng khi sao kê chỉ có ngày. ngay: ngày giao dịch. luc: lúc dòng vào ERP, chỉ chứng minh
	được là KHÔNG muộn hơn lúc đó: sao kê về muộn không phải tiền mới."""
	moc = str(moc or "")[:19]
	if not moc:
		return None
	if g.get("gio"):
		return str(g["gio"])[:19] > moc
	if g.get("luc") and str(g["luc"])[:19] <= moc:
		return False
	ngay = str(g.get("ngay") or "")[:10]
	return None if not ngay or ngay == moc[:10] else ngay > moc[:10]


def phai_hoi(ds, da_ghi, no):
	"""Các dòng sao kê không đủ giờ (máy đang coi là khoản cọc cũ) có phải nhờ người xem hay không. Anh Việt 01/01/2027: máy tự
	lo loại này, không báo từng đơn. ds: số tiền từng dòng. da_ghi: phần chuyển khoản Pancake đã ghi mà chưa thấy trên sao kê
	có giờ. no: đơn còn thiếu bao nhiêu sau khi coi các dòng này là khoản cũ.

	Máy tự kết luận khi đơn không còn nợ, khi Pancake chưa ghi khoản nào (cả dòng là tiền thật, đã tính đủ), hay khi dòng nằm gọn
	trong số Pancake đã ghi: cùng ngày, không lớn hơn khoản đó. Chỉ hỏi khi còn nợ mà tiền về nhiều hơn số Pancake ghi, hoặc
	tiền về đúng bằng số còn thiếu: cọc một nửa rồi trả nốt nửa kia trong cùng ngày."""
	ds = [_tron(v) for v in ds if _tron(v) > 0]
	no, da_ghi = _tron(no), _tron(da_ghi)
	return bool(ds) and no > 0 and da_ghi > 0 and (sum(ds) > da_ghi or sum(ds) == no or no in ds)


def soat_moi(o, gd):
	"""Các dòng vừa về đơn cũ đổi sổ theo dõi thế nào: {mo, chua_ro} để cua_don.sua ghi vào đơn, None là không có gì đổi.
	mo = {"ds": tiền các dòng thiếu giờ chưa ai xác nhận, "da": phần chuyển khoản Pancake đã ghi mà chưa dòng có giờ nào giải thích}.
	Giữ qua các lượt quét: hai dòng về hai lượt phải ra cùng kết luận với hai dòng về cùng lượt (Codex #1467)."""
	chot, co = o.get("pancake_chot") or {}, o.get("bank_payments") or {}
	than = ghi_ngan_hang(o, gd)
	if not chot or not than:
		return None
	moi = [(_tron(g["tien"]), sau_moc(g, chot.get("moc"))) for g in gd if g["name"] not in co and _tron(g["tien"]) > 0]
	tay, mo = so(o.get("transfer_money")), chot.get("mo") or {}
	cu, them = list(mo.get("ds") or []), [v for v, s in moi if s is None]
	# Ô Chuyển khoản có thể vừa được sửa thấp xuống: không coi Pancake đã ghi nhiều hơn phần còn trên đơn cộng phần đã trừ.
	da = max(0, min(so(mo["da"]) if "da" in mo else so(chot.get("ck")), tay + sum(cu)) - sum(v for v, s in moi if s is False))
	tang = sum(max(0, so(v) - so(co.get(k))) for k, v in than["bank_payments"].items())
	no = so(o.get("con_thu")) - tang + tay - so(than.get("transfer_money", tay))
	# Lượt nào cũng xét lại từ đầu trên mọi dòng đang giữ: kết luận chỉ theo tiền đã về, không theo thứ tự về.
	return {"mo": {"ds": cu + them, "da": _tron(da)}, "chua_ro": int(phai_hoi(cu + them, da, no))}


def tu_ngan_hang(o):
	"""Tiền sao kê đã báo về cho đơn."""
	return _tron(sum(so(v) for v in ((o or {}).get("bank_payments") or {}).values()))


def tach_duong(url, goc):
	"""URL API Pancake -> (loại, mã đơn). Loại: 'ds' danh sách đơn, 'don' một đơn, '' không phải đơn."""
	duong = str(url or "")
	if not duong.startswith(goc):
		return "", ""
	m = re.match(r"^/shops/[^/]*/orders(?:/([^/?]+))?/?$", duong[len(goc):])
	if not m:
		return "", ""
	return ("don", m.group(1)) if m.group(1) and m.group(1) != "payment_qr" else (("ds", "") if not m.group(1) else ("", ""))


def ma_so_trong(mo_ta):
	"""Các đơn mang mã số (đơn cũ thời Pancake) ghi trong nội dung chuyển khoản, dạng S<shop>O<số đơn>T."""
	return set(re.findall(r"S\d+O(\d+)T", str(mo_ta or ""), re.IGNORECASE))


def nhieu_ma(mo_ta):
	"""Nội dung chuyển khoản mang mã của hai đơn trở lên, mã VGB hay mã số: không biết chia cho đơn nào, người đối soát tay."""
	vgb = {m.upper() for m in re.findall(r"(?<![0-9A-Za-z])" + RE_MA.pattern + r"(?![0-9A-Za-z])", str(mo_ta or ""), re.IGNORECASE)}
	return len(vgb | ma_so_trong(mo_ta)) > 1


def doi_chu(cau):
	"""Câu báo viết cho đơn Pancake, dùng lại cho đơn nằm ở sổ đơn ERP."""
	s = str(cau or "")
	for a, b in (("trên Pancake POS", "trong ERP"), ("trên Pancake", "trong ERP"), ("bên Pancake", "trong ERP"), ("sang Pancake", "sang ERP"), ("Pancake", "ERP")):
		s = s.replace(a, b)
	return s


def gop_trang(erp, xa, trang):
	"""Đơn ERP đứng ở trang 1, trước đơn Pancake. Các chỗ đọc dừng khi một trang chưa đủ 100 đơn:
	trang 1 dài hơn 100 thì họ hỏi trang 2, trang đó chỉ còn đơn Pancake."""
	return (list(erp) if int(trang or 1) == 1 else []) + list(xa or [])
