"""v1041: máy đọc bill, duyệt gộp và Thưởng nhân viên của Thanh toán nội bộ, trên ERPNext thật.

Dữ liệu giả, người giả của ca, kỳ công tháng 3 và 4 năm 2001. Không gọi AI thật: `_hoi_ai` được thay.
"""
import base64
import contextlib
import io
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import today

from vagabond import bang_ns
from vagabond import cham_cong as cc
from vagabond import de_nghi_chi as dc
from vagabond import luong_ky as lk
from vagabond import tep_dinh_kem as td
from vagabond import ttnb_may_soat as ms
from vagabond import ttnb_thuong as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_doi_soat_vendor_579 import _pdf_hop_le
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi

MUA, KE_TOAN, GIAM_DOC = {"AP Officer"}, {"AP Kiểm soát (FIN)"}, {"AP Giám đốc"}


def _tep(chu):
	r = td.nap_tam(ten="bill-gia-1040.pdf", noi_dung=base64.b64encode(_pdf_hop_le(chu)).decode(), phien="kt1040")
	for ten in frappe.get_all("File", filters={"file_url": r["url"]}, pluck="name"):
		if ("File", ten) not in _DA_TAO:
			_DA_TAO.append(("File", ten))
	return r["url"]


@contextlib.contextmanager
def _ai(tra):
	"""AI giả trả theo chữ nằm trong tệp. Đếm số lần gọi."""
	goi = []
	def hoi(b, kieu):
		k = b.split(b"\n")[1][1:].decode()
		goi.append(k)
		if k not in tra:
			raise RuntimeError("Máy đọc chưa ra.")
		return json.dumps(dict({"loai": "bill", "tong_tien": 320000, "ngay": today(), "so": k, "mst": "", "nguoi_ban": "Chợ Mẫu",
			"noi_dung": "Mua đá", "phan_loai": "", "chac": True}, **tra[k]), ensure_ascii=False)
	with patch.object(ms, "_hoi_ai", hoi), patch.object(ms, "_luot_thang", lambda: True):
		yield goi


def _phieu(chu, tien=320000, ten=None, doc=True):
	"""Đúng hai cửa của màn: đọc bill khi đính tệp, rồi lập phiếu."""
	u = _tep(chu)
	kq = ms.doc_bill(u) if doc else None
	ma = dc.tao(json.dumps({"loai_nghiep_vu": dc.NV_CHI_PHI, "ngay_can_tt": today(), "hinh_thuc": dc.HT_NHAN_VIEN, "phuong_thuc": "Tiền mặt",
		"cac_khoan": [{"noi_dung": ten or "Mua giả " + chu, "so_tien": tien, "phan_loai": "Chi phí quản lý doanh nghiệp", "tep": [u]}]}))["ma"]
	_DA_TAO.append((dc.DT, ma))
	frappe.db.set_value(dc.DT, ma, "trang_thai", dc.TT_CHO_DUYET)
	return ma, kq


def _tt(ma):
	return frappe.db.get_value(dc.DT, ma, "trang_thai")


def _chan(nhan, ham, chu=""):
	try:
		ham()
	except (frappe.ValidationError, frappe.PermissionError) as e:
		dung("%s: %s" % (nhan, e), chu in str(e))
	else:
		dung(nhan + ": phải chặn", False)


@ca("v1041 máy đọc bill lúc lập, soát đúng lý do, duyệt gộp chỉ đi một bước và bỏ phiếu chưa đạt; bấm lại không nhảy bước")
def _gop():
	t = uuid.uuid4().hex[:8]
	a, b, c, d = ["%s%s" % (t, x) for x in "abcd"]
	with _ai({a: {}, b: {"tong_tien": 100000}, c: {}, d: {"so": a}}) as goi:
		pa, ka = _phieu(a)
		pb, _ = _phieu(b)
		pc, _ = _phieu(c)
		la("điền sẵn", (ka["ok"], ka["tien"], ka["loai"]), (1, 320000, "bill"))
		la("lập phiếu không gọi AI lại", goi, [a, b, c])
		s = ms.soat([pa, pb, pc])
		la("đạt", [s[x]["dat"] for x in (pa, pb, pc)], [1, 0, 1])
		la("lý do lệch tiền", s[pb]["ly_do"], ["Bill ghi 100.000 đ, phiếu ghi 320.000 đ"])
		# Cùng tờ bill, tấm ảnh khác: cả hai phiếu đều phải xem.
		pd, _ = _phieu(d)
		s = ms.soat([pa, pd])
		dung("cùng tờ bill: %s" % s, "Cùng tờ bill với " + pd in s[pa]["ly_do"] and "Cùng tờ bill với " + pa in s[pd]["ly_do"])
		dc.huy(pd, "Lập trùng, kiểm 1040")
		la("huỷ phiếu trùng thì phiếu kia lại đạt", ms.soat([pa])[pa]["dat"], 1)
		nguoi = frappe.db.get_value(dc.DT, pa, "nguoi_tao")
		with patch.object(dc, "_vai", return_value=MUA):
			frappe.db.set_value(dc.DT, pc, "nguoi_tao", "Guest")
			frappe.db.set_value(dc.DT, pa, "nguoi_tao", "Guest")
			gop = {g["buoc"]: [x["ma"] for x in g["ds"]] for g in dc.ds_man(chip="cho_duyet")["gop"]}
			dung("nhóm gộp của Mua hàng", {pa, pc} <= set(gop[dc.TT_CHO_DUYET]) and pb not in gop[dc.TT_CHO_DUYET] and dc.TT_CHO_KE_TOAN not in gop)
			_chan("Mua hàng gọi bước kế toán không được", lambda: ms.duyet_gop("Da chi", [pa]))
			r = ms.duyet_gop(dc.TT_CHO_DUYET, json.dumps([pa, pb, pc]))
			la("duyệt hai, bỏ một", (r["xong"], [x["ma"] for x in r["bo"]]), (sorted([pa, pc]), [pb]))
			la("bước", [_tt(x) for x in (pa, pb, pc)], [dc.TT_CHO_KE_TOAN, dc.TT_CHO_DUYET, dc.TT_CHO_KE_TOAN])
			r = ms.duyet_gop(dc.TT_CHO_DUYET, [pa, pc])
			la("bấm lần hai không nhảy bước", (r["xong"], len(r["bo"]), _tt(pa)), ([], 2, dc.TT_CHO_KE_TOAN))
			r = ms.duyet_gop(dc.TT_CHO_KE_TOAN, [pa])
			la("Mua hàng không duyệt thay kế toán", (r["xong"], _tt(pa)), ([], dc.TT_CHO_KE_TOAN))
		with patch.object(dc, "_vai", return_value=KE_TOAN):
			la("kế toán duyệt gộp", ms.duyet_gop(dc.TT_CHO_KE_TOAN, [pa])["xong"], [pa])
			la("dừng ở chờ chi, chưa ghi đã chi", _tt(pa), dc.TT_HOAN_TAT)
		dung("có người lập", bool(nguoi))


@ca("v1041 phiếu cũ chưa đọc: việc nền đọc rồi ghi kết quả; ô kết quả đọc không sửa được qua API; tệp của người khác không đọc được")
def _nen():
	t = uuid.uuid4().hex[:8]
	with _ai({t: {}}) as goi:
		p, _ = _phieu(t, doc=False)
		s = ms.soat([p])[p]
		la("chưa đọc", (s["dat"], s["can_doc"]), (0, 1))
		ms.doc_phieu(p)
		la("đọc nền một lần", (goi, ms.soat([p])[p]["dat"]), ([t], 1))
		doc = frappe.get_doc(dc.DT, p)
		cu = doc.may_doc
		doc.may_doc = json.dumps({"tep": {}, "lan": 9})
		doc.save(ignore_permissions=True)
		la("giữ kết quả của máy chủ", frappe.db.get_value(dc.DT, p, "may_doc"), cu)
		dung("không trả ô thô ra màn", "may_doc" not in dc.chi_tiet(p))
		_chan("tệp đã thuộc phiếu", lambda: ms.doc_bill(ms._urls(doc.cac_khoan)[0]), "Chỉ đọc được tệp")
		la("tổng số lần gọi AI", len(goi), 1)
		# Tệp máy không đọc được: thử đủ số lần rồi thôi, phiếu vẫn duyệt tay được.
		q, kq = _phieu(t + "hong")
		la("đọc hỏng không chặn lập phiếu", (kq["ok"], _tt(q)), (0, dc.TT_CHO_DUYET))
		for _i in range(ms.SO_LAN_DOC):
			ms.doc_phieu(q)
		s = ms.soat([q])[q]
		la("thôi đọc", (s["dat"], s["can_doc"]), (0, 0))
		dc.duyet(q)
		la("duyệt tay như cũ", _tt(q), dc.TT_CHO_KE_TOAN)


@contextlib.contextmanager
def _ky(nv, hom_nay="2001-03-20"):
	"""Kỳ lương riêng của ca. Mã tháng phải là yyyy-mm nên không gắn hậu tố được: hai tháng giả phải còn trống
	hoàn toàn trước lần ghi đầu tiên, có sẵn thì dừng ca ngay. Mọi nguồn số liệu chỉ đọc người của ca."""
	for dt in (cc.DT_KY, lk.DT_CHOT, lk.DT):
		co = frappe.get_all(dt, filters={"thang": ["in", ["2001-03", "2001-04"]]}, pluck="name")
		if co:
			raise AssertionError("Tháng giả của ca đã có bản ghi %s: %s" % (dt, co))
	goc, goc_tep, goc_thuong = bang_ns.du_lieu, lk.du_lieu_tep, tt.cua_thang
	with patch.object(bang_ns, "du_lieu", lambda t, *a, **k: goc(t, **dict(k, chi_ma=[], chi_nv=nv))), \
			patch.object(lk, "du_lieu_tep", lambda t, *a, **k: goc_tep(t, chi_ma=[], chi_nv=nv)), \
			patch.object(tt, "cua_thang", lambda t, chi_nv=None, khoa=False: goc_thuong(t, nv, khoa)), \
			patch.object(tt, "nowdate", lambda: hom_nay):
		yield


def _thuong(nv, tien, ngay="2001-03-10", gui=1):
	ma = dc.tao(json.dumps({"loai_nghiep_vu": dc.NV_THUONG, "dien_giai": "Tiệc giả 1040", "ngay_su_kien": ngay,
		"cac_khoan": [{"nhan_vien": n, "noi_dung": "x", "so_tien": s} for n, s in zip(nv, tien)]}), gui_luon=gui)["ma"]
	_DA_TAO.append((dc.DT, ma))
	return ma


@ca("v1041 thưởng: giám đốc gửi là vào kỳ lương; tháng đã khoá thì sang tháng kế; tệp tính lương có đúng số ở cột Tiền thưởng và trang Thưởng; huỷ sau khi chốt thì nhắc và bản đã chốt giữ nguyên")
def _luong():
	from openpyxl import load_workbook
	_hs, nv, _bp, _ho = _nguoi("TH" + uuid.uuid4().hex[:5], 2)
	for n in nv:
		frappe.db.set_value("Employee", n, "date_of_joining", "2001-01-02")
	so_gl = frappe.db.count("GL Entry")
	with _ky(nv):
		with patch.object(dc, "_vai", return_value=GIAM_DOC):
			p1 = _thuong(nv, [300000, 1200000])
			la("vào tháng 3", frappe.db.get_value(dc.DT, p1, ["trang_thai", "thang_luong", "so_tien"]), (dc.TT_VAO_LUONG, "2001-03", 1500000))
			p2 = _thuong(nv[:1], [50000])
			ct = dc.chi_tiet(p2)
			dung("nhắc cùng người cùng ngày: %s" % ct["nhac_thuong"], any(p1 in x for x in ct["nhac_thuong"]))
			la("màn chi tiết", (ct["la_thuong"], ct["nhan_thang_luong"]), (1, "03/2001"))
		lk.dat_khoa("2001-03", 1, frappe.session.user)
		with patch.object(dc, "_vai", return_value=GIAM_DOC):
			p3 = _thuong(nv[1:], [70000])
		la("tháng 3 đã khoá thì sang tháng 4", frappe.db.get_value(dc.DT, p3, "thang_luong"), "2001-04")
		def doc_tep(thang):
			wb = load_workbook(io.BytesIO(lk.lam_tep(thang, 1)[0]))
			cot = sorted(c.value for c in wb["Salary"][frappe.utils.cstr("BX")] if isinstance(c.value, (int, float)) and c.value)
			return cot, [[o.value for o in h] for h in wb["Thuong"].iter_rows(min_row=3)]
		cot, trang = doc_tep("2001-03")
		dung("cột Tiền thưởng: %s" % cot, 350000 in cot and 1200000 in cot and 70000 not in cot)
		la("trang Thưởng", sorted((h[5], h[6]) for h in trang), sorted([(300000, p1), (1200000, p1), (50000, p2)]))
		with patch.object(dc, "_vai", return_value=GIAM_DOC):
			r = dc.huy(p2, "Thưởng trùng, kiểm 1040")
			dung("nhắc tháng đã chốt: %s" % r["nhac"], "03/2001 đã chốt" in r["nhac"])
			la("tháng chưa chốt thì không nhắc", dc.huy(p3, "Thưởng nhầm, kiểm 1040")["nhac"], "")
		la("bản đã chốt giữ nguyên", len(doc_tep("2001-03")[1]), 3)
		# Người đã nghỉ trước tháng nhận thưởng vẫn phải có dòng ở trang Salary (Codex #1015).
		frappe.db.set_value("Employee", nv[1], {"status": "Left", "relieving_date": "2001-03-25"})
		with patch.object(dc, "_vai", return_value=GIAM_DOC):
			p4 = _thuong(nv[1:], [80000], ngay="2001-03-11")
		la("sang tháng 4", frappe.db.get_value(dc.DT, p4, "thang_luong"), "2001-04")
		la("tháng 4 không có người này nếu không có thưởng", [n["nhan_vien"] for n in bang_ns.du_lieu("2001-04")["nguoi"]], [nv[0]])
		lk.dat_khoa("2001-04", 1, frappe.session.user)
		cot, trang = doc_tep("2001-04")
		dung("cột Tiền thưởng của người đã nghỉ: %s" % cot, 80000 in cot)
		la("trang Thưởng tháng 4", [(h[5], h[6]) for h in trang], [(80000, p4)])
		la("mở rồi khoá lại thì bỏ khoản đã huỷ", sorted(d["phieu"] for d in tt.cua_thang("2001-03", nv)), [p1, p1])
	la("không ghi sổ cái", frappe.db.count("GL Entry"), so_gl)


@ca("v1041 thưởng do người khác lập: chờ giám đốc một lần; Mua hàng, kế toán không duyệt thay; người không đủ vai không lập được; không sửa thẳng qua API")
def _quyen():
	_hs, nv, _bp, _ho = _nguoi("TQ" + uuid.uuid4().hex[:5], 2)
	with _ky(nv):
		with patch.object(dc, "_vai", return_value={"Employee"}):
			_chan("nhân viên thường", lambda: _thuong(nv, [1000, 1000]), "Phiếu thưởng do")
			_chan("đọc danh sách", lambda: tt.nguoi_lam("2001-03-10"), "Phiếu thưởng do")
			dung("không thấy loại này", dc.NV_THUONG not in dc.danh_muc()["loai_nghiep_vu"])
		with patch.object(dc, "_vai", return_value=KE_TOAN):
			p = _thuong(nv, [100000, 200000])
			la("chờ giám đốc", _tt(p), dc.TT_CHO_GIAM_DOC)
			_chan("kế toán tự duyệt", lambda: dc.duyet(p))
			def sua(**o):
				d = frappe.get_doc(dc.DT, p)
				d.update(o)
				d.save(ignore_permissions=True)
			_chan("đổi trạng thái", lambda: sua(trang_thai=dc.TT_VAO_LUONG), "chỉ đổi bằng nút")
			_chan("đổi tháng lương", lambda: sua(thang_luong="2001-03"), "chỉ đổi bằng nút")
			def tien():
				d = frappe.get_doc(dc.DT, p)
				d.cac_khoan[0].so_tien = 9000000
				d.save(ignore_permissions=True)
			_chan("đổi số tiền", tien, "đã gửi duyệt")
			_chan("đổi loại để thoát khoá", lambda: sua(loai_nghiep_vu=dc.NV_CHI_PHI), "đã gửi duyệt")
			_chan("trùng người trong phiếu", lambda: _thuong([nv[0], nv[0]], [1000, 1000]), "hai dòng")
		frappe.db.set_value(dc.DT, p, "nguoi_tao", "Guest")
		with patch.object(dc, "_vai", return_value=KE_TOAN):
			_chan("kế toán sửa số tiền phiếu người khác", tien, "không sửa thẳng")
		with patch.object(dc, "_vai", return_value=MUA):
			_chan("Mua hàng duyệt", lambda: dc.duyet(p))
		with patch.object(dc, "_vai", return_value=GIAM_DOC):
			dc.duyet(p)
			la("giám đốc duyệt là xong", frappe.db.get_value(dc.DT, p, ["trang_thai", "thang_luong"]), (dc.TT_VAO_LUONG, "2001-03"))
			_chan("duyệt lần hai", lambda: dc.duyet(p))
			ds = {x["nv"]: x for x in tt.nguoi_lam("2001-03-10")["ds"]}
			# Phiếu gửi hỏng vì trùng người ở trên còn là Nháp nên cũng được nhắc: chỉ xét phiếu đã duyệt.
			la("báo đã có thưởng", [p in ds[n]["da_thuong"] for n in nv], [True, True])
			la("không lẫn vào danh sách chờ chi", [x["name"] for x in dc.ds_man(chip="cho_chi", tim=p)["ds"]], [])
			la("không còn hiện ở Thanh toán nội bộ, kể cả với giám đốc", [x["name"] for c in ("tat_ca", "vao_luong") for x in dc.ds_man(chip=c, so_ngay=0, tim=p)["ds"]], [])
			la("nằm ở Biến động nhân sự", [(x["tt"], x["nhan_tt"], x["tien"]) for x in tt.dong_man(GIAM_DOC) if x["ma"] == p], [("Đã duyệt", "Cộng lương 03/2001", 300000)])
