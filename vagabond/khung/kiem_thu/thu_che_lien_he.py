"""Codex #1228: người chỉ được thêm ô xem không nhận được liên hệ của khách qua BẤT KỲ cửa đọc nào,
và danh sách Đơn hàng của họ theo đúng ngày giao đã dời như mọi người khác.

Mỗi ca chạy đúng hàm sản phẩm, chỉ thay bảng dữ liệu; soi cả cục trả về, không soi từng ô.
"""
import copy
import json
from contextlib import ExitStack
from unittest.mock import patch

import frappe

from vagabond.khung.kiem_thu.nen import ca, la
# Nạp trước: ca này dựng frappe.rate_limiter giả cho banh_si.
from vagabond.khung.kiem_thu import thu_quyen_b2b2_1 as mot, thu_quyen_b2b2_2 as hai, thu_quyen_bon_o as bon
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
from vagabond import banh_si as bs, che_lien_he as che

SDT, EMAIL, DIA_CHI, GHI_CHU = "0900000009", "khach@example.invalid", "9 Đường Giả Thử", "Gọi 0900000009 trước"
TEP = "/private/files/da-ky.pdf"
LO = (SDT, EMAIL, DIA_CHI, TEP)


def _sach(kq, ten):
	chu = json.dumps(kq, ensure_ascii=False, default=str)
	for x in LO:
		assert x not in chu, (ten, x, chu[max(0, chu.find(x) - 80):chu.find(x) + 40])
	return chu


def _them(r, them, kw):
	"""Dòng mẫu có thêm liên hệ, nhưng chỉ ở những cột câu đọc thật sự xin (như máy chủ thật)."""
	cot = kw.get("fields") or []
	return Dong(dict(r, **{k: v for k, v in them.items() if k in cot or "*" in cot}))


@ca("che liên hệ: ô có chữ thì che, ô trống giữ trống, ghi chú bỏ hẳn; nhật ký sửa hợp đồng cũng che")
def _thuan():
	d = che.che({"sdt": SDT, "email": "", "dia_chi": DIA_CHI, "ghi_chu": GHI_CHU, "ten": "Khách thử"})
	la("che đúng ô", d, {"sdt": che.AN, "email": "", "dia_chi": che.AN, "ghi_chu": "", "ten": "Khách thử"})
	ds = che.che_khac_biet([{"truong": "dt_ky_a", "tu": "", "den": SDT}, {"truong": "gia_tri", "tu": 1, "den": 2}])
	la("nhật ký", ds, [{"truong": "dt_ky_a", "tu": "", "den": che.AN}, {"truong": "gia_tri", "tu": 1, "den": 2}])


@ca("che liên hệ: Khách sỉ (đăng ký, danh sách, bảng giá, người đặt, hợp đồng) không lộ số, email, địa chỉ, tệp")
def _khach_si():
	from vagabond import gia_si as gs, tim_kiem
	with _world(["BSIKH"], scope=["BSIKH"]), mot.du_lieu_bsikh():
		goc = frappe.get_all
		them = dict(sdt=SDT, email=EMAIL, dia_chi=DIA_CHI, ghi_chu=GHI_CHU, vgb_si_sdt=SDT, vgb_si_gpkd=TEP)

		def doc(dt, **kw):
			return [_them(r, them, kw) for r in goc(dt, **kw)]
		kh = Dong(dict(them, name="KH-THU", customer_name="Quán thử", vgb_si_web=1, image=""))
		with patch.object(frappe, "get_all", side_effect=doc), patch.object(frappe.db, "get_value", side_effect=lambda *a, **k: copy.deepcopy(kh)), \
				patch.dict(bs.__dict__, {"nguoi_dat_cua": lambda *a: [dict(ten="Người đặt", sdt=SDT, email=EMAIL)]}), \
				patch.object(gs, "hd_cua_khach", return_value=[Dong(name="HD-GIA", tep=TEP)]):
			for ten, kq in (("đăng ký", bs.ds_dang_ky()["rows"]), ("khách", bs.ds_khach()["rows"]), ("bảng giá", bs.bang_gia("KH-THU"))):
				assert kq, ten
				_sach(kq, ten)
			with patch.object(tim_kiem, "them_loc", side_effect=lambda loc, *a: loc) as loc:
				bs.ds_khach(tim=SDT)
			assert "vgb_si_sdt" not in loc.call_args.args[3] and "customer_name" in loc.call_args.args[3]


@ca("che liên hệ: Đơn sỉ (danh sách, chi tiết) che người đặt, bỏ ghi chú")
def _don_si():
	du = json.dumps(dict(nguoi_dat=dict(ten="Người đặt", sdt=SDT, email=EMAIL), nguoi=dict(ten="Người đặt", sdt=SDT, email=EMAIL),
		dia_chi=DIA_CHI, ghi_chu=GHI_CHU))
	with _world(["BSI"], scope=["BSI"]), mot.du_lieu_bsi():
		goc_sql, goc_gt = frappe.db.sql, frappe.db.get_value

		def gan(r):
			return Dong(dict(r, vgb_si_du_lieu=du)) if isinstance(r, dict) else r
		with patch.object(frappe.db, "sql", side_effect=lambda *a, **k: [gan(r) for r in goc_sql(*a, **k)]), \
				patch.object(frappe.db, "get_value", side_effect=lambda *a, **k: gan(goc_gt(*a, **k))):
			ds, ct = bs.ds_don()["rows"], bs.xem_don("SO-THU-A")
	assert ds and "Người đặt" in _sach(ds, "danh sách đơn sỉ")
	assert "Người đặt" in _sach(ct, "chi tiết đơn sỉ")


@ca("che liên hệ: Hợp đồng (danh sách, chi tiết, tờ in) và phiếu thu không lộ người ký, địa chỉ, bản đã ký")
def _hop_dong():
	from vagabond import hop_dong as hd, hop_dong_pdf as pdf, thu_hop_dong as th
	them = dict(sdt=SDT, dt_ky_a=SDT, email=EMAIL, email_ky_a=EMAIL, dia_chi=DIA_CHI, ghi_chu=GHI_CHU, tep_hop_dong_chot=TEP, phu_luc_scan=TEP)
	with _world(["HDG"], scope=["HDG"]), mot.du_lieu_hdg():
		goc_ds, goc_doc = frappe.get_all, frappe.get_doc

		class Doc(Dong):
			def as_dict(self):
				return Dong(self)
		with patch.object(frappe, "get_all", side_effect=lambda dt, **kw: [_them(r, them, kw) for r in goc_ds(dt, **kw)]), \
				patch.object(frappe, "get_doc", side_effect=lambda dt, ten: Doc(dict(goc_doc(dt, ten), **them))):
			ds = hd.danh_sach()
			assert [r["name"] for r in ds["rows"]] == ["HD-THU-A"]
			_sach(ds, "danh sách hợp đồng")
			ct = hd.chi_tiet("HD-THU-A")
			_sach(ct, "chi tiết hợp đồng")
			assert ct["hop_dong"]["phu_luc_scan"] == che.AN_TEP
			with patch.object(pdf, "_ben_b", return_value={}), patch.object(frappe.db, "exists", return_value=True):
				_sach(pdf._doc_chi_tiet("HD-THU-A", cong_ty="CT-THU-A", chi_doc=True), "dữ liệu tờ in hợp đồng")
	phieu = dict(name="PT-THU", hop_dong="HD-THU-A", trang_thai="", so_tien=100, da_thu=0, email_gui_toi=EMAIL, dien_thoai=SDT, dia_chi=DIA_CHI)
	with patch.object(th, "_hop_dong_doc", return_value=["HD-THU-A"]), patch.object(frappe, "get_all", return_value=[Dong(phieu)]), \
			patch.object(frappe.db, "get_value", return_value="HD-THU-A"), patch.object(frappe.db, "exists", return_value=True), \
			patch.object(frappe, "get_doc", return_value=Doc(phieu)):
		_sach(th._doc_ds_phieu("HD-THU-A", cong_ty="CT-THU-A", chi_doc=True), "danh sách phiếu thu")
		_sach(th._doc_xem_phieu("PT-THU", cong_ty="CT-THU-A", chi_doc=True), "phiếu thu")


@ca("che liên hệ: Vận đơn che địa chỉ, số người nhận, bỏ toạ độ và link hãng")
def _van_don():
	from vagabond import van_don as vd
	with _world(["VD"], scope=["VD"]), hai.du_lieu_vd():
		goc, goc_ds = frappe.db.get_value, frappe.get_all
		them = dict(sdt=SDT, sdt_nhan=SDT, dia_chi=DIA_CHI, ghi_chu=GHI_CHU, lat=10.1, lng=106.1, tracking_url="https://thu.invalid/theo-doi")

		def gv(dt, *a, **k):
			r = goc(dt, *a, **k)
			return Dong(dict(r, **them)) if dt == "Van Don" and isinstance(r, dict) else r
		with patch.object(frappe.db, "get_value", side_effect=gv), \
				patch.object(frappe, "get_all", side_effect=lambda dt, **k: [_them(r, them, k) if dt == "Van Don" else r for r in goc_ds(dt, **k)]):
			for ten, kq in (("danh sách", vd.danh_sach_vd("2026-12-28")), ("chi tiết", vd.chi_tiet_vd("VD-A")), ("phiếu in", vd.phieu_in_vd(["VD-A"]))):
				assert kq, ten
				chu = _sach(kq, ten)
				assert "theo-doi" not in chu and "106.1" not in chu, ten


@ca("che liên hệ: Hoàn tiền, Phiếu huỷ che số khách; uỷ nhiệm chi chỉ báo đã có; ô tìm không dò được số")
@cua_ban_that()
def _hoan_huy():
	from vagabond import hoan_tien as ht, don_huy as dh, tim_kiem
	with _world(["HT", "PHHUY"], scope=["HT", "PHHUY"]), bon.du_lieu_ht():
		goc = frappe.get_all
		tep = {"PC-THU-A": [dict(name="F-UNC", url=TEP)]}
		with patch.object(frappe, "get_all", side_effect=lambda dt, **k: [_them(r, dict(sdt=SDT, ghi_chu=GHI_CHU), k) if dt == ht.DT else r for r in goc(dt, **k)]), \
				patch.object(dh, "_tep_dinh_kem", side_effect=lambda dt, ds: copy.deepcopy(tep) if dt != ht.DT else {}):
			kq = dh.ds_phieu()
			_sach(kq, "phiếu huỷ")
			d = kq["dong"][0]
			assert (d["chi_doc"], d["co_unc"], d["so_unc"], d["unc"]) == (1, 1, 1, []), d
			_sach(ht.ds(), "hoàn tiền")
		with patch.object(tim_kiem, "them_loc", side_effect=lambda loc, *a: loc) as loc:
			dh.ds_phieu(tim=SDT)
		assert not {"sdt", "ma_gd", "so_tk", "ten_tk"} & set(loc.call_args.args[3])


@ca("che liên hệ: Đơn giao quầy, Thu đơn web không lộ địa chỉ giao và ghi chú; điểm khách tới lấy vẫn hiện")
@cua_ban_that()
def _quay():
	from vagabond import don_quay as q, thu_ho_quay as t
	for ma, gia, goi in (("DGQ", hai.du_lieu_dgq, q.danh_sach), ("TDW", hai.du_lieu_tdw, t.danh_sach_tdw)):
		for tu_lay in (0, 1):
			noi = "Cửa hàng thử" if tu_lay else DIA_CHI
			with _world([ma], scope=[ma]), gia():
				goc = frappe.get_all
				snap = json.dumps(dict(dia_chi=noi, diem_lay_ten=noi, ghi_chu=GHI_CHU, mon=[], hoa_don=dict(name="Công ty thử", email=EMAIL, address=DIA_CHI)))
				with patch.object(frappe, "get_all", side_effect=lambda dt, **k: [_them(r, dict(dien_thoai=SDT, tu_lay=tu_lay, dia_chi=noi, snapshot=snap, vgb_gsm_link="https://thu.invalid/theo-doi"), k) for r in goc(dt, **k)]):
					kq = goi()["ds"]
				assert kq, ma
				assert "theo-doi" not in _sach(kq, ma), ma
				if ma == "TDW":
					assert kq[0]["noi"].startswith("Đang ẩn") == (not tu_lay)


@ca("Đơn hàng người chỉ xem: đơn dời ngày giao hiện ở ngày mới, mất ở ngày cũ, y như người có vai")
def _don_doi_ngay():
	from vagabond import thu_ho_quay, van_don
	from vagabond.khung.kiem_thu import thu_so_don_745 as cu
	d5, d8, d30, d6 = (cu._ngay(cu.HOM_NAY, n) for n in (5, 8, 30, 6))

	def xem(tu, den, chi_doc):
		trong = lambda **k: {"rows": []}  # noqa: E731
		so_don, bang, va, _pe = cu._vao(cu._bang_doi_lich(), tkr=trong, si=trong)
		ten = lambda dt: lambda ct: [r["name"] for r in cu._bang_doi_lich()[dt]]  # noqa: E731
		# SQL phạm vi công ty có ca riêng chạy trên sqlite: ở đây mọi đơn mẫu đều cùng công ty.
		va += [patch.object(thu_ho_quay, "_ten_don_doc", side_effect=ten("Vagabond Don Web")), patch.object(van_don, "_ten_van_don_doc", side_effect=ten("Van Don")),
			patch.object(so_don, "_ten_chat_doc", side_effect=ten("Vagabond Don Hop Thu"))]
		with ExitStack() as st:
			for v in va:
				st.enter_context(v)
			kq = so_don._doc_danh_sach(tu, den, **(dict(cong_ty="CT-THU") if chi_doc else {}))
		return sorted((r["ma"], r["nguon"], r["ngay"]) for r in kq["rows"] if r["ma"] in ("91007", "91008"))

	for tu, den, mong in ((d5, d5, []), (d8, d8, [("91007", "web", d8)]), (d30, d30, []), (d6, d6, [("91008", "chat", d6)])):
		for chi_doc in (False, True):
			got = xem(tu, den, chi_doc)
			assert got == mong, (tu, "chỉ xem" if chi_doc else "có vai", got, mong)



@ca("Đơn hàng người chỉ xem: tiền, trạng thái, trễ, điểm của MỌI đơn mẫu y như người có vai, không lộ phiếu đặt")
def _don_cung_so():
	from vagabond import thu_ho_quay, van_don
	from vagabond.khung.kiem_thu import thu_so_don_745 as cu
	# So nguyên dòng chứ không so từng nguồn: bước nào chỉ chạy cho người có vai mà đổi số thì đỏ ở đây.
	CHUNG = ("ma", "nguon", "ngay", "gio", "diem", "tien", "thu", "tt", "nhan_tt", "nhom", "tre", "o", "tu_lay", "khach", "dat")

	def xem(chi_doc):
		bang, tien = cu._bang_cht()
		trong = lambda **k: {"rows": []}  # noqa: E731
		so_don, _b, va, _pe = cu._vao(bang, cht=cu._cht_gia(tien, []), tkr=trong, si=trong)
		ten = lambda dt: lambda ct: [r["name"] for r in bang[dt]]  # noqa: E731
		va += [patch.object(thu_ho_quay, "_ten_don_doc", side_effect=ten("Vagabond Don Web")), patch.object(van_don, "_ten_van_don_doc", side_effect=ten("Van Don")),
			patch.object(so_don, "_ten_chat_doc", side_effect=ten("Vagabond Don Hop Thu"))]
		with ExitStack() as st:
			for v in va:
				st.enter_context(v)
			return so_don._doc_danh_sach(**(dict(cong_ty="CT-THU") if chi_doc else {}))["rows"]

	co_vai, chi_xem = xem(False), xem(True)
	so = lambda rows: sorted([[k, str(r.get(k))] for k in CHUNG] for r in rows)  # noqa: E731
	assert len(co_vai) > 10
	for a, b in zip(so(co_vai), so(chi_xem)):
		assert a == b, (a, b)
	assert len(co_vai) == len(chi_xem)
	theo = {r["ma"]: r for r in chi_xem}
	assert [(theo["CHT-0000%d" % i]["tt"], theo["CHT-0000%d" % i]["thu"], theo["CHT-0000%d" % i]["tien"]) for i in (1, 3, 5)] == [
		("cho_giao", 300000, 400000), ("cho_giao", 0, 350000), ("da_giao", 0, 250000)]
	assert not [r["ma"] for r in chi_xem if {"so", "_so", "sua"} & set(r)]
