# -*- coding: utf-8 -*-
"""v1297 Hàng tặng ngay ở màn Tạo đơn (anh Việt 31/12/2026: "chưa có nút để đánh dấu là Hàng tặng ở màn lên đơn").

Chốt: thiếu lý do thì báo đúng ô; đơn giữ nguyên giá để xuất hoá đơn nhưng không thu khách; hoá đơn nháp vào luồng Hàng tặng
đúng lý do, không đè lựa chọn của người, không duyệt thay; tin và trang khách không đòi tiền, không hiện giá. Dữ liệu giả."""

import datetime
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import gia_pancake  # noqa: E402
from vagabond import hang_tang_don as H  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402
from vagabond import sua_don_thuan as SD  # noqa: E402
from vagabond import trang_don_thuan as T  # noqa: E402
from vagabond import van_don as vd  # noqa: E402

SP = {"A": {"ten": "Bánh A", "gia": 100000, "anh": ""}}
P = {"ten": "Khách Giả", "sdt": "0900000001", "nguoi_nhan_la_nguoi_dat": 1, "tai_quay": 0, "cua_hang": "D1", "dia_chi": "1 Đường Bịa, Phường Mẫu", "ngay": "2027-01-05",
	"khung_gio": "9h - 11h", "mon": [{"ma": "A", "sl": 2}], "sales": "s", "phi_giao": 0, "thanh_toan": "hang_tang", "tang_ma": "v1", "tang_them": " Thử  Duyên ",
	"giam": 5000, "ly_do_giam": "Khách quen"}


def _nhap(**k):
	return t.chuan_nhap(dict(P, **k), {"A": {"ma": "A", "ten": "Bánh A", "gia": 100000}}, {"s"}, {"D1"})[0]


def _don(tang={"ma": "V1", "them": "Thử Duyên"}, **k):
	than = dict({"bill_full_name": "Khách Giả", "bill_phone_number": "0900000001", "items": [{"variation_id": "A", "quantity": 2}], "shipping_fee": 30000,
		"shipping_address": {"full_name": "Khách Giả", "phone_number": "0900000001", "address": "1 Đường Bịa"}}, **k)
	if tang is not None:
		than["hang_tang"] = tang
	return S.ap_than({}, than, SP, {}, datetime.datetime(2027, 1, 5, 9))


def _hien(o):
	"""Đơn như các nơi đọc thấy (cua_don.doc)."""
	return S.hien("VGB270105E0001", o, datetime.datetime(2027, 1, 4), datetime.datetime(2027, 1, 4))


@ca("v1297 bản nháp Hàng tặng: bỏ giảm giá vì xuất nguyên giá; thiếu lý do hay thiếu tên người nhận thì chỉ đúng ô; cách trả khác thì không giữ lý do")
def _ban_nhap():
	p = _nhap()
	la("giữ lý do, bỏ giảm giá", (p["thanh_toan"], p["tang_ma"], p["tang_them"].split(), p["giam"]), ("hang_tang", "V1", ["Thử", "Duyên"], 0))
	o = lambda **k: [x[0] for x in t.o_thieu(_nhap(**k)) if x[0].startswith("tang")]  # noqa: E731
	la("đủ, chưa chọn, mã lạ, thiếu tên", [o(), o(tang_ma=""), o(tang_ma="X9"), o(tang_them="")], [[], ["tang_ma"], ["tang_them"], ["tang_them"]])
	q = _nhap(thanh_toan="chuyen_khoan")
	la("cách trả khác", (q["tang_ma"], q["tang_them"], q["giam"], o(thanh_toan="chuyen_khoan", tang_ma="")), ("", "", 5000, []))
	c = t.ghi_chu_don(p, "DHT-1", "Sales", "Zalo")
	dung("ghi chú đơn nói không thu tiền kèm lý do", "Không thu tiền khách" in c and "Duyên" in c)
	b = t.than_don_pancake(p, [], "1", "DHT-1", cua_hang={"nhan": "D1", "dia_chi": "x"})
	la("thân đơn mang dấu tặng, đơn thường thì không", (b["hang_tang"]["ma"], "hang_tang" in t.than_don_pancake(q, [], "1", "DHT-1", cua_hang={"nhan": "D1", "dia_chi": "x"})), ("V1", False))
	# Codex #1347: đơn Tạm chưa điền đủ lý do vẫn phải vào được sổ để giữ bánh; điền đủ ở Sửa đơn thì đơn mới thành hàng tặng.
	for k in ({"tang_ma": "", "tang_them": ""}, {"tang_them": ""}):
		than = t.than_don_pancake(_nhap(**k), [], "1", "DHT-1", cua_hang={"nhan": "D1", "dia_chi": "x"})
		tam = S.ap_than({}, dict(than, items=[{"variation_id": "A", "quantity": 2}]), SP, {})
		la("đơn Tạm thiếu lý do vẫn lưu", (tam.get("hang_tang"), "Lý do tặng" in tam["note"], "Không thu tiền khách" in tam["note"]), (None, False, True))
		la("điền đủ thì thành đơn tặng", (lambda o: (o["hang_tang"]["ma"], o["con_thu"]))(S.ap_than(tam, dict(b, items=[{"variation_id": "A", "quantity": 2}]), SP, {})), ("V1", 0))


@ca("v1297 đơn tặng trong sổ đơn ERP: tổng nguyên giá, khách không còn nợ; sửa đơn không mất dấu; lỡ có tiền về thì tính như đơn bán; lý do thiếu thì không vào sổ")
def _so_don():
	o = _don()
	la("tổng, còn thu", (o["total_price_after_sub_discount"], o["con_thu"], gia_pancake.con_phai_thu(_hien(o))), (230000, 0, 0))
	la("đơn thường vẫn thu đủ", _don(None)["con_thu"], 230000)
	s = S.ap_than(o, {"items": [{"variation_id": "A", "quantity": 3}]}, SP, {})
	la("sửa món", (s["total_price_after_sub_discount"], s["con_thu"], s["hang_tang"]["ma"]), (330000, 0, "V1"))
	la("có tiền về", _don(transfer_money=100000)["con_thu"], 130000)
	nem("thiếu tên người nhận", lambda: _don({"ma": "V1", "them": ""}), S.LoiDon)
	nem("mã lạ", lambda: _don({"ma": "X9"}), S.LoiDon)


@ca("v1297 số nhân viên giao hàng phải thu: đơn tặng 0 đ dù hoá đơn chưa lập hay đã vào Hàng tặng; Sales đổi hoá đơn sang Tiền mặt thì thu đủ")
def _thu():
	o = _hien(_don())
	f = lambda si: vd._thu_khi_giao(o, si, {})  # noqa: E731
	si = {"vgb_pt_do_may": 0, "grand_total": 230000, "outstanding_amount": 230000, "docstatus": 0}
	la("chưa có hoá đơn", f(None), 0)
	la("hoá đơn Hàng tặng", f(dict(si, vgb_pt_thanh_toan="Hàng tặng")), 0)
	la("đổi sang Tiền mặt", f(dict(si, vgb_pt_thanh_toan="Tiền mặt")), 230000)


@ca("v1297 hoá đơn nháp: điền Hàng tặng, loại, lý do khi chưa ai chọn; không đè lựa chọn của người, đơn có tiền về hay có dòng thanh toán; không có dấu duyệt nào")
def _hoa_don():
	o = _don()
	kq = H.cho_hoa_don(o)
	la("ba ô", (kq["vgb_tang_loai"], kq["vgb_tang_ma_ly_do"], kq["vgb_tang_ly_do"].endswith(": Thử Duyên"), sorted(kq)),
		("vip", "V1", True, ["vgb_tang_loai", "vgb_tang_ly_do", "vgb_tang_ma_ly_do"]))
	la("máy đoán thì thay, người chọn thì giữ", (bool(H.cho_hoa_don(o, "Tiền mặt", 1)), H.cho_hoa_don(o, "Tiền mặt", 0), H.cho_hoa_don(o, "Hàng tặng", 0)), (True, None, None))
	la("không phải việc của máy", [H.cho_hoa_don(_don(None)), H.cho_hoa_don(_don(cash=1000)), H.cho_hoa_don(o, "", 0, True), H.cho_hoa_don(None)], [None] * 4)


@ca("v1297 đổi cách trả của hoá đơn ở Doanh số: Hàng tặng sang Tiền mặt hay chuyển khoản thì đơn thu lại đủ, đổi về Hàng tặng thì thôi thu; máy đoán, tạm tính, lý do thiếu, đơn đã có tiền thì giữ nguyên")
def _theo_hoa_don():
	from vagabond import hang_tang as G

	o, ban = _don(), _don(None)
	hd = lambda pt, **k: dict({"vgb_pt_thanh_toan": pt}, **k)  # noqa: E731
	la("sang tiền mặt, chuyển khoản", [H.theo_hoa_don(o, hd(a), b)[1]["thanh_toan"] for a, b in (("Tiền mặt", True), ("Chuyển khoản", False))], ["tien_mat", "chuyen_khoan"])
	la("đơn thu lại đủ", S.ap_than(o, {"hang_tang": H.theo_hoa_don(o, hd("Tiền mặt"), True)[0]}, SP, {})["con_thu"], 230000)
	loai, ly, _l = G.soan_ly_do("V1", "Thử Hai")
	tang = hd("Hàng tặng", vgb_tang_ma_ly_do="V1", vgb_tang_ly_do=ly)
	la("về hàng tặng", H.theo_hoa_don(ban, tang, False), ({"ma": "V1", "them": "Thử Hai"}, {"thanh_toan": "hang_tang", "tang_ma": "V1", "tang_them": "Thử Hai"}))
	la("giữ nguyên", [H.theo_hoa_don(o, hd("Tiền mặt", vgb_pt_do_may=1), True), H.theo_hoa_don(o, hd("Tiền mặt", vgb_tam_tinh=1), True), H.theo_hoa_don(o, hd(""), False),
		H.theo_hoa_don(ban, hd("Tiền mặt"), True), H.theo_hoa_don(ban, hd("Hàng tặng", vgb_tang_ma_ly_do="V1", vgb_tang_ly_do=""), False), H.theo_hoa_don(_don(None, cash=1000), tang, False),
		H.theo_hoa_don(o, dict(tang, vgb_tang_ly_do=G.soan_ly_do("V1", "Thử Duyên")[1]), False)], [None] * 7)


@ca("v1297 mọi chỗ ghi cách trả của hoá đơn mà không lưu cả hoá đơn đều gọi phép đổi đơn theo; bấm Lưu ở Doanh số chạy tới phép đó")
def _duong_ghi():
	import ast
	import types
	import unittest.mock as um

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	so = 0
	for thu_muc, _con, ds in os.walk(goc):
		if any(x in thu_muc for x in ("khung", "patches", "public")):
			continue
		for tep in ds:
			if tep.endswith(".py"):
				with open(os.path.join(thu_muc, tep), encoding="utf-8") as f:
					phan = f.read().split("set_value(")[1:]
				so += sum('"vgb_pt_thanh_toan": ' in x[:x.find(")")] for x in phan)
	la("chỉ một chỗ ghi thẳng", so, 1)
	from vagabond import hang_tang, luat_thanh_toan

	# ban_hang kéo requests ở đầu tệp (CI không có): lấy nguyên thân hàm ra chạy.
	with open(os.path.join(goc, "ban_hang.py"), encoding="utf-8") as f:
		nguon = f.read()
	ham = next(x for x in ast.parse(nguon).body if isinstance(x, ast.FunctionDef) and x.name == "luu_thanh_toan")
	ham.decorator_list = []
	si, goi = {"name": "HD-1", "custom_nguon": "Zalo", "docstatus": 0, "vgb_pt_thanh_toan": "Hàng tặng", "vgb_ma_tham_chieu": ""}, []
	doc = type("D", (dict,), {"__getattr__": dict.get})
	db = types.SimpleNamespace(get_value=lambda *a, **k: doc(si), set_value=lambda dt, ten, v: si.update(v), commit=lambda: None)
	moi = {"frappe": types.SimpleNamespace(db=db, get_doc=lambda *a: doc(si)), "cint": lambda x: int(x or 0), "luat_thanh_toan": luat_thanh_toan, "_kiem_quyen_doc_luu_don": lambda: None,
		"_kiem_pt": lambda pt, n: pt, "_chuan_ma_tham_chieu": lambda *a, **k: "", "_la_so_du": lambda pt: False, "_co_dong_so_du": lambda x: False}
	exec(compile(ast.Module([ham], []), "luu_thanh_toan", "exec"), moi)
	with um.patch.object(hang_tang, "khi_doi_cach_tra", lambda d, m=None: goi.append(d["vgb_pt_thanh_toan"])):
		moi["luu_thanh_toan"]("HD-1", pt="Tiền mặt", doi_pt=1)
	la("đổi đơn theo cách trả mới", goi, ["Tiền mặt"])


@ca("v1297 lời cho khách và Sales: chip Hàng tặng, không thu; trang của đơn không đòi tiền, không hiện giá; sửa đơn không mời gửi QR; đơn thường như cũ")
def _loi():
	la("chip tiền", [t.tt_tien("hang_tang", 0)[k] for k in ("ma",)], ["tang"])
	don = {"tong": 230000, "ngay": "2027-01-05", "khung_gio": "9h - 11h", "ma_don": "VGB1", "thanh_toan": "hang_tang"}
	gio = datetime.datetime(2027, 1, 4, 9)
	a, b = T.dung_hanh(don, None, gio), T.dung_hanh(dict(don, thanh_toan="tien_mat"), None, gio)
	la("trang", (a["man"], a["tong"], a["an_gia"], a["con_tra"], "không cần thanh toán" in a["cau"]), ("hanh", 0, 1, 0, True))
	la("đơn trả khi nhận", (b["tong"], b["an_gia"], "thanh toán khi nhận" in b["cau"]), (230000, 0, True))
	la("sửa đơn", (SD.cau_tien({"loai": "chua_tra", "so": 5}, "hang_tang"), SD.goi_qr_ngay({"loai": "chua_tra"}, "hang_tang", "ERP")), ("Đơn hàng tặng, không thu tiền khách.", False))


@ca("v1297 đơn Tạm mở Sửa đơn: điền tiếp được cách trả, lý do tặng, thay đổi hiện bằng chữ; đã chọn cách trả hay đã xác nhận thì vẫn khoá; đơn ngoài sổ ERP không thành hàng tặng")
def _sua_tam():
	f = lambda a, b, **k: len(SD.doi_khong_duoc(a, b, "Pancake", **k))  # noqa: E731
	trong, thieu, du = dict(P, thanh_toan="", tang_ma="", tang_them=""), dict(P, tang_ma="", tang_them=""), dict(P, tang_ma="V1", tang_them="Thử Duyên")
	la("đơn Tạm", [f(trong, du, tam=1), f(thieu, du, tam=1), f(trong, dict(trong, thanh_toan="tien_mat"), tam=1)], [0, 0, 0])
	la("chặn", [f(trong, du, tam=1, so_erp=False), f(du, dict(P, thanh_toan="tien_mat"), tam=1), f(trong, du), f(du, dict(du, tang_them="Thử Hai")), f(du, du)], [1, 1, 1, 1, 0])
	c = SD.thay_doi(trong, du)
	dung("hiện cách trả và lý do, không hiện mã", "Cách trả: trống thành Hàng tặng" in c and any(x.startswith("Lý do tặng: trống thành ") and "Thử Duyên" in x for x in c) and "V1" not in str(c))
	dung("mới chọn lý do, chưa gõ tên vẫn là thay đổi", SD.thay_doi(thieu, dict(du, tang_them="")))
	la("không đổi thì không báo", SD.thay_doi(du, dict(du)), [])


@ca("v1297 màn Sửa đơn chạy thật: đơn Tạm thiếu lý do hay chưa chọn cách trả thì chọn được và gửi đi đủ; đơn đã xác nhận thì khoá (hanh_vi/sua_don_780.js)")
def _man_sua():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "sua_don_780.js")
	r = subprocess.run(["node", tep, "", json.dumps(H.ds_ly_do())], capture_output=True, text=True, timeout=60)
	gui = ["hang_tang", "V1", "Chị Thử"]
	la("kết quả", json.loads((r.stdout or "{}").strip().splitlines()[-1]), [{"khoa": True, "mo_ly_do": True, "gui": gui}, {"khoa": False, "mo_ly_do": True, "gui": gui}, {"khoa": True, "mo_ly_do": False}])


@ca("v1297 màn Tạo đơn chạy thật: chọn Hàng tặng thì ẩn Giảm giá, hiện loại rồi lý do, điền sẵn người nhận, Khách cần trả 0 đ; đổi cách trả thì bỏ hết (hanh_vi/tao_don_754.js)")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tao_don_754.js")
	r = subprocess.run(["node", tep, "", json.dumps(H.ds_ly_do())], capture_output=True, text=True, timeout=60)
	kq = json.loads((r.stdout or "{}").strip().splitlines()[-1])
	la("kết quả", kq, {"dau": [False, True], "chon": [True, False, False, 0, ""], "tong": True, "vien": True, "vip": True, "v1": ["V1", "Thử Duyên", "Thử Duyên"],
		"sua": ["V1", "Thử Hai"], "doi_loai": ["", True], "bo": ["chuyen_khoan", "", "", False, True]})
