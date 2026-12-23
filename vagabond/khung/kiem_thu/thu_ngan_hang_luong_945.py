"""Ca kiểm v945: hồ sơ chuyển từ iPOS mang tên ngân hàng kiểu iPOS ("TPBank"). Chọn đúng dòng trong danh
mục rồi Lưu phần này vẫn báo "Ngân hàng TPBank không có trong danh mục" (kế toán báo 22/12/2026), vì
bổ sung sau duyệt giữ nguyên ô đã có. Dữ liệu giả."""

import json
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import ngan_hang as nh

TPB = "TPB - Ngân hàng TMCP Tiên Phong"
VCB = "VCB - Ngân hàng TMCP Ngoại thương Việt Nam"


class _Doc(NS):
	def get(self, k, d=None):
		return getattr(self, k, d)

	def set(self, k, v):
		setattr(self, k, v)


class Loi(Exception):
	pass


def _luu(cu, chon, bo_sung=True, stk="0000 0012 34", stk_cu="0000001234"):
	"""Chạy THẬT luu_phan("ngan_hang"): cu là tên đang lưu trên hồ sơ, chon là tên màn gửi lên."""
	doc = _Doc(name="HSNS-GIA-1", ngan_hang=cu, so_tai_khoan=stk_cu, chu_tai_khoan="", flags=NS(get=lambda k: bo_sung))
	co = {t for t, _h in nh.doc_danh_muc()}

	def throw(m, *a, **k):
		raise Loi(m)
	nk = []
	with patch.object(hs_m, "_mo_de_sua", lambda ma, ban: (doc, None)), patch.object(hs_m, "_phan_mo", lambda d, p: True), \
			patch.object(hs_m, "_hom_nay", lambda: "2026-12-22"), patch.object(hs_m, "_luu", lambda d: None), \
			patch.object(hs_m, "_cho_man", lambda d: {}), patch.object(hs_m, "_ghi_nk", lambda d, viec, ct="": nk.append((viec, ct))), \
			patch.object(hs_m.frappe, "throw", throw), \
			patch.object(hs_m.frappe, "db", NS(exists=lambda dt, ten: ten if ten in co else None)):
		ra = hs_m.luu_phan("HSNS-GIA-1", "ngan_hang", json.dumps({"ngan_hang": chon, "so_tai_khoan": stk,
			"chu_tai_khoan": "Nguyễn Văn Giả"}), 1)
	return doc, ra.get("giu_nguyen"), nk


@ca("v945 hồ sơ iPOS đã duyệt ghi TPBank: chọn TPB trong danh mục thì lưu được, đổi về đúng tên danh mục, điền được tên chủ tài khoản")
def _luu_duoc():
	doc, giu, nk = _luu("TPBank", TPB)
	la("tên ngân hàng, chủ tài khoản, số cũ", (doc.ngan_hang, doc.chu_tai_khoan, doc.so_tai_khoan), (TPB, "NGUYEN VAN GIA", "0000001234"))
	la("không báo ô nào giữ nguyên (số chỉ khác dấu cách)", giu, [])
	dung("nhật ký ghi tên cũ", ("Đổi tên ngân hàng theo danh mục", "TPBank thành " + TPB) in nk)
	doc, _g, _nk = _luu("TPBank", "TPBank")
	la("không chọn lại vẫn lưu được", doc.ngan_hang, TPB)
	doc, giu, _nk = _luu("TPBank", TPB, stk="0000001234", stk_cu="0000 001 234")
	la("số cũ iPOS ghi có dấu cách: cùng số thì không báo giữ nguyên", (giu, doc.so_tai_khoan), ([], "0000 001 234"))
	doc, _g, _nk = _luu("TPBank", "TPBank", bo_sung=False)
	la("hồ sơ chưa duyệt cũng vậy", doc.ngan_hang, TPB)


@ca("v945 ngân hàng đã duyệt khác ngân hàng vừa chọn thì giữ nguyên và NÓI RÕ, không báo Đã lưu suông")
def _giu_va_noi():
	doc, giu, _nk = _luu("Vietcombank", TPB, stk="0000009999")
	la("giữ ngân hàng và số đã duyệt", (doc.ngan_hang, doc.so_tai_khoan), (VCB, "0000001234"))
	la("màn biết ô nào giữ nguyên", giu, ["ngân hàng", "số tài khoản"])
	la("hồ sơ chưa duyệt thì đổi được bình thường", _luu("Vietcombank", TPB, bo_sung=False)[:2][0].ngan_hang, TPB)


@ca("v945 tên cũ máy không nhận ra chắc chắn thì nhận ngân hàng người dùng chọn; chưa chọn thì báo chọn lại, không đoán")
def _khong_doan():
	doc, giu, nk = _luu("Ngân hàng Lạ Giả", VCB)
	la("nhận lựa chọn", (doc.ngan_hang, giu), (VCB, []))
	dung("nhật ký", any("Ngân hàng Lạ Giả thành" in ct for _v, ct in nk))
	for chon in ("Ngân hàng Lạ Giả", ""):
		try:
			_luu("Ngân hàng Lạ Giả", chon)
			dung("chưa chọn lại thì phải báo", False)
		except Loi as e:
			dung("câu báo", "Chọn lại trong danh sách" in str(e))


@ca("v945 tên gọi quen của các ngân hàng hay gặp đều đổi được; BVBank không bị đoán thành Timo")
def _ten_quen():
	ds = nh.doc_danh_muc()
	for t, ma in (("TPBank", "TPB"), ("Vietcombank", "VCB"), ("Techcombank", "TCB"), ("MB Bank", "MB"), ("ACB", "ACB"), ("BIDV", "BIDV"),
			("VietinBank", "VIETINBANK"), ("Agribank", "VBA"), ("VPBank", "VPB"), ("Sacombank", "STB"), ("VIB", "VIB"), ("HDBank", "HDB"),
			("Shinhan Bank", "SHBVN"), ("SeABank", "SEAB"), ("Eximbank", "EIB"), ("Nam A Bank", "NAMABANK")):
		la(t, nh.ten_chac(t, ds).split(" - ")[0], ma)
	for t in ("BVBank", "Nam Á", "DongA Bank", "", None):
		la("không chắc: %s" % t, nh.ten_chac(t, ds), "")


@ca("v945 nhập lại bảng iPOS: TPBank và tên danh mục là cùng ngân hàng, không báo Ngân hàng khác; khác ngân hàng vẫn báo")
def _khac_biet():
	la("cùng", ch.khac_biet({"ngan_hang": "TPBank"}, {"ngan_hang": TPB}), [])
	la("khác", ch.khac_biet({"ngan_hang": "TPBank"}, {"ngan_hang": VCB}), ["Ngân hàng"])
	la("hồ sơ chưa có", ch.khac_biet({"ngan_hang": "TPBank"}, {}), ["Ngân hàng"])
