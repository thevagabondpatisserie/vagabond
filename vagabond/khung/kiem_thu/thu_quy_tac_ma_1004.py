# -*- coding: utf-8 -*-
"""v1004: mỗi loại mã một quy tắc, máy cấp số (anh Việt duyệt 24/12/2026, QT-37).

Bẫy cần giữ:
  1. chặn nhầm tên đúng khuôn (cỡ khuôn, công suất máy, số bánh trong hộp);
  2. lọt tên có hãng, model, số seri, cách đóng gói;
  3. mã cũ sửa ô khác hoặc bật lại mà bị đòi sửa tên;
  4. máy cấp số đè lên mã do chức năng khác của app tự cấp;
  5. đụng tới nguyên liệu, bánh, nước.
Hãng, model trong ca là tên bịa.
"""

import io
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

# Nhập trước danh_muc: tệp này đặt sẵn bản giả của frappe.model.naming.
from vagabond.khung.kiem_thu.thu_ma_trung_992 import _Db, _Item  # noqa: E402
from vagabond import danh_muc as dm  # noqa: E402
from vagabond import ma_trung as mt  # noqa: E402
from vagabond import quy_tac_ma as qt  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CC, BB, VP, NL = "Công cụ Dụng cụ", "Bao bì", "Văn phòng phẩm", "Nguyên vật liệu Thô"
HANG = ["Zuvako", "Hải Âu Xanh"]


@ca("v1004 loại đoán từ nhóm hàng và chữ đầu tên; ngoài bảy loại thì không đụng")
def _loai():
	for nhom, ten, mong in (
		(CC, "Tủ đông đứng 2 cánh", qt.THIET_BI), (CC, "Tủ inox", qt.NOI_THAT), (CC, "Khay nướng inox 65 x 53 cm", qt.KHUON),
		(CC, "Phới lồng 35 cm", qt.DUNG_CU), (CC, "Túi rác 50 lít", qt.TIEU_HAO), (CC, "Túi bắt kem dùng lại 25 cm", qt.DUNG_CU),
		(CC, "Hũ nhựa nắp bạc 200 ml", qt.BAO_BI), (CC, "Giấy in nhiệt K80", qt.VAN_PHONG), (CC, "Màng bọc thực phẩm 30 cm", qt.TIEU_HAO),
		(BB, "Khuôn gì đó", qt.BAO_BI), (VP, "Máy bấm kim", qt.VAN_PHONG), ("Tài sản Cố định", "Lò nướng xoay 10 khay", qt.THIET_BI),
		(CC, "Kệ", qt.NOI_THAT), (CC, "Kệch cỡm", qt.DUNG_CU), (NL, "Khuôn", ""), ("Bánh lạnh", "Hộp", ""), (None, None, ""),
	):
		la("%s / %s" % (nhom, ten), qt.loai(nhom, ten), mong)


@ca("v1004 tên đúng khuôn thì qua, kể cả cỡ, công suất, size, năm và linh kiện một máy")
def _ten_dung():
	for nhom, ds in (
		(CC, ("Khuôn ring 16 x 6 cm", "Khuôn chữ nhật 26,3 x 6,3 x 3 cm", "Khuôn con gấu lớn", "Bếp từ công nghiệp 3,5 kW", "Máy lạnh âm trần 2,5 HP",
			"Lò nướng xoay 10 khay", "Dù lệch tâm 3 x 3 m", "Lõi lọc nước XQ 110", "Lõi lọc nước XQ110", "Túi hút chân không 30x40cm", "Khuôn ring 16cmx6cm", "Khuôn ring 16cm×6cm", "Tấm giữ lạnh GN 1/1",
			"Găng tay cao su size L", "Nến sinh nhật số 5", "Cồn thực phẩm 70 độ", "Bình bơm dung dịch sát khuẩn", "Gói hút ẩm 1 gram", "Đèn led 7 W")),
		(BB, ("Hộp 4 bánh entremet", "Ly giấy 420 ml", "Hộp con Tết 2027", "Hộp bánh kem ribbon lớn")),
		(VP, ("Giấy in A4", "Pin AAA", "Pin CR2032", "Kim bấm số 10", "Decal in tem 40 x 30 mm")),
	):
		for t in ds:
			la(t, qt.loi_ten(nhom, t, HANG), [])


@ca("v1004 tên sai khuôn bị bắt, câu báo chỉ đúng chỗ phải ghi")
def _ten_sai():
	for nhom, ten, chu in (
		(CC, "Máy đánh trứng zuvako", "Thương hiệu"), (CC, "Tủ đông Hải âu xanh 2 cánh", "Hải Âu Xanh"),
		(CC, "Máy ép trái cây ZK-900F", "ZK-900F"), (CC, "Tủ mát (ABC123D) 2 cánh", "ABC123D"),
		(CC, "Tủ mát 2 cánh S/N 000", "số seri"), (CC, "Kệ inox theo hợp đồng 05", "số hợp đồng"),
		(CC, "Găng tay nilon 100 cái", "đóng gói"), (CC, "Găng tay hộp 50 chiếc", "đóng gói"), (CC, "Nước lau sàn can 5 lít", "đóng gói"),
		(CC, "Khăn giấy 200 tờ/gói", "đóng gói"), (CC, "Nước giặt 3,8 kg/túi", "đóng gói"),
		(BB, "Hộp bánh 260 x 260 mm", "nhà in"), (BB, "Túi giấy 80gsm", "nhà in"), (BB, "Túi giấy in 2 màu", "nhà in"),
		(CC, "Bàn inox 1200 x 600 x 800", "đơn mua"), (CC, "Kệ inox 90 cm", "đơn mua"),
		(CC, "Phới lồng, loại tốt", "dấu phẩy"), (VP, "Bút bi xanh,", "dấu phẩy"),
		(CC, "Khuôn ring", "kích thước"), (BB, "Hộp Tết loại lớn", "năm"),
	):
		loi = qt.loi_ten(nhom, ten, HANG)
		dung("%s: %s" % (ten, loi), loi and chu in " ".join(loi))
	la("hãng một chữ cái hoặc trống thì bỏ qua", qt.loi_ten(CC, "Máy x quang", ["x", "", " "]), [])
	la("hãng nằm trong chữ khác thì không tính", qt.loi_ten(CC, "Thớt zuvakon", HANG), [])
	la("nguyên liệu không đụng", qt.loi_ten(NL, "Kem sữa béo, Zuvako 12 hộp/thùng", HANG), [])
	for t, nhom in (("Khuôn ring", CC), ("Hộp Tết loại lớn", BB)):
		la("đổi tên mã cũ không đòi cỡ, năm: " + t, qt.loi_ten(nhom, t, HANG, moi=False), [])
	dung("câu báo có ví dụ", "Khuôn ring 16 x 6 cm" in qt.cau_loi(CC, "Khuôn ring", ["x"]))
	la("tách hãng", qt.tach_hang(" A ;; B b;"), ["A", "B b"])


@ca("v1004 cùng công dụng, cùng cỡ là một mã; khác cỡ, khác món thì không hỏi")
def _cung_loai():
	for a, b, mong in (
		("Phới lồng 35 cm", "Phới lồng 35cm, Zuvako", True), ("Khuôn ring 16 x 6 cm", "Khuôn ring 6 x 16 cm", True),
		("Khuôn ring 16 x 6 cm", "Khuôn ring 18 x 6 cm", False), ("Phới lồng", "Phới lồng 35 cm", True),
		("Găng tay cao su size L", "Găng tay cao su size M", False), ("Hộp bánh kem lớn", "Hộp bánh kem nhỏ", False),
		("Nắp hũ nhựa cao 400 ml", "Hũ nhựa cao 400 ml", False), ("Phới lồng", "Phới dẹt", False),
		("Khuôn 26,3 cm", "Khuôn 26 cm", False), ("Tủ mát đứng 2 cánh", "Tủ mát đứng inox 2 cánh", True), ("", "Kệ", False),
		# Codex 984: đơn vị phải đi cùng số đo.
		("Phới lồng 35 cm", "Phới lồng 350 mm", True), ("Phới lồng 35 cm", "Phới lồng 35 mm", False),
		("Khuôn ring 16 x 6 cm", "Khuôn ring 160x60mm", True), ("Khuôn ring 16 x 6 cm", "Khuôn ring 16cm x 6cm", True),
		("Khuôn ring 16 x 6 cm", "Khuôn ring 160 x 6 mm", False), ("Khuôn 26,3 x 6 cm", "Khuôn 263 x 60 mm", True),
		("Xô 5 lít", "Xô 5000ml", True), ("Xô 5 lít", "Xô 5.000 ml", True), ("Xô 5 lít", "Xô 5 kg", False),
		("Bếp từ 3,5 kW", "Bếp từ 3500W", True), ("Gói hút ẩm 1 kg", "Gói hút ẩm 1000 gram", True), ("Dù 3 x 3 m", "Dù 300 x 300 cm", True),
		("Khuôn ring 16cmx6cm", "Khuôn ring 160x60mm", True), ("Khuôn ring 16cmx6cm", "Khuôn ring 16x6mm", False),
		("Khuôn ring 16cm×6cm", "Khuôn ring 160 mm * 60 mm", True), ("Khuôn ring 16CM X 6CM", "Khuôn ring 16 x H6 cm", True),
		("Khuôn hộp 30cmx11cmx8cm", "Khuôn hộp 300x110x80mm", True), ("Khuôn hộp 30x11cmx8", "Khuôn hộp 30 x 11 x 8 cm", True),
		("Khuôn hộp 30cmx11cmx8cm", "Khuôn hộp 30cmx11cmx6cm", False), ("Khuôn 26,3cmx6,3cm", "Khuôn 263x63mm", True),
		("Khuôn ring 16", "Khuôn ring 16 cm", True), ("Khuôn ring 16 x 16 cm", "Khuôn ring 16 cm", False),
		("Tủ đông 2 cánh", "Tủ đông 4 cánh", False), ("Nến sinh nhật số 1", "Nến sinh nhật số 2", False),
	):
		la("%s / %s" % (a, b), (qt.cung_loai(a, b), qt.cung_loai(b, a)), (mong, mong))


@ca("v1004 mọi cách viết của một kích thước (dấu nhân, khoảng trắng, mm, cm, dm) đều là một cỡ, và đều là tên hợp lệ")
def _cach_viet():
	def viet(so, dv):
		return ["Khuôn ring " + k for x in ("x", " x ", "X", "*", "×", " × ", "x ") for k in (
			x.join(d + dv for d in so), x.join(d + " " + dv for d in so), x.join(so) + dv, x.join(so) + " " + dv)]
	for cm, mm, dm_, khac in (
		(("16", "6"), ("160", "60"), ("1,6", "0,6"), ("16", "7")), (("30", "11", "8"), ("300", "110", "80"), ("3", "1.1", "0.8"), ("30", "11", "6"))):
		mot = viet(cm, "cm") + viet(mm, "mm") + viet(dm_, "dm")
		la("tên hợp lệ", [t for t in mot if qt.loi_ten(CC, t)], [])
		la("cùng cỡ", [(a, b) for a in mot for b in mot if not qt.cung_loai(a, b)][:5], [])
		la("khác cỡ", [(a, b) for a in mot for b in viet(khac, "cm") + viet(cm, "mm") if qt.cung_loai(a, b)][:5], [])


def _m(ma, ten, nhom=CC, tat=0):
	return frappe._dict(ma=ma, ten=ten, nhom=nhom, disabled=tat)


class _DbHang(_Db):
	def sql(self, q, t=None, as_dict=False):
		if "custom_thuong_hieu" in q:
			return [["Zuvako; Hải Âu Xanh"]]
		return super().sql(q, t, as_dict)


def _luu(ds, **k):
	db = _DbHang(ds)
	try:
		with um.patch.object(frappe, "db", db):
			mt.kiem_mon(_Item(**k))
	except frappe.ValidationError as e:
		return str(e)
	return ""


@ca("v1004 cửa lưu Item: tên sai bị chặn, cùng loại đòi lý do, mã cũ và nhóm khác không bị đụng")
def _cua_luu():
	kho = [_m("CCDC00901", "Phới lồng 35 cm"), _m("BAPK00901", "Nến xoắn bạc", "Phụ kiện cho bánh")]
	dung("hãng lấy từ ô Thương hiệu của mã khác", "Zuvako" in _luu(kho, item_code="M", item_name="Thớt Zuvako", item_group=CC))
	dung("hãng đang gõ trên chính mã này", "Mèo Mun" in _luu(kho, item_code="M", item_name="Thớt Mèo Mun", item_group=CC, custom_thuong_hieu="Mèo Mun"))
	cau = _luu(kho, item_code="M", item_name="Phới lồng 35cm inox", item_group=CC)
	dung("cùng loại: " + cau, "CCDC00901" in cau and "Vì sao cần mã riêng" in cau)
	la("có lý do", _luu(kho, item_code="M", item_name="Phới lồng 35cm inox", item_group=CC, **{mt.O_LY_DO: "Loại hàng khác hẳn"}), "")
	la("khác cỡ", _luu(kho, item_code="M", item_name="Phới lồng 45 cm", item_group=CC), "")
	la("không hỏi vì mã bán lẻ", _luu(kho, item_code="M", item_name="Nến xoắn bạc nhỏ", item_group=CC), "")
	dung("lý do không mở được tên sai", _luu(kho, item_code="M", item_name="Thớt Zuvako", item_group=CC, **{mt.O_LY_DO: "Loại hàng khác hẳn"}) != "")
	cu = {"item_name": "Phới, Zuvako", "disabled": 0}
	la("mã cũ sửa ô khác", _luu(kho, moi=False, cu=cu, item_code="CCDC00902", item_name="Phới, Zuvako", item_group=CC), "")
	la("mã cũ tắt", _luu(kho, moi=False, cu=cu, item_code="CCDC00902", item_name="Phới, Zuvako", item_group=CC, disabled=1), "")
	la("bật lại mã cũ", _luu(kho, moi=False, cu=dict(cu, disabled=1), item_code="CCDC00902", item_name="Phới, Zuvako", item_group=CC), "")
	dung("đổi tên mã cũ thành tên sai", _luu(kho, moi=False, cu=cu, item_code="CCDC00902", item_name="Phới Zuvako", item_group=CC) != "")
	la("đổi tên mã cũ thành tên đúng", _luu(kho, moi=False, cu=cu, item_code="CCDC00902", item_name="Phới dẹt", item_group=CC), "")
	la("nguyên liệu, bánh có hãng", [_luu(kho, item_code="M", item_name="Kem Zuvako 12 hộp/thùng", item_group=n, **{mt.O_LY_DO: "Khác dị ứng"})
		for n in (NL, "Bánh lạnh")], ["", ""])
	from vagabond.tai_san import NHOM_MAU
	la("mã tài sản của phần mềm", _luu(kho, item_code="TSCD-" + NHOM_MAU[0]["k"].upper(), item_name="Máy, thiết bị", item_group="Tài sản Cố định"), "")


def _cap(cmd=None, path="/api/method/x", co=None, yeu_cau=True, tt="CCDC", **k):
	d = _Item(**dict({"item_code": "GÕ TAY", "item_name": "Phới dẹt", "item_group": CC}, **k))
	d.__class__ = type("I", (_Item,), {"__setattr__": lambda s, o, v: (dict.__setitem__(s, o, v), object.__setattr__(s, o, v))[1]})
	loc = types.SimpleNamespace(form_dict={"cmd": cmd} if cmd else {}, request=types.SimpleNamespace(path=path) if yeu_cau else None)
	with um.patch.object(frappe, "local", loc, create=True), um.patch.object(frappe, "flags", frappe._dict(co or {}), create=True), \
		um.patch.object(dm, "tien_to_nhom", lambda n: tt), um.patch.object(dm, "_ma_moi", lambda t: t + "00999"):
		try:
			qt.cap_so(d)
		except frappe.ValidationError as e:
			return str(e)
	return d.get("item_code")


@ca("v1004 máy cấp số ở mọi cửa người tạo; mã do chức năng của app, bản vá, mã con giữ nguyên")
def _cap_so():
	luu = "frappe.desk.form.save.savedocs"
	la("máy tính", _cap(luu), "CCDC00999")
	la("tạo nhanh", _cap("frappe.client.insert"), "CCDC00999")
	la("gọi thẳng API", _cap(None, "/api/resource/Item"), "CCDC00999")
	la("nhập hàng loạt chạy nền", _cap(yeu_cau=False, co={"in_import": 1}), "CCDC00999")
	la("chức năng của app", _cap("vagabond.danh_muc.tao"), "GÕ TAY")
	la("chức năng của app, đường v2", _cap(None, "/api/v2/method/vagabond.danh_muc.tao"), "GÕ TAY")
	la("việc nền", _cap(yeu_cau=False), "GÕ TAY")
	for co in ("in_migrate", "in_patch", "in_install", "in_setup_wizard"):
		la(co, _cap(luu, co={co: 1, "in_import": 1}), "GÕ TAY")
	la("mã con", _cap(luu, variant_of="M"), "GÕ TAY")
	la("chưa chọn nhóm để ERPNext tự báo", _cap(luu, item_group=None), "GÕ TAY")
	dung("chưa có tên", "Chưa có tên" in _cap(luu, item_name="GÕ TAY") and "Chưa có tên" in _cap(luu, item_name=" "))
	dung("nhóm chưa khai Mã master", "Mã master" in _cap(luu, tt=""))


@ca("v1004 màn Danh mục: báo tên sai lúc đang gõ, không tạo được, hãng và quy cách vào ô riêng, tiền tố theo nhóm")
def _man():
	class Doc(types.SimpleNamespace):
		def set(self, o, v):
			setattr(self, o, v)

		def insert(self):
			self.name = self.item_code
	docs, cap = [], []

	def moi(dt):
		docs.append(Doc(flags=types.SimpleNamespace(), standard_rate=0))
		return docs[-1]

	def chay(ham, **k):
		db = _DbHang([])
		db.exists, db.get_value, db.get_default, db.commit = (lambda *a, **k: True), (lambda *a, **k: 0), (lambda *a, **k: ""), (lambda: None)
		with um.patch.object(dm, "_kiem_quyen", lambda: None), um.patch.object(dm, "_duoc_tao", lambda: True), \
			um.patch.object(dm, "_tien_to_khai", lambda n: "CCDC"), um.patch.object(dm, "_so_ke_tiep", lambda t: 5), \
			um.patch.object(dm, "_dvt_quen", lambda n: "Cái"), um.patch.object(dm, "tim_trung", lambda **k: []), \
			um.patch.object(dm, "_ma_moi", lambda t: cap.append(t) or t + "00999"), um.patch.object(dm, "_co_truong", lambda *a: True), \
			um.patch.object(frappe, "db", db), um.patch.object(frappe, "new_doc", moi, create=True):
			try:
				return ham(nhom=CC, loai="nvl", **k)
			except frappe.ValidationError as e:
				return str(e)
	k = chay(dm.xem_truoc, ten="Thớt Mèo Mun", thuong_hieu="Mèo Mun")
	dung("xem trước", k["chan"] == 1 and any("Thương hiệu" in c for c in k["canh_bao"]))
	k = chay(dm.xem_truoc, ten="Thớt gỗ", quy_cach="dày 3 cm", thuong_hieu="Mèo Mun")
	dung("tên đúng", k["chan"] == 0 and k["ten_day_du"] == "Thớt gỗ" and not any("quy tắc" in c or "Tên có" in c for c in k["canh_bao"]))
	dung("tạo tên sai", "Thương hiệu" in chay(dm.tao, ten="Thớt Zuvako") and not cap)
	dung("tiền tố khác nhóm", "CCDC" in chay(dm.tao, ten="Thớt gỗ", tien_to="ABCD") and not cap)
	la("tạo được", chay(dm.tao, ten="Thớt gỗ", quy_cach="dày 3 cm", thuong_hieu="Mèo Mun; Zuvako")["ma"], "CCDC00999")
	d = docs[-1]
	la("ô riêng", (d.item_name, d.custom_quy_cach, d.custom_thuong_hieu), ("Thớt gỗ", "dày 3 cm", "Mèo Mun; Zuvako"))


@ca("v1004 nối dây: hook cấp số, tệp form trên máy tính, và form chạy thật trong node")
def _noi_day():
	hooks = io.open(os.path.join(GOC, "hooks.py"), encoding="utf-8").read()
	khoi = hooks[hooks.index('\t"Item": {'):]
	dung("hook", '"before_naming": "vagabond.quy_tac_ma.cap_so"' in khoi[:khoi.index('"Item Alternative"')])
	dung("tệp form", '"public/js/ma_hang.js"' in hooks)
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "ma_hang_1004.js")], capture_output=True, text=True, timeout=60)
	dung((r.stdout + r.stderr)[-900:], r.returncode == 0)
