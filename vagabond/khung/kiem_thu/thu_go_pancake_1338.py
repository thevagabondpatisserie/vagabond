"""v1350 Gỡ hẳn Pancake (anh Việt 01/01/2027: "pancake là dẹp rồi nha, huỷ luồng nào liên quan đến pancake đi").

Ca chốt:
  - không chỗ nào tự gọi máy chủ Pancake, trừ việc chép một lần và ba kênh chat anh giữ lại;
  - màn hình, máy chủ không còn nút hay công tắc đưa đơn, món quay lại Pancake;
  - đơn cũ chép về: giữ số, giữ từng đồng khách phải trả và đã trả; sao kê về sau không cộng hai lần;
  - chép lại không đè đơn ERP đã sửa; đơn mã số chỉ là đơn ERP khi CÓ trong sổ.
Dữ liệu giả. Ghi vào cơ sở dữ liệu thật ở kiem_that/thu_go_pancake_1338."""

import itertools
import ast
import datetime
import json
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import chuyen_pancake_thuan as T  # noqa: E402
from vagabond import gia_pancake  # noqa: E402
from vagabond import don_erp_thuan as E
from vagabond import so_don_erp_thuan as S  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
# Chat TikTok, Zalo cá nhân, Zalo riêng, Zalo giám đốc còn đi qua Pancake (anh chốt 01/01/2027); chuyen_pancake chép một lần.
DUOC_GOI = {"chuyen_pancake.py", "chuyen_pancake_thuan.py", "pancake_tin.py", "pancake_tin_thuan.py", "zalo_gd.py", "zalo_gd_thuan.py"}


def _loi_goi(cay):
	for n in ast.walk(cay):
		if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "post", "put", "delete", "patch", "request"):
			if any(isinstance(x, ast.Name) and x.id == "PANCAKE" for a in list(n.args) + [k.value for k in n.keywords] for x in ast.walk(a)):
				yield n


def _qua_cua(n):
	goc = ast.unparse(n.func.value)
	return goc in ("cua_don.qua(requests)", "_mang()", "mang or _mang()")


@ca("v1350 một cửa: mọi câu hỏi đơn đi qua cua_don; ngoài việc chép một lần và kênh chat thì không nơi nào gọi Pancake")
def _mot_cua():
	sot, khac = [], []
	for p in sorted(GOC.glob("*.py")):
		if p.name in DUOC_GOI:
			continue
		chu = p.read_text(encoding="utf-8")
		cay = ast.parse(chu)
		doc = {id(x.value) for x in ast.walk(cay) if isinstance(x, ast.Expr)}
		for n in _loi_goi(cay):
			if not _qua_cua(n) or "/orders" not in ast.unparse(n.args[0]):
				sot.append("%s:%s" % (p.name, n.lineno))
		for x in ast.walk(cay):
			if isinstance(x, ast.Constant) and isinstance(x.value, str) and id(x) not in doc and ("pages.fm" in x.value or "pancake.vn" in x.value) and p.name != "lib.py":
				khac.append("%s:%s" % (p.name, x.lineno))
	la("gọi thẳng", sot, [])
	la("địa chỉ Pancake viết rời", khac, [])
	dung("phép dò bắt được lời gọi thẳng", not _qua_cua(next(_loi_goi(ast.parse("requests.get('%s/orders' % PANCAKE)")))))
	for ten in ("van_don.py", "kiem_banh.py"):
		ham = next(n for n in ast.walk(ast.parse((GOC / ten).read_text(encoding="utf-8"))) if isinstance(n, ast.FunctionDef) and n.name == "_mang")
		dung(ten + ": _mang là cửa đơn", "cua_don.qua(requests)" in ast.unparse(ham))


@ca("v1350 không còn nút, công tắc, hàm nào đưa món hay đơn sang Pancake")
def _het_nut():
	js = "\n".join(p.read_text(encoding="utf-8") for p in sorted((GOC / "public/js/bep").glob("*.js")))
	for x in ("day_sang_pancake", "kiem_ma_tren_pancake", "'bo_pancake'", "pancake_doc_cu", "sua_don_pancake", "len_don_erp", "Đồng bộ Pancake", "Lên đơn Pancake", "trên Pancake POS",
			"trong Pancake POS", "Sang Pancake"):
		dung("màn còn " + x, x not in js)
	from vagabond import hop_thu_thuan as ht

	for o in ("bo_pancake", "bo_pancake_tu", "pancake_doc_cu", "don_ve_erp", "len_don_erp", "sua_don_pancake"):
		ghi, loi = ht.kiem_ket_noi({o: 0})
		la("màn cũ còn mở gửi %s thì không ghi" % o, (ghi, bool(loi)), ({}, True))
	for ten in ("pancake_admin.py", "pancake_sp.py", "web_dong_bo.py"):
		dung(ten + " đã gỡ", not (GOC / ten).exists())


@ca("v1350 ảnh bánh: trang đặt bánh không trỏ về kho ảnh Pancake")
def _anh_web():
	con = [str(p.relative_to(GOC)) for g in ("public/web_vue/**/*.js", "public/web_order/*.js", "www/**/*.html", "trang/*.html", "www/**/*.py") for p in GOC.glob(g)
		if "content.pancake.vn" in p.read_text(encoding="utf-8")]
	la("còn", con, [])


def _dong(ma, sl, gia, giam=0, pt=False, qua=False):
	return {"quantity": sl, "discount_each_product": giam, "is_discount_percent": pt, "is_bonus_product": qua, "variation_info": {"display_id": ma, "name": "Bánh " + ma,
		"retail_price": gia}, "note_product": ""}


def _don(**k):
	return dict({"id": 900001, "display_id": None, "status": 1, "items": [_dong("BT01", 2, 300000, 10, True), _dong("BT02", 1, 50000, qua=True)], "shipping_fee": 30000,
		"total_discount": 20000, "surcharge": 0, "cash": 0, "transfer_money": 200000, "bill_full_name": "Khách Mẫu", "bill_phone_number": "0900000001", "updated_at": "2026-12-30T03:00:00",
		"inserted_at": "2026-12-29T03:00:00", "estimate_delivery_date": "2027-01-05T03:00:00", "histories": [1] * 50, "shipping_address": {"full_address": "1 Đường Giả"},
		"customer_pay_fee": True}, **k)


@ca("v1350 chép đơn: giữ số đơn, giữ tới từng đồng tiền khách phải trả và đã trả, món tặng vẫn 0 đ")
def _tien():
	def co(tong, **k):
		return _don(total_price=tong, total_price_after_sub_discount=tong, **k)
	for ten, o, tong, tra in (("giảm phần trăm, quà, giảm cấp đơn", co(550000), 550000, 200000), ("phụ thu", co(565000, surcharge=15000), 565000, 200000),
			("miễn phí giao", co(520000, is_free_shipping=True), 520000, 200000), ("trả đủ tiền mặt", co(550000, cash=550000, transfer_money=0), 550000, 550000),
			("chưa trả", co(550000, transfer_money=0), 550000, 0), ("Pancake báo khách số thấp hơn", co(545000), 545000, 200000), ("Pancake báo khách số cao hơn", co(560000), 560000, 200000),
			("giảm hết", co(0, transfer_money=0), 0, 0), ("bản thiếu ô tổng thì tính từ món", _don(), 550000, 200000)):
		m = T.chuan(T.gon(o), [])
		la(ten, (str(m["id"]), m["total_price_after_sub_discount"], S._tron(gia_pancake.tong_khach_tra(m)), S._tron(gia_pancake.da_tra(m))), ("900001", tong, tong, tra))
		la(ten + ": quà 0 đ", [(x["variation_id"], x["is_bonus_product"]) for x in m["items"]], [("BT01", False), ("BT02", True)])
	dung("bỏ nhật ký nặng", "histories" not in T.gon(_don()))


@ca("v1350 chép đơn: tiền sao kê đã có trong ERP không cộng lần nữa, phần còn lại ở ô Chuyển khoản")
def _sao_ke():
	m = T.chuan(T.gon(_don()), [{"name": "BT-GIA-1", "tien": 150000, "luc": "2026-12-30 09:00:00"}])
	la("tách", (m["bank_payments"], m["transfer_money"], S._tron(gia_pancake.da_tra(m))), ({"BT-GIA-1": 150000}, 50000, 200000))
	la("sao kê đủ", T.chuan(T.gon(_don()), [{"name": "BT-GIA-1", "tien": 200000, "luc": ""}])["transfer_money"], 0)


@ca("v1350 gặp lại đơn bên Pancake: chưa ai sửa ở ERP thì theo, ERP đã sửa thì chỉ báo, lượt cũ thì thôi")
def _viec():
	o = _don()
	cu = T.gon(o)
	sua = json.loads(json.dumps(cu))
	sua[T.KHOA]["da_sua"] = 1
	moi = _don(updated_at="2026-12-31T03:00:00", note="đổi giờ")
	chi_tien = _don(updated_at="2026-12-31T03:00:00", transfer_money=570000)
	la("bảng", [T.viec(None, o), T.viec(cu, o), T.viec(cu, moi), T.viec(sua, moi), T.viec(sua, chi_tien)], ["them", "", "ghi", "bao", ""])


@ca("v1350 mã số: chỉ là đơn ERP khi có trong sổ; lúc còn chép thì chưa; mã QR giữ dạng mà mọi chỗ khớp tiền đang đọc")
def _ma_so():
	from vagabond import cua_don as C

	def chay(cd, trong_so, ma):
		with um.patch.object(C.frappe, "local", types.SimpleNamespace(vgb_cua_don=cd, vgb_don_cu=None)), \
				um.patch.object(C.frappe, "db", types.SimpleNamespace(sql=lambda *a, **k: [(x,) for x in trong_so])), um.patch.object(C, "nowdate", lambda: "2027-01-01"):
			return C.la_ma(ma)
	xong, dang = {"bo_pancake": "1", "pancake_doc_cu": "0"}, {"bo_pancake": "1", "pancake_doc_cu": "1"}
	la("bảng", [chay(xong, ["900001"], "900001"), chay(xong, ["900001"], "900002"), chay(dang, ["900001"], "900001"), chay(dang, [], "VGB2701E0001"), chay(xong, [], ""), chay(xong, ["900001"], "DW-900001")],
		[True, False, False, True, False, False])
	with um.patch("vagabond.lib.cfg", lambda: types.SimpleNamespace(pancake_shop_id="77"), create=True):
		la("nội dung chuyển khoản", (C.noi_dung_ck("900001"), C.noi_dung_ck("vgb2701e0001")), ("S77O900001T", "VGB2701E0001"))


@ca("v1350 khoảng chép: phủ kín từ 125 ngày trước tới 400 ngày sau, không hở ngày nào")
def _khuc():
	k = T.khuc(datetime.datetime(2027, 1, 1, 10))
	giao = [(a, b) for kieu, a, b, _m in k if kieu == "estimate_delivery_date"]
	la("liền mạch", [x[1] for x in giao[:-1]], [x[0] for x in giao[1:]])
	la("hai đầu", ((giao[0][0] - datetime.datetime(2027, 1, 1)).days, (giao[-1][1] - datetime.datetime(2027, 1, 1)).days), (-125, 400))
	sua = [(a, b) for kieu, a, b, _m in k if kieu == "updated_at"]
	mo = [(a, b) for kieu, a, b, m in k if m]
	la("đơn còn mở: lùi đủ một năm, liền với khoảng 30 ngày gần đây", ((datetime.datetime(2027, 1, 1) - mo[0][0]).days, [x[1] for x in sua[:-1]] == [x[0] for x in sua[1:]], mo == sua[:len(mo)]), (365, True, True))
	dung("khoảng theo ngày sửa phủ tới hết hôm nay", sua[-1][1] >= datetime.datetime(2027, 1, 2))
	la("giờ Việt Nam sang Unix", T.unix(datetime.datetime(1970, 1, 1, 7)), 0)


@ca("v1350 một lần chuyển ghi hai đơn, mã số hay VGB: không tự chia, mọi chỗ đọc cùng một phép")
def _hai_ma():
	from vagabond import chiem_sao_ke

	for cau in ("S77O900001T TCVAC345", "VGB2701E0001 TCVAC345"):
		la("đơn với bill quầy: " + cau, chiem_sao_ke.ghi_nhieu_ma(cau), True)
	for cau, mong in (("S77O900001T1 S77O900002T2", True), ("S77O900001T1 VGB2701E0001", True), ("CK S77O900001T121 S77O900001T121", False), ("S77O900001T1 WOO2749", False), ("VGB2701E0001", False), ("", False)):
		la(cau or "trống", (S.nhieu_ma(cau), chiem_sao_ke.ghi_nhieu_ma(cau)), (mong, mong))


@ca("v1350 đơn cũ đã trả trước: tiền chuyển sau mốc chép luôn cộng thêm (đủ, một phần, dư, nhiều đợt, đúng bằng cọc); khoản cũ về muộn không cộng hai lần; đơn VGB giữ luật cũ")
def _tra_them():
	# Đi đúng đường thật: chuan lúc chép, hien như cua_don.doc trả, ghi_ngan_hang, rồi ap_than như cua_don.sua.
	TRUOC, SAU, MOC = "2026-12-30 09:00:00", "2027-01-02 09:00:00", "2026-12-30 10:00:00"
	luc = datetime.datetime(2027, 1, 1)

	def chay(coc, *dot, san=(), tay=None, **k):
		o = T.chuan(T.gon(_don(total_price=550000, total_price_after_sub_discount=550000, transfer_money=coc, **k)), list(san), MOC)
		if tay is not None:
			o = S.ap_than(o, {"transfer_money": tay}, {}, {})
		gd = list(san)
		for n, tien, gio in dot:
			gd.append({"name": n, "tien": tien, "luc": SAU, "gio": gio if len(gio) > 10 else "", "ngay": gio[:10]})
			for _ in range(2):
				than = S.ghi_ngan_hang(S.hien("900001", o, luc, luc), gd)
				o = S.ap_than(o, than, {}, {}) if than else o
		return o["prepaid"], o["con_thu"]
	la("trả nốt", chay(100000, ("G1", 450000, SAU)), (550000, 0))
	la("trả một phần", chay(100000, ("G1", 150000, SAU)), (250000, 300000))
	la("trả hai đợt", chay(100000, ("G1", 150000, SAU), ("G2", 300000, SAU)), (550000, 0))
	la("trả dư", chay(100000, ("G1", 500000, SAU)), (600000, 0))
	la("nửa còn lại đúng bằng nửa đã cọc", chay(275000, ("G1", 275000, SAU)), (550000, 0))
	la("khoản cọc về sao kê muộn", chay(100000, ("G1", 100000, TRUOC)), (100000, 450000))
	la("cọc về muộn rồi trả nốt", chay(100000, ("G1", 100000, TRUOC), ("G2", 450000, SAU)), (550000, 0))
	la("Sales ghi tay khoản mới, sao kê báo sau", chay(100000, ("G1", 150000, SAU), tay=250000), (250000, 300000))
	moi = {"name": "G0", "tien": 150000, "luc": SAU, "gio": SAU}
	la("tiền mới tới trước lượt chép, Pancake chưa ghi", chay(100000, san=[moi]), (250000, 300000))
	lich = [{"type": "mbbank", "amount": 150000, "result_code": "00", "date": "2027-01-02T02:03:00"}]  # 09:03 giờ Việt Nam
	la("Pancake đã ghi đúng khoản đó: cùng số tiền, cùng lúc", chay(0, san=[moi], bank_payments={"MBB_1": 150000}, prepaid=150000, payment_purchase_histories=lich), (150000, 400000))
	la("cọc 150.000 Pancake ghi, sao kê không thấy, khách chuyển thêm đúng 150.000", chay(0, san=[moi], bank_payments={"MBB_1": 150000}, prepaid=150000,
		payment_purchase_histories=[dict(lich[0], date="2026-12-30T02:00:00")]), (300000, 250000))
	la("sao kê chỉ có ngày: ngày sau mốc là tiền mới", chay(100000, ("G1", 150000, SAU[:10])), (250000, 300000))
	la("sao kê chỉ có ngày: ngày trước mốc về muộn là cọc cũ", chay(100000, ("G1", 100000, "2026-12-29")), (100000, 450000))
	la("sao kê chỉ có ngày, cùng ngày mốc: không cộng hai lần", chay(100000, ("G1", 100000, MOC[:10])), (100000, 450000))
	la("sao kê trước mốc là tiền Pancake đã tính", chay(100000, san=[dict(moi, tien=100000, gio=TRUOC)]), (100000, 450000))
	dong = lambda **k: [dict({"name": "G1", "tien": 100000, "luc": SAU}, **k)]  # noqa: E731
	don = S.hien("900001", T.chuan(T.gon(_don(transfer_money=100000)), [], MOC), luc, luc)
	# v1389: thiếu giờ chưa đủ để nhờ người; cọc 100.000, đơn 550.000.
	hoi = lambda o, gd: bool((S.soat_moi(o, gd) or {}).get("chua_ro"))  # noqa: E731
	o_mo = {"ngay": MOC[:10]}
	for ten, tien, k, mong in (("đúng bằng khoản cọc", 100000, o_mo, False), ("nhỏ hơn khoản cọc", 70000, o_mo, False), ("không có cả ngày, đúng khoản cọc", 100000, {}, False),
			("nhiều hơn khoản cọc mà đơn vẫn còn nợ", 150000, o_mo, True), ("nhiều hơn nhưng ngày sau mốc là tiền mới", 150000, {"ngay": SAU[:10]}, False),
			("nhiều hơn nhưng có giờ", 150000, {"gio": TRUOC}, False), ("đủ cả đơn", 550000, o_mo, False)):
		la("dòng về sau, " + ten, hoi(don, dong(tien=tien, **k)), mong)
		la("lúc chép, " + ten, bool(T.chuan(T.gon(_don(transfer_money=100000)), dong(tien=tien, **k), MOC)[T.KHOA].get("chua_ro")), mong)
	nua = S.hien("900001", T.chuan(T.gon(_don(transfer_money=275000)), [], MOC), luc, luc)
	la("cọc một nửa, tiền về đúng nửa còn thiếu: phải hỏi", (hoi(nua, dong(tien=275000, **o_mo)),
		T.chuan(T.gon(_don(transfer_money=275000)), dong(tien=275000, **o_mo), MOC)[T.KHOA].get("chua_ro")), (True, 1))
	la("hai dòng nửa và nửa: đã đủ tiền, thôi", T.chuan(T.gon(_don(transfer_money=275000)), dong(tien=275000, **o_mo) + [dict(dong(tien=275000, **o_mo)[0], name="G2")], MOC)[T.KHOA].get("chua_ro"), None)
	# Codex #1467: về từng lượt phải ra cùng kết luận với về một lượt, và với lúc chép đã có sẵn.
	def tung_luot(coc, *dot, **sua):
		"""Như cua_don: ghi từng lượt, sổ theo dõi nằm trong đơn. Trả (còn thu, dấu) sau mỗi lượt."""
		o, gd, ra = T.chuan(T.gon(_don(transfer_money=coc)), [], MOC), [], []
		for i, x in enumerate(dot):
			if x == "xac_nhan":
				than = {"transfer_money": sua["tay"]}
				moi = E.da_soat(than)
			else:
				gd += [dict(dong(tien=v, **k)[0], name="D%d_%d" % (i, j)) for j, (v, k) in enumerate(x)]
				h = S.hien("900001", o, luc, luc)
				than, moi = S.ghi_ngan_hang(h, gd), S.soat_moi(h, gd)
			o = S.ap_than(o, than, {}, {})
			o[T.KHOA].update(moi)
			ra.append((o["con_thu"], o[T.KHOA]["chua_ro"]))
		return ra
	mot = (100000, o_mo)
	la("hai dòng về hai lượt", tung_luot(350000, [mot], [mot]), [(200000, 0), (200000, 1)])
	la("hai dòng về một lượt", tung_luot(350000, [mot, mot]), [(200000, 1)])
	la("hai dòng có sẵn lúc chép", T.chuan(T.gon(_don(transfer_money=350000)), [dict(dong(**o_mo)[0], name=n, tien=100000) for n in "AB"], MOC)[T.KHOA].get("chua_ro"), 1)
	la("dòng thứ hai có giờ trước mốc: phần cọc còn lại ít hơn dòng thiếu giờ", tung_luot(350000, [(300000, {"gio": TRUOC})], [mot]), [(200000, 0), (150000, 1)])
	la("cọc về trễ và dòng thiếu giờ trong cùng một lượt", tung_luot(350000, [(300000, {"gio": TRUOC}), mot]), [(150000, 1)])
	la("ba lượt mới đủ số còn thiếu", tung_luot(350000, [(60000, o_mo)], [(60000, o_mo)], [(80000, o_mo)]), [(200000, 0), (200000, 0), (200000, 1)])
	la("đã xác nhận nhiều hơn số Pancake ghi: dòng về sau nằm trong số đó thì thôi", tung_luot(100000, [(150000, o_mo)], "xac_nhan", [(200000, o_mo)], tay=250000), [(400000, 1), (150000, 0), (150000, 0)])
	la("đã xác nhận, dòng về sau đúng bằng số còn thiếu: lại phải hỏi", tung_luot(100000, [(150000, o_mo)], "xac_nhan", [(150000, o_mo)], tay=250000)[-1], (150000, 1))
	# Mọi thứ tự, mọi cách chia lượt của cùng các dòng tiền phải ra cùng số còn thu và cùng dấu.
	cot = {"gio": TRUOC}, o_mo, {"gio": SAU}
	for coc, bo in ((350000, ((100000, 1), (300000, 0))), (350000, ((100000, 1), (100000, 1), (300000, 0))), (275000, ((275000, 1), (100000, 2))),
			(350000, ((100000, 1), (100000, 2))), (100000, ((150000, 1), (50000, 2), (100000, 0))), (200000, ((60000, 1), (80000, 1), (90000, 2)))):
		ra = set()
		for tt in set(itertools.permutations([(v, i) for v, i in bo])):
			dong_tt = [(v, cot[i]) for v, i in tt]
			for cat in range(len(tt)):
				ra.add(tung_luot(coc, *[x for x in (dong_tt[:cat], dong_tt[cat:]) if x])[-1])
			ra.add(tung_luot(coc, *[[x] for x in dong_tt])[-1])
		la("không theo thứ tự, cọc %s, %s" % (coc, bo), len(ra), 1)
	la("dòng thiếu giờ về trước, cọc có giờ về sau", tung_luot(350000, [mot], [(300000, {"gio": TRUOC})]), [(200000, 0), (150000, 1)])
	la("cọc một nửa, dòng bằng nửa còn lại, rồi khách trả thêm: trả nốt rồi thì không trả nữa, dòng kia là cọc", tung_luot(275000, [(275000, o_mo)], [(100000, {"gio": SAU})]), [(275000, 1), (175000, 0)])
	la("đã có dấu thì tiền mới về không làm mất dấu", tung_luot(100000, [(150000, o_mo)], [(50000, {"gio": SAU})]), [(400000, 1), (350000, 1)])
	la("đã xác nhận rồi thì dòng cũ thôi tính, dòng mới nằm trong số vừa ghi", tung_luot(100000, [(150000, o_mo)], "xac_nhan", [(100000, o_mo)], tay=100000), [(400000, 1), (300000, 0), (300000, 0)])
	la("hai dòng nhỏ gộp lại đúng số còn thiếu", S.phai_hoi([100000, 175000], 275000, 275000), True)
	la("Pancake chưa ghi khoản nào: dòng đã tính đủ, không hỏi", T.chuan(T.gon(_don(transfer_money=0)), dong(tien=150000, **o_mo), MOC)[T.KHOA].get("chua_ro"), None)
	la("đơn đã trả đủ từ Pancake, sao kê thiếu giờ đúng số đó: không hỏi", T.chuan(T.gon(_don(transfer_money=550000)), dong(tien=550000, **o_mo), MOC)[T.KHOA].get("chua_ro"), None)
	la("quẹt thẻ một phần, chuyển khoản một phần, đủ tiền: không hỏi", T.chuan(T.gon(_don(transfer_money=200000, charged_by_card=350000)), dong(tien=200000, **o_mo), MOC)[T.KHOA].get("chua_ro"), None)
	vgb = {"transfer_money": 100000, "con_thu": 230000, "bank_payments": {}}
	la("đơn VGB", S.ghi_ngan_hang(S.hien("VGB2701E0001", vgb, luc, luc), [{"name": "G1", "tien": 230000}])["transfer_money"], 0)


@ca("v1350 đơn đã giao còn nợ thì vẫn dò tiền; đã giao đủ tiền, đã hoàn, đã huỷ thì chỉ giữ để đọc")
def _da_giao_con_no():
	k = {"total_price": 550000, "total_price_after_sub_discount": 550000}
	for tt, tra, mong in ((3, 100000, False), (16, 100000, False), (3, 550000, True), (4, 0, True), (5, 0, True), (6, 0, True), (7, 0, True), (1, 550000, False)):
		la("trạng thái %s đã trả %s" % (tt, tra), T.giu_nguyen(_don(status=tt, transfer_money=tra, **k)), mong)


@ca("v1350 khoảng quá 1.000 đơn thì chẻ đôi, không kẹt; lỗi khác vẫn báo ra")
def _che_doi():
	from vagabond import chuyen_pancake as P, kiem_banh as K

	goi, tu = [], datetime.datetime(2026, 12, 20)

	def keo(c, k, kieu, a, b, mang=None):
		goi.append((a, b))
		if b - a > 2 * 86400:
			raise K.QuaNhieuDon(0, "nhiều")
		return [{"id": a}]
	with um.patch.object(K, "_keo_don", keo), um.patch.dict("sys.modules", {"requests": object()}):
		ra = P._keo({}, "", "updated_at", tu, tu + datetime.timedelta(days=5))
		la("đủ cả khoảng", (len(ra), goi[-1][1], ra[0]["id"]), (4, T.unix(tu + datetime.timedelta(days=5)), T.unix(tu)))
	with um.patch.object(K, "_keo_don", side_effect=K.LoiPancake(500, "hỏng")), um.patch.dict("sys.modules", {"requests": object()}):
		try:
			P._keo({}, "", "updated_at", tu, tu + datetime.timedelta(days=5))
			dung("phải báo", False)
		except K.LoiPancake as e:
			la("mã lỗi", e.ma, 500)


@ca("v1350 đổi địa chỉ ảnh: chỉ đổi ảnh Pancake, giữ ảnh của mình; ô danh sách đổi đúng chỗ")
def _anh():
	a = "https://content.pancake.vn/2/a.jpg"
	gt = json.dumps(["/files/x.jpg", a, "https://noi.khac/b.jpg"])
	la("tìm", T.anh_trong(gt), [a])
	la("đổi", T.doi_anh(gt, {a: "/files/pc-1.jpg"}), (json.dumps(["/files/x.jpg", "/files/pc-1.jpg", "https://noi.khac/b.jpg"]), 1))
	la("tên miền giống", T.la_anh_pancake("https://pancake.vn.gia.com/a.jpg"), False)


@ca("v1350 xe giao, hoá đơn: màn Vận đơn nhận đơn mã số như đơn VGB")
def _man_van_don():
	import subprocess

	js = r"""const s=require('fs').readFileSync(process.argv[1],'utf8');const i=s.indexOf('function vdDonVgb(');const f=new Function(s.slice(i,s.indexOf('\n}\n',i)+3)+'return vdDonVgb')();
console.log(JSON.stringify([f({ma_don:'vgb2701e0001'}),f({ma_don:'900001'}),f({ma_don:'WOO-1',pancake_id:'900001'}),f({ma_don:'DW-123'}),f({}),f(null)]))"""
	r = subprocess.run(["node", "-e", js, str(GOC / "public/js/bep/12-van-don.js")], capture_output=True, text=True, timeout=60)
	la("bảng", json.loads(r.stdout or "null"), ["VGB2701E0001", "900001", "900001", "", "", ""])


@ca("v1350 chữ người dùng đọc về đơn: không còn câu nào nói đơn nằm ở Pancake (anh Việt 01/01/2027)")
def _chu_don():
	import ast
	import re

	# Kênh tin nhắn còn đi qua Pancake (TikTok, Zalo cá nhân), lúc chép đơn cũ: được nhắc tên. Còn lại thì không.
	duoc = ("pancake", "zalo_gd", "hop_thu_khach", "hop_thu_thuan", "chat_rieng", "goi_y_sales_thuan", "tin_tu_dong", "tro_ly_hoc", "suc_khoe_thuan",
		"minvoice_kich_ban", "nhap_khach", "giay_bep_zalo")
	# "trên Pancake POS": tên trạng thái của bản cũ; hai câu kể gốc gác đơn cũ.
	cau_duoc = ("từ hồi còn Pancake", "trên Pancake POS", "trên Pancake", "bên Pancake")
	sot = []
	for p in sorted(GOC.glob("*.py")):
		if any(x in p.stem for x in duoc):
			continue
		cay = ast.parse(p.read_text(encoding="utf-8"))
		loi_dan = {id(n.value) for n in ast.walk(cay) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)}
		for n in ast.walk(cay):
			if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in loi_dan and "Pancake" in n.value:
				if re.search(r"[À-ỹ]", n.value) and not (n.value in cau_duoc or cau_duoc[0] in n.value):
					sot.append("%s:%s %s" % (p.name, n.lineno, n.value[:80]))
	la("câu còn sót", sot, [])
	man = []
	for ten in ("kiem-banh.js", "kiem-banh.html"):
		s = re.sub(r"/\*.*?\*/|<!--.*?-->", "", (GOC / "trang" / ten).read_text(encoding="utf-8"), flags=re.S)
		man += [d.strip()[:80] for d in s.splitlines() if "Pancake" in d and not d.strip().startswith("//")]
	la("màn Kiểm bánh", man, [])
	o = json.loads((GOC / "vagabond/doctype/vagabond_don_web/vagabond_don_web.json").read_text(encoding="utf-8"))
	la("phiếu đơn web mở từ tin báo", [f["fieldname"] for f in o["fields"] if "Pancake" in str(f.get("label")) + str(f.get("description"))], [])


@ca("v1350 ghi chú hoá đơn của đơn VGB: ghi Đơn #, tên và số khách vẫn đọc ra được; đơn mã số giữ chữ cũ để đối soát")
def _ghi_chu_hd():
	import ast

	from vagabond import hoan_tien, so_don_erp_thuan

	cay = ast.parse((GOC / "ban_hang.py").read_text(encoding="utf-8"))
	bt = [v for n in ast.walk(cay) if isinstance(n, ast.Dict) for k, v in zip(n.keys, n.values)
		if isinstance(k, ast.Constant) and k.value == "remarks" and "so_don_erp_thuan" in ast.dump(v)]
	la("một chỗ ghi", len(bt), 1)
	f = lambda did: eval(compile(ast.Expression(bt[0]), "x", "eval"), {"so_don_erp_thuan": so_don_erp_thuan, "did": did, "ten_khach": "Lan Thử", "sdt": "0900000111"})
	la("VGB", f("VGB2701E0001"), "Đơn #VGB2701E0001 - Lan Thử - 0900000111")
	la("mã số", f("900001"), "Pancake #900001 - Lan Thử - 0900000111")
	la("đọc lại", hoan_tien.tach_ghi_chu_don(f("VGB2701E0001")), ("Lan Thử", "0900000111"))


@ca("v1350 nhịp đồng bộ hôm nay lập cả đơn bấm Đã giao trễ theo đúng ngày giao của nó; đồng bộ ngày cũ thì không kéo theo; chạy trong ca kiểm thì không chạm đơn thật")
def _giao_tre():
	import ast
	import unittest.mock as um
	from types import SimpleNamespace as NS

	# ban_hang kéo thư viện mạng ở đầu tệp nên nạp đúng hai hàm thật từ nguồn.
	cay = ast.parse((GOC / "ban_hang.py").read_text(encoding="utf-8"))
	cay.body = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name in ("_dong_bo_doanh_so", "_don_giao_tre")]
	goi = []
	g = dict(frappe=NS(db=um.MagicMock(), local=NS(), flags=NS(vagabond_kiem_that=True)), json=json, TT_DOANH_SO={3, 16}, cfg=lambda: None, key=lambda *a: "x",
		_khoa_dong_bo=lambda **k: 1, _mo_khoa_dong_bo=lambda k: None, _khoang_unix=lambda n: (0, 1), _keo_don=lambda *a: [{"id": "VGB2701E0001", "status": 3}, {"id": "VGB2701E0002", "status": 1}],
		_cong_ty=lambda: "CT", _khach_le=lambda: "KL", nowdate=lambda: "2027-01-02", now_datetime=lambda: "2027-01-02 10:00:00", cache_set=lambda *a: None,
		getdate=lambda x=None: datetime.date.fromisoformat(str(x)[:10]), _upsert_hoa_don=lambda o, n, *a: goi.append((o["id"], str(n))) or ("tao_moi", "HD"))
	exec(compile(cay, "ban_hang.py", "exec"), g)
	la("ca bench không gọi đích danh", g["_don_giao_tre"]("2027-01-02"), [])
	g["_don_giao_tre"] = lambda ngay: [({"id": "VGB2612E0009", "status": 3}, datetime.date(2026, 12, 31))]
	kq = g["_dong_bo_doanh_so"]("2027-01-02")
	la("hôm nay", (goi[:], kq["tao_moi"]), ([("VGB2701E0001", "2027-01-02"), ("VGB2612E0009", "2026-12-31")], 2))
	goi.clear()
	g["_dong_bo_doanh_so"]("2026-12-30")
	la("ngày cũ", goi, [("VGB2701E0001", "2026-12-30")])


@ca("v1392 ảnh gốc máy ảnh bên Pancake (trên 15 MB, tải chậm) vẫn chép về được; chỗ khác giữ trần cũ")
def _anh_nang():
	import io
	import sys

	from vagabond import banh_web as W, chuyen_pancake as P

	nang, goi = b"x" * (20 * 1024 * 1024), []

	def get(u, timeout=None, stream=None):
		goi.append(timeout)
		raw = io.BytesIO(nang)
		return types.SimpleNamespace(status_code=200, raw=types.SimpleNamespace(read=lambda n, decode_content=None: raw.read(n)))

	tao, luu = [], []
	tep = lambda d: luu.append(d) or types.SimpleNamespace(flags=types.SimpleNamespace(), insert=lambda **k: tao.append(d), file_url="/files/" + d["file_name"])
	with um.patch.dict(sys.modules, {"requests": types.SimpleNamespace(get=get)}), \
			um.patch.object(W, "anh_cong_khai", lambda u: u), \
			um.patch("vagabond.anh_web.thu_nho_anh", lambda b: (b[:10], "jpg") if len(b) == len(nang) else 1 / 0), \
			um.patch.object(P.frappe, "db", types.SimpleNamespace(get_value=lambda *a, **k: None)), \
			um.patch.object(P.frappe, "get_doc", tep, create=True):
		la("trang khách, băm ảnh: vẫn trần 15 MB, 8 giây", (W._byte_anh("https://content.pancake.vn/a.jpg"), goi[-1]), (b"", 8))
		la("chép về", P._luu_anh("https://content.pancake.vn/a.jpg", "pc-a"), "/files/pc-a.jpg")
		la("chờ đủ lâu", (goi[-1] >= 60, len(tao)), (True, 1))


@ca("v1392 phần ảnh, mô tả làm lại đúng một lần; phần đơn đã bàn giao giữ nguyên")
def _anh_lam_lai():
	from vagabond import chuyen_pancake as P

	tt = {"anh_hong": {"a": 3}, "anh_xong": 1, "mon_xong": 1, "mon_trang": 10, "ngat": "2027-01-01 23:04:50", "o": 115, "tu": "2027-01-01 22:57:18"}
	lan = []

	def anh(c, k, han):
		lan.append((dict(tt["anh_hong"]), tt["anh_xong"], tt["mon_xong"], tt["mon_trang"]))
		tt.update(anh_hong={"b": 1}, anh_xong=1, mon_xong=1, mon_trang=10)

	with um.patch.object(P, "_tt", lambda: dict(tt)), um.patch.object(P, "_ghi_tt", lambda **k: tt.update(k) or dict(tt)), \
			um.patch.object(P, "_khoa_mang", lambda: (types.SimpleNamespace(pancake_shop_id="1"), "k")), \
			um.patch.object(P, "_don", lambda *a: None), um.patch.object(P, "_anh_mon", lambda *a: None), um.patch.object(P, "_anh_bang", anh), \
			um.patch.object(P.frappe, "db", types.SimpleNamespace(commit=lambda: None, rollback=lambda: None)):
		P.mot_luot()
		P.mot_luot()
	la("lượt đầu làm lại từ đầu, lượt sau không", lan, [({}, 0, 0, 1), ({"b": 1}, 1, 1, 10)])
	la("mốc đơn giữ nguyên", (tt["ngat"], tt["o"], tt["tu"]), ("2027-01-01 23:04:50", 115, "2027-01-01 22:57:18"))


@ca("v1392 việc chép cũ đã đánh dấu xong vẫn chạy lại phần ảnh một lần rồi thôi hẳn; không có khoá thì cũng thôi (Codex #1480)")
def _xong_roi_van_lam_lai_anh():
	from vagabond import chuyen_pancake as P

	for khoa, xong_dau in (("k", 1), ("", 1)):
		tt = {"xong": xong_dau, "don_xong": 1, "anh_xong": 1, "mon_xong": 1, "ngat": "2027-01-01 23:04:50"}
		xep, anh = [], []
		with um.patch.object(P, "_tt", lambda: dict(tt)), um.patch.object(P, "_ghi_tt", lambda **k: tt.update(k) or dict(tt)), \
				um.patch.object(P, "_khoa_mang", lambda: (types.SimpleNamespace(pancake_shop_id="1"), khoa)), \
				um.patch.object(P.cua_don, "bat", lambda: True), um.patch.object(P.cua_don, "doc_pancake", lambda: False), \
				um.patch.object(P, "_don", lambda *a: None), um.patch.object(P, "_anh_mon", lambda *a: tt.update(mon_xong=1)), \
				um.patch.object(P, "_anh_bang", lambda *a: anh.append(1) or tt.update(anh_xong=1)), \
				um.patch.object(P.frappe, "enqueue", lambda *a, **k: xep.append(1) or P.mot_luot(), create=True), \
				um.patch.object(P.frappe, "db", types.SimpleNamespace(commit=lambda: None, rollback=lambda: None)):
			P.chay()
			P.chay()
		la("khoá %r: xếp một lần, ảnh làm lại khi có khoá, xong hẳn" % khoa, (len(xep), len(anh), tt["xong"], tt["ngat"]), (1, 1 if khoa else 0, 1, "2027-01-01 23:04:50"))


def _trong_gia(tt, ds, co=()):
	"""Chạy _trong với Pancake giả. Trả (đơn đem chép, chuông, dòng sổ lỗi)."""
	from vagabond import chuyen_pancake as P

	chep, chuong, loi = [], [], []

	def keo(*a):
		if isinstance(ds, Exception):
			raise ds
		return ds

	with um.patch.object(P, "now_datetime", lambda: tt["bay_gio"]), um.patch.object(P, "get_datetime", lambda v: v if isinstance(v, datetime.datetime) else datetime.datetime.fromisoformat(str(v))), \
			um.patch.object(P, "_ghi_tt", lambda **k: tt.update(k) or tt), um.patch.object(P, "_keo", keo), \
			um.patch.object(P, "_chep", lambda d: chep.extend(d) or [(o, "them") for o in d]), um.patch.object(P, "_bao", lambda o, v: chuong.append(T.ma(o))), \
			um.patch.object(P.cua_don, "la_ma", lambda m: m in co), um.patch("vagabond.lib.giau_khoa", lambda s: s, create=True), \
			um.patch.object(P.frappe, "log_error", lambda **k: loi.append(k["title"]), create=True), \
			um.patch.object(P.frappe, "db", types.SimpleNamespace(commit=lambda: None, rollback=lambda: None)):
		P._trong(None, "k", dict(tt))
	return [T.ma(o) for o in chep], chuong, loi


@ca("v1424 Pancake tự mở đơn nháp rỗng: không chép, không rung chuông Sales; có món, có tiền hay đơn ERP đang giữ thì vẫn chép")
def _don_rong():
	gio = datetime.datetime(2027, 1, 3, 8)
	tt = {"bay_gio": gio, "ngat": "2027-01-01 23:04:50", "doc_toi": "2027-01-03 07:00:00"}
	mon = [{"quantity": 1, "variation_info": {"display_id": "BAWC99999"}}]
	ds = [{"id": 1, "status": 0, "items": []}, {"id": 2, "status": 0}, {"id": 3, "status": 0, "items": mon},
		{"id": 4, "status": 0, "items": [], "transfer_money": 200000}, {"id": 5, "status": 6, "items": []}]
	chep, chuong, loi = _trong_gia(tt, ds, co=("5",))
	la("chép", chep, ["3", "4", "5"])
	la("chuông không có đơn rỗng", [m for m in chuong if m in ("1", "2")], [])
	la("mốc đọc đi tiếp, không lỗi", (tt["doc_toi"], loi), ("2027-01-03 08:00:00", []))


@ca("v1424 gói Pancake POS đã ngưng: nửa giờ thử một lần, mỗi ngày một dòng sổ lỗi, hết 14 ngày tự thôi; Pancake sống lại thì đọc đủ từ mốc cũ")
def _goi_da_ngung():
	gio = datetime.datetime(2027, 1, 3, 8)
	tt = {"bay_gio": gio, "ngat": "2027-01-01 23:04:50", "doc_toi": "2027-01-03 07:00:00"}
	dem = 0
	for i in range(13):  # 5 phút một lượt, một giờ
		tt["bay_gio"] = gio + datetime.timedelta(minutes=5 * i)
		dem += len(_trong_gia(tt, ValueError("403"))[2])
	la("một giờ hỏng: một dòng, mốc đọc đứng yên", (dem, tt["doc_toi"], tt["doc_thu"], tt.get("don_xong")), (1, "2027-01-03 07:00:00", "2027-01-03 09:00:00", None))
	tt["bay_gio"] = gio + datetime.timedelta(hours=2)
	la("sống lại", _trong_gia(tt, [{"id": 3, "items": [{"quantity": 1}]}])[0], ["3"])
	la("mốc", (tt["doc_toi"], tt["doc_thu"]), ("2027-01-03 10:00:00", ""))
	tt["bay_gio"] = datetime.datetime(2027, 1, 15, 23, 5)
	_trong_gia(tt, ValueError("403"))
	la("hết 14 ngày", tt.get("don_xong"), 1)
