"""v1361 trên ERPNext thật: việc của Kế toán hiện ở Việc cần làm, làm xong ở màn đích thì dòng tự mất.

Ca hỏi điều bản giả không trả lời: sau khi bấm Duyệt sao kê hay ghi sổ bút toán phân bổ THẬT, đọc lại còn việc
không. Phần này chỉ đọc; ca chốt thêm là đọc việc không sinh bút toán nào.
Mọi tài khoản, dòng sao kê, khoản 242 là đồ GIẢ của riêng ca (luật bench #592)."""
import unittest.mock as um

import frappe
from frappe.utils import nowdate

from vagabond import but_toan_nhap as BN
from vagabond import chi_phi_242 as P
from vagabond import chi_phi_meta as M
from vagabond import may_soan_sao_ke as S
from vagabond import sao_ke_duyet as skd
from vagabond import viec_ke_toan as K
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_chi_phi_674 import _cach_ly, _khoan_242, _tk
from vagabond.khung.kiem_that.thu_may_soan_sao_ke_1230 import _Nguon, _the
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _hai_tk, _sao_ke
from vagabond.khung.kiem_that.thu_sao_ke_duyet_728 import _tk_cho


def _so_cua(ten):
	"""Sổ cái 242 chỉ còn chứng từ của khoản này: khoản khác trên site không lọt vào số đếm của ca."""
	so, khoa = P._dong_tu_so_cai, frappe.db.get_value(P.DT, ten, "khoa")
	return um.patch.object(P, "_dong_tu_so_cai", lambda cty: [r for r in so(cty) if "%s:%s" % (r.voucher_type, r.voucher_no) == khoa])


def _gon(ds):
	return sorted((d["ma"], d["so"], d["tien"]) for d in ds)


@ca("v1361 bench sao kê: khoản máy soạn sẵn và khoản phải tự lập thành hai dòng đúng số tiền; đọc việc không sinh bút toán; duyệt xong thì đúng dòng đó mất")
@_cach_ly
def _sao_ke_xong_thi_mat():
	a, b = _hai_tk()
	cho = _tk_cho(b.account)
	with _Nguon([a], [a, b]), um.patch.object(S, "_tk_so", lambda cty, so: cho if so == "3311" else ""), \
			um.patch.object(M, "_cty", lambda cty=None: cong_ty()):
		the = _sao_ke(a, ra=500000, noi_dung=_the("800031", "600000000031", "DON VI MOI 1348"))
		_sao_ke(a, ra=70000, noi_dung="KIEM THAT 1348 CHUA RO")
		n = frappe.db.count("Journal Entry")
		la("hai việc", _gon(K.sao_ke()), [("sao_ke_may_soan", 1, 500000.0), ("sao_ke_ra_khac", 1, 70000.0)])
		la("đọc việc không sinh bút toán", frappe.db.count("Journal Entry"), n)
		_DA_TAO.append(("Journal Entry", skd.duyet_doi_tac(the.name)["ma"]))
		la("duyệt xong còn một việc", _gon(K.sao_ke()), [("sao_ke_ra_khac", 1, 70000.0)])


@ca("v1361 bench 242: khoản chờ khai số tháng, tháng trước chưa lập, nháp chờ ghi sổ, ghi sổ rồi thì hết việc")
@_cach_ly
def _ke_242():
	ct, truoc = cong_ty(), BN.cong_thang(BN.ky_cua(nowdate()), -1)
	tkcp = _tk(ct, "6273", "Expense", "KT674 Chi phí dụng cụ sản xuất")
	with um.patch.object(P, "_cty", lambda cty=None: ct), um.patch.object(M, "_cty", lambda cty=None: ct):
		ten, _tk242, cc = _khoan_242(ct, 300000)
		# Chứng từ của ca ghi hôm nay; cho lùi về tháng trước để tới lượt phân bổ tháng đó.
		frappe.db.set_value(P.DT, ten, "ngay", truoc + "-01", update_modified=False)
		that = P._rows
		with um.patch.object(P, "_rows", lambda cty: [r for r in that(cty) if r.name == ten]), _so_cua(ten):
			la("chờ khai", _gon(K.but_toan()), [("ke_242_cho_khai", 1, 300000.0)])
			P.khai(ten, so_ky=3, ky_bat_dau=truoc, bo_phan=cc, tk_chi_phi=tkcp, da_phan_bo_truoc=0)
			frappe.db.set_value(P.DT, ten, "ngay", truoc + "-01", update_modified=False)
			viec = K.but_toan()
			la("chưa lập", [(d["ma"], d["tien"], d["tt"]) for d in viec], [("ke_242_" + truoc, 100000.0, "cho_lam")])
			ma = P.lap_thang(truoc)["journal_entry"]
			_DA_TAO.append(("Journal Entry", ma))
			la("nháp chờ ghi sổ", [(d["ma"], d["tt"]) for d in K.but_toan()], [("ke_242_" + truoc, "cho_duyet")])
			la("đọc việc không ghi sổ", frappe.db.get_value("Journal Entry", ma, "docstatus"), 0)
			P.ghi_so_thang(truoc)
			la("ghi sổ xong thì hết việc", K.but_toan(), [])


@ca("v1361 bench 242 (Codex #1434): chứng từ mới ghi Nợ 242 mà chưa ai mở Bảng kê thì Việc cần làm vẫn thấy khoản chờ khai")
@_cach_ly
def _ke_242_moi():
	ct = cong_ty()
	with um.patch.object(P, "_cty", lambda cty=None: ct), um.patch.object(M, "_cty", lambda cty=None: ct):
		ten, _tk242, _cc = _khoan_242(ct, 210000)
		khoa = frappe.db.get_value(P.DT, ten, "khoa")
		# Bỏ dòng bảng kê của riêng ca: đúng tình trạng sổ cái đã có, bảng kê chưa quét.
		frappe.db.delete(P.DT, {"name": ten})
		that, so = P._rows, P._dong_tu_so_cai
		dem = lambda: (frappe.db.count(P.DT), frappe.db.count("GL Entry"), frappe.db.count("Journal Entry"))
		truoc = dem()
		with um.patch.object(P, "_rows", lambda cty: [r for r in that(cty) if r.khoa == khoa]), \
				um.patch.object(P, "_dong_tu_so_cai", lambda cty: [r for r in so(cty) if "%s:%s" % (r.voucher_type, r.voucher_no) == khoa]):
			la("thấy khoản mới", _gon(K.but_toan()), [("ke_242_cho_khai", 1, 210000.0)])
			la("đọc lại không nhân đôi", _gon(K.but_toan()), [("ke_242_cho_khai", 1, 210000.0)])
			la("mở lặp lại không sinh bảng kê, sổ cái, bút toán", dem(), truoc)


@ca("v1361 bench 242 (Codex #1434): lập nháp phân bổ tháng này thì hiện ngay trong tháng; ghi sổ xong mới mất")
@_cach_ly
def _ke_242_thang_nay():
	ct, nay = cong_ty(), BN.ky_cua(nowdate())
	tkcp = _tk(ct, "6273", "Expense", "KT674 Chi phí dụng cụ sản xuất")
	with um.patch.object(P, "_cty", lambda cty=None: ct), um.patch.object(M, "_cty", lambda cty=None: ct):
		ten, _tk242, cc = _khoan_242(ct, 300000)
		that = P._rows
		with um.patch.object(P, "_rows", lambda cty: [r for r in that(cty) if r.name == ten]), _so_cua(ten):
			P.khai(ten, so_ky=3, ky_bat_dau=nay, bo_phan=cc, tk_chi_phi=tkcp, da_phan_bo_truoc=0)
			la("chưa lập thì tháng này chưa nhắc", K.but_toan(), [])
			_DA_TAO.append(("Journal Entry", P.lap_thang(nay)["journal_entry"]))
			la("nháp tháng này", [(d["ma"], d["tien"], d["tt"]) for d in K.but_toan()], [("ke_242_" + nay, 100000.0, "cho_duyet")])
			P.ghi_so_thang(nay)
			la("ghi sổ xong", K.but_toan(), [])


@ca("v1361 bench: câu đọc đơn còn treo chạy được trên cơ sở dữ liệu thật, phạm vi rỗng thì không có việc")
def _don_treo():
	from vagabond import ban_hang

	that, hoi = ban_hang._quet_don_treo, []
	with um.patch.object(ban_hang, "_quet_don_treo", lambda n: hoi.append(n) or that(n, chi_don=[])):
		la("không có việc", K.don_treo(), [])
	dung("hỏi đúng khoảng ngày của màn", hoi == [14])
