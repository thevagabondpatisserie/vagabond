"""v1308 (anh Việt 31/12/2026) chạy THẬT qua submit() của ERPNext: Kho ghi sổ phiếu nhập thì sổ tin có đúng một dòng
chuông riêng cho người lập đơn mua, số còn thiếu đọc SAU khi lõi cộng số đã nhận, không dòng nào gửi Zalo.

Nhà cung cấp, kho, mã hàng, tài khoản đều do ca tự dựng (tên KT1298); danh sách nhóm Zalo thật không được đọc.
Khung nen.py lùi hết sau mỗi ca.
"""

import json
from unittest.mock import patch

import frappe

from vagabond import kenh_zalo as kz, mua_hang, nhan_du, nhan_hang, tin_kho
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_kho_nhan_chuyen_838 import _goi, _pr_nhap
from vagabond.khung.kiem_that.thu_nhan_du_1053 import _mon, _ncc
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu, _ton

NHOM = [{"bat": 1, "chat_id": "KT1298-NHOM", "ten_nhom": "KT1298 Thu mua", "tin_nhan": "tm_hang_da_nhap, kho_da_nhap"}]


def _nguoi():
	return _luu(frappe.get_doc(dict(doctype="User", email="kt1298-%s@vi-du.vn" % frappe.generate_hash(length=8), first_name="KT1298 người đặt",
		enabled=1, send_welcome_email=0, user_type="System User", roles=[dict(role="Purchase User")]))).name


def _phieu(kho, nguoi, so=10):
	ct = cong_ty()
	ma = _mon()
	pr = _pr_nhap(ct, _ncc(), ma, kho, so)
	don = pr.items[0].purchase_order
	frappe.db.set_value("Purchase Order", don, "owner", nguoi, update_modified=False)
	return pr, don, ma


def _ghi(pr, so):
	"""Ghi sổ qua cửa của màn Nhập kho, kênh tin bật, nhóm Zalo là nhóm giả của ca. Không gửi, không rung điện thoại thật."""
	g = _goi(pr, so)
	bao = kz.bao

	def bat(*a, **k):
		# Khung bench tắt kênh bằng cờ này; mở đúng trong lời gọi để đi hết đường ghi sổ tin thật.
		co = frappe.flags.vagabond_kiem_that
		frappe.flags.vagabond_kiem_that = False
		try:
			return bao(*a, **k)
		finally:
			frappe.flags.vagabond_kiem_that = co
	with patch.object(kz, "_bat", lambda: True), patch.object(kz, "_cac_nhom", lambda: [dict(n) for n in NHOM]), patch.object(kz, "bao", bat), \
			patch.object(frappe.db, "after_commit", type(frappe.db.after_commit)()):
		nhan_hang.ghi_phieu_nhap(json.dumps(g["doc"]), json.dumps(g["dong"]))


def _tin(phieu):
	return frappe.get_all("Vagabond Tin Kenh", filters={"ma_tin": "tm_hang_da_nhap", "nguon": phieu},
		fields=["nhom", "chat_id", "trang_thai", "nguoi_giu", "noi_dung"], limit_page_length=0)


@ca("v1308 thật: đặt 10 nhận 7, người đặt có đúng một dòng chuông ghi còn thiếu 3, không dòng Zalo nào; tin của Kho vẫn như cũ")
def _thieu():
	u = _nguoi()
	kho, _tk = _kho_rieng(cong_ty(), "1298A")
	pr, don, ma = _phieu(kho, u)
	_ghi(pr, 7)
	la("kho cộng đúng", _ton(ma, kho), 7.0)
	ds = _tin(pr.name)
	la("một dòng, đúng người, chỉ trong app", [(d.chat_id or "", d.trang_thai, d.nguoi_giu) for d in ds], [("", kz.TRONG_APP, u)])
	chu = ds[0].noi_dung
	dung("số nhận, số thiếu, link mở đúng đơn: " + chu[:300], "Thiếu 1 món" in chu and "còn thiếu 3 theo đơn" in chu and "/don-mua-hang?mo=%s" % don in chu)
	la("tin Đã nhập của Kho vẫn vào nhóm", frappe.db.count("Vagabond Tin Kenh", {"ma_tin": "kho_da_nhap", "chat_id": "KT1298-NHOM", "noi_dung": ["like", "%" + pr.name + "%"]}), 1)


@ca("v1308 thật: người đặt đã khoá tài khoản thì tin vào chuông chung, không mất; người đặt tự ghi sổ thì không báo; tin gãy thì phiếu vẫn vào sổ")
def _canh():
	u = _nguoi()
	frappe.db.set_value("User", u, "enabled", 0)
	# Cả ca một kho: lõi nhớ tài khoản kho theo lượt gọi, dựng thêm kho giữa chừng thì ghi sổ gãy.
	kho, _tk = _kho_rieng(cong_ty(), "1298B")
	pr, _don, _ma = _phieu(kho, u)
	_ghi(pr, 10)
	la("chuông của bộ phận", [(d.chat_id or "", d.trang_thai, d.nguoi_giu or "") for d in _tin(pr.name)], [("", kz.TRONG_APP, "")])
	pr, _don, _ma = _phieu(kho, frappe.session.user)
	_ghi(pr, 10)
	la("tự ghi sổ thì thôi", _tin(pr.name), [])
	pr, _don, ma = _phieu(kho, _nguoi())

	def gay(*a, **k):
		raise RuntimeError("gãy thử")
	with patch.object(tin_kho, "tin_nguoi_dat", gay):
		_ghi(pr, 10)
	la("phiếu vẫn vào sổ, kho vẫn cộng", (frappe.db.get_value("Purchase Receipt", pr.name, "docstatus"), _ton(ma, kho), _tin(pr.name)), (1, 10.0, []))


@ca("v1308 thật: chi tiết đơn mua trả ảnh phiếu giao của từng đợt đã nhận")
def _anh():
	kho, _tk = _kho_rieng(cong_ty(), "1298C")
	pr, don, _ma = _phieu(kho, _nguoi())
	_ghi(pr, 4)
	o = [x for x in nhan_du.O_ANH if nhan_du.co_o("Purchase Receipt", x)]
	if o:
		frappe.db.set_value("Purchase Receipt", pr.name, o[0], "/files/kt1298-gia.jpg", update_modified=False)
	ls = mua_hang.xem_po(don)["lich_su_nhan"]
	la("một đợt", [(x["name"], x["sl"], x["anh"]) for x in ls], [(pr.name, 4.0, ["/files/kt1298-gia.jpg"] if o else [])])
