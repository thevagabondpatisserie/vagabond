"""v1055: báo giá, hợp đồng tự đổi 8% và 10% theo ngày giao.

Anh Việt 25/12/2026: không bắt Sales nhớ để 10% cho tiệc từ 01/01/2027, máy
phải tự làm. Ca chốt: đổi ngày giao qua lại, dòng Sales tự chọn 10%, tờ khách
đã cầm không bị sửa, và màn trên máy khách ra đúng số của máy chủ.
"""
import copy
import datetime
import json
import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond import bao_gia as bg, hop_dong_pdf as hp, thue_ban_ra as tb
from vagabond.khung.kiem_thu.nen import ca, dung, la

HAN = datetime.date(2026, 12, 31)





class To:
	def __init__(self, **k):
		self.__dict__.update(k)

	def get(self, k, m=None):
		v = self.__dict__.get(k)
		return m if v is None else v

	def set(self, k, v):
		self.__dict__[k] = v


def to(muc=(8, 8), gom=1, kieu=bg.KT_DONG, **k):
	d = dict(kieu_thue=kieu, thue_pt=8, thue_goc=0, thue_phi_giao_pt=0, thue_phi_goc=0, phi_giao=0, chiet_khau_pt=0,
		kieu_ck="", dat_coc_pt=50, gia_da_gom_vat=gom, trang_thai="Nháp", ngay_bao_gia="2026-12-25", ngay_giao=None,
		dong=[To(so_luong=1, don_gia=1080000, chiet_khau=0, kieu_ck="", thue_pt=m, thue_goc=0) for m in muc])
	d.update(k)
	return To(**d)


def luc(hom_nay="2026-12-25", han=HAN):
	"""Đặt hôm nay và hạn 8%."""
	class _L:
		def __enter__(self):
			self.p = [patch.object(bg, "nowdate", lambda: hom_nay), patch.object(tb, "han_8", lambda: han),
				patch.object(bg.frappe, "copy_doc", copy.deepcopy, create=True)]
			for x in self.p:
				x.start()

		def __exit__(self, *a):
			for x in self.p:
				x.stop()
	return _L()


def muc(t):
	return [d.thue_pt for d in t.dong]


@ca("v1055 báo giá: ngày giao quyết định 8 hay 10; đổi ngày qua lại vẫn đúng, dòng tự chọn 10, 5, 0 đứng yên")
def _ngay_giao():
	with luc():
		t = to((8, 10, 5, 0))
		for ngay, mong in (("2026-12-31", [8, 10, 5, 0]), ("2027-01-01", [10, 10, 5, 0]), ("2027-02-10", [10, 10, 5, 0]),
				("2026-12-30", [8, 10, 5, 0]), (datetime.date(2027, 1, 1), [10, 10, 5, 0]), (None, [8, 10, 5, 0])):
			t.ngay_giao = ngay
			bg.ap_thue(t)
			la("giao %s" % ngay, muc(t), mong)
		la("báo có đổi hay không", (bg.ap_thue(to(ngay_giao="2027-01-02")), bg.ap_thue(to(ngay_giao="2026-12-30"))), (True, False))
	with luc(han=datetime.date(2027, 6, 30)):
		t = to(ngay_giao="2027-01-02")
		bg.ap_thue(t)
		la("được gia hạn", muc(t), [8, 8])


@ca("v1055 báo giá chưa có ngày giao: tờ Nháp nằm qua năm tính 10%, tờ khách đã cầm giữ theo ngày báo giá")
def _chua_ngay():
	with luc("2027-01-03"):
		for tt, mong in (("Nháp", [10, 10]), ("Đã gửi khách", [8, 8]), ("Khách duyệt", [8, 8])):
			t = to(trang_thai=tt)
			bg.ap_thue(t)
			la(tt, muc(t), mong)


@ca("v1055 tiền: giá đã gồm VAT thì khách trả nguyên số cũ, giá chưa gồm thì tổng tăng đúng phần thuế")
def _tien():
	with luc():
		for gom, truoc, sau in ((1, (2160000, 160000), (2160000, 196364)), (0, (2332800, 172800), (2376000, 216000))):
			t = to(gom=gom)
			for ngay, mong in (("2026-12-31", truoc), ("2027-01-01", sau), ("2026-12-31", truoc)):
				t.ngay_giao = ngay
				bg.ap_thue(t)
				bg._tinh(t)
				la("gồm VAT %s, giao %s" % (gom, ngay), (t.tong_cong, t.thue_tien), mong)
		t = to(gom=0, kieu=bg.KT_TO, ngay_giao="2027-01-01")
		bg.ap_thue(t)
		bg._tinh(t)
		la("tờ cách cũ, thuế cả tờ", (t.thue_pt, t.tong_cong), (10, 2376000))
		t = to(phi_giao=108000, thue_phi_giao_pt=8, ngay_giao="2027-01-01")
		bg.ap_thue(t)
		la("phí giao cùng đổi", (t.thue_phi_giao_pt, t.thue_phi_goc), (10, 8))


@ca("v1055 lên hợp đồng: tính theo ngày sự kiện trên bản sao, tờ khách đã cầm KHÔNG đổi một số")
def _hop_dong():
	with luc():
		t = to(gom=0, trang_thai="Khách duyệt")
		bg._tinh(t)
		truoc = json.dumps(t.__dict__, default=lambda o: getattr(o, "__dict__", str(o)), sort_keys=True)
		la("giao 2027", bg.ban_theo_ngay(t, "2027-01-05").tong_cong, 2376000)
		la("giao 2026", bg.ban_theo_ngay(t, "2026-12-31").tong_cong, 2332800)
		la("tờ gốc nguyên", json.dumps(t.__dict__, default=lambda o: getattr(o, "__dict__", str(o)), sort_keys=True), truoc)


@ca("v1055 PDF hợp đồng: bảng hàng luôn cùng số với giá trị hợp đồng, tờ đã chốt tổng cũ không bị đổi bảng")
def _pdf():
	with luc():
		t = to(gom=0, trang_thai="Khách duyệt")
		bg._tinh(t)
		for gt, ngay, mong in ((2376000, "2027-01-05", 10), (2332800, "2027-01-05", 8), (2332800, "2026-12-31", 8)):
			la("giá trị %s giao %s" % (gt, ngay), hp._bao_gia_theo_hop_dong(t, {"gia_tri": gt, "ngay_su_kien": ngay}).dong[0].thue_pt, mong)
		la("lên hợp đồng 10%, dời về tháng 12 mà giữ tổng", hp._bao_gia_theo_hop_dong(t, {"gia_tri": 2376000, "ngay_su_kien": "2026-12-30"}).dong[0].thue_pt, 10)
		t = to(trang_thai="Khách duyệt")
		bg._tinh(t)
		la("giá gồm VAT, giao 2027", hp._bao_gia_theo_hop_dong(t, {"gia_tri": 2160000, "ngay_su_kien": "2027-01-05"}).dong[0].thue_pt, 10)
		la("chưa có ngày sự kiện thì theo ngày ký", hp._bao_gia_theo_hop_dong(t, {"gia_tri": 2160000, "ngay_ky": "2026-12-28"}).dong[0].thue_pt, 8)


@ca("v1055 màn báo giá: chọn ngày giao là đổi thuế ngay, ra đúng số máy chủ tính, hộp hợp đồng nói tổng mới")
def _man():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "thue_bao_gia_1055.js")], capture_output=True, text=True, timeout=60)
	dung("hành vi màn: " + (r.stdout + r.stderr)[-900:], r.returncode == 0)
	# Cùng bộ số, máy chủ và máy khách phải ra một kết quả.
	for bo in json.loads(r.stdout.split("SO:")[1]):
		with luc("2026-12-25"):
			t = to(bo["muc"], bo["gom"], kieu=bo["kieu"], ngay_giao=bo["ngay"], phi_giao=108000, thue_phi_giao_pt=8, chiet_khau_pt=7)
			bg.ap_thue(t)
			bg._tinh(t)
			la("hai bên %s" % bo, [t.tong_cong, t.thue_tien, muc(t)], bo["ra"])


@ca("v1055 lưu từ Desk: tờ Nháp tính lại thuế và tổng kể cả khi chọn luôn Đã gửi khách; tờ khách đã cầm và tờ mẫu giữ nguyên")
def _luu_desk():
	with luc():
		t = to(gom=0, trang_thai="Đã gửi khách", ngay_giao="2027-01-05")
		la("có tính lại", bg.chuan_hoa_khi_luu(t, to(gom=0)), True)
		la("mức, tổng", (muc(t), t.tong_cong), ([10, 10], 2376000))
		for cu in ("Đã gửi khách", "Khách duyệt", "Đã lên hợp đồng"):
			g = to(gom=0, trang_thai=cu, ngay_giao="2027-01-05", tong_cong=2332800)
			la(cu + " giữ nguyên", (bg.chuan_hoa_khi_luu(g, to(trang_thai=cu)), muc(g), g.tong_cong), (False, [8, 8], 2332800))
			dung(cu + " có câu nhắc", "Tạo phiên bản kế tiếp" in bg.nhac_giu_thue(g, to(trang_thai=cu)))
			la(cu + " không dời ngày thì không nhắc", bg.nhac_giu_thue(to(trang_thai=cu), to(trang_thai=cu)), "")
		la("tờ mẫu", bg.chuan_hoa_khi_luu(to(la_mau=1, ngay_giao="2027-01-05")), False)
		la("nháp dời ngày không nhắc", bg.nhac_giu_thue(to(ngay_giao="2027-01-05"), to()), "")
	with luc("2027-01-03"):
		t = to(gom=0, trang_thai="Đã gửi khách")
		bg.chuan_hoa_khi_luu(t, to(gom=0))
		la("nháp tháng 12 chưa có ngày giao, gửi từ Desk năm 2027", muc(t), [10, 10])
		t = to(gom=0, trang_thai="Đã gửi khách")
		bg.chuan_hoa_khi_luu(t)
		la("nhập lại tờ đã gửi tháng 12: không đổi", muc(t), [8, 8])
