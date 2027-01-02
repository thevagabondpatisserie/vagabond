# -*- coding: utf-8 -*-
"""Ca kiểm v1361: bước chờ Kế toán hiện ở màn Việc cần làm của đúng người (anh Việt 01/01/2027: "Cứ tới bước
nào của người nào thì nó phải hiện vào đúng màn cần làm của người đó chứ"). Dữ liệu giả."""

import json
import os
import shutil
import subprocess
import unittest.mock as um

import frappe

from vagabond import but_toan_nhap as BN
from vagabond import viec_can_lam as V
from vagabond import viec_ke_toan as K
from vagabond.khung.kiem_thu.nen import ca, dung, la

NAY = "2027-01-10"


def _k(**k):
	return dict({"chieu": "ra", "nhom": "khac", "ten_nhom": "Chưa rõ nội dung", "ngay": "2027-01-09", "tien": 100000, "may_soan": 0}, **k)


@ca("v1361: khoản máy soạn sẵn gom một dòng chờ duyệt; khoản phải tự làm gom theo chiều và nhóm, cộng đúng tiền")
def _sao_ke():
	ds = [_k(may_soan=1), _k(may_soan=1, chieu="vao", nhom="doi_tac", tien=50000), _k(), _k(ngay="2027-01-05", tien=7000), _k(chieu="vao", ten_nhom="Chưa rõ nguồn")]
	ra = K.gom_sao_ke(ds, NAY)
	la("dòng", [(d["tieu"], d["so"], d["tien"], d["tt"], d["chieu"], d["nhom_sk"]) for d in ra], [
		("2 khoản máy soạn sẵn, chờ Duyệt", 2, 150000, "cho_duyet", "", ""),
		("2 khoản tiền ra: Chưa rõ nội dung", 2, 107000, "cho_lam", "ra", "khac"),
		("1 khoản tiền vào: Chưa rõ nguồn", 1, 100000, "cho_lam", "vao", "khac")])
	la("mã không trùng", len({d["ma"] for d in ra}), 3)
	la("hết việc thì hết dòng", K.gom_sao_ke([], NAY), [])


@ca("v1361 CỔNG CHẶN: khoản chưa tới lúc không thành việc; tháng Meta đã có dòng chờ ghi sổ thì không đếm hai lần")
def _chua_toi():
	la("Meta tháng này, đơn mới trả trước", K.gom_sao_ke([_k(nhom="meta_the"), _k(chieu="vao", nhom="pancake")], NAY), [])
	cu = _k(nhom="meta_the", ngay="2026-12-20")
	la("Meta tháng trước", len(K.gom_sao_ke([cu], NAY)), 1)
	la("đã có nháp", K.gom_sao_ke([cu], NAY, {"2026-12"}), [])


@ca("v1361: hoá đơn mua bốn nhóm còn việc, tờ xong và huỷ không hiện; đơn bán chỉ tính ngày cũ đã đủ điều kiện")
def _hoa_don():
	h = lambda n, t=10: {"nhom": n, "posting_date": "2027-01-09", "grand_total": t}
	ra = K.gom_hoa_don([h("xong"), h("huy"), h("khong_thay"), h("cho_ghi_so", 5), h("cho_ghi_so", 6), h("lech")])
	la("nhóm", [(d["nhom_hd"], d["so"], d["tien"]) for d in ra], [("cho_ghi_so", 2, 11), ("lech", 1, 10), ("khong_thay", 1, 10)])
	t = lambda ly, hn=0: {"ly_do": ly, "hom_nay": hn, "posting_date": "2027-01-09", "grand_total": 9}
	la("đơn", [(d["so"], d["tien"]) for d in K.gom_don_treo([t("san_sang"), t("san_sang", 1), t("chua_ve_tien")])], [(1, 9)])
	la("không còn đơn", K.gom_don_treo([t("san_sang", 1)]), [])


@ca("v1361 (Codex #1430): hơn 300 tờ hoá đơn mua còn việc thì việc vẫn đếm đủ, tờ cũ khác nhóm không bị cắt; màn vẫn bày 300 tờ")
def _qua_tran():
	from vagabond import chon_phieu_nhap as cp
	from vagabond import doi_chieu_mua as D

	hd = [frappe._dict(name="HDM-%03d" % i, posting_date="2027-01-09", supplier="N1", supplier_name="NCC MAU", bill_no="", grand_total=10, total=10, docstatus=0)
		for i in range(D.TRAN_DONG)] + [frappe._dict(name="HDM-CU", posting_date="2026-12-01", supplier="N1", supplier_name="NCC MAU", bill_no="", grand_total=7, total=7, docstatus=0)]
	doc = lambda dt, **k: list(hd) if dt == "Purchase Invoice" else []
	with um.patch.object(frappe, "get_all", doc), um.patch.object(D, "_co_tt_hddt", lambda: False), um.patch.object(D, "_co_o_thay_the", lambda: False), \
			um.patch.object(D, "hd_noi_cu", lambda *a, **k: {}), um.patch.object(D, "_ho_so_chi_theo_hd", lambda *a, **k: {}), \
			um.patch.object(D, "_lam_duoc", lambda: 1), um.patch.object(D, "_ghi_so_duoc", lambda: 1), um.patch.object(cp, "phieu_con_hang", lambda *a, **k: {}), \
			um.patch.object(D, "_la_dieu_chinh_nhanh", lambda r: r.name == "HDM-CU"), um.patch.object(K, "_hom_nay", lambda: NAY):
		la("việc", [(d["nhom_hd"], d["so"], d["tien"], d["tt"]) for d in K.hoa_don()],
			[("cho_ghi_so", 1, 7, "cho_lam"), ("khong_thay", D.TRAN_DONG, 10 * D.TRAN_DONG, "cho_lam")])
		kq = D._doc_danh_sach(60)
		la("màn", (len(kq["hd"]), kq["tong_dong"], kq["bi_cat"]), (D.TRAN_DONG, D.TRAN_DONG + 1, 1))


@ca("v1361: bảng kê 242 và Meta: khoản chờ khai, nháp chờ ghi sổ, tháng chưa lập; đã ghi hay đã bỏ nháp thì thôi")
def _but_toan():
	can = [{"so_tien": 30}, {"so_tien": 20}]
	f = lambda cho, can, tt: [(d["ma"], d["mo"], d["tien"], d["tt"]) for d in K.dong_242(cho, can, tt, "2026-12")]
	la("chờ khai, chưa lập", f([{"ngay": "2027-01-09", "tien": 8}], can, BN.TT_CHUA),
		[("ke_242_cho_khai", "khai_242", 8, "cho_lam"), ("ke_242_2026-12", "thang_242", 50, "cho_lam")])
	la("nháp", [f([], can, x)[0][3] for x in (BN.TT_NHAP, BN.TT_SUA_TAY)], ["cho_duyet"] * 2)
	la("thôi", [f([], can, BN.TT_GHI), f([], can, BN.TT_BO), f([], [], BN.TT_CHUA)], [[], [], []])
	la("Meta", [d["ky"] for d in K.dong_meta([("2027-01", BN.TT_CHUA), ("2026-12", BN.TT_NHAP), ("2026-11", BN.TT_GHI)])], ["2026-12"])


@ca("v1389: mọi đơn cần soát tiền gom một dòng, mở đơn giao sớm nhất; không có đơn thì không có dòng")
def _soat_tien():
	ds = [{"name": "900001", "giao_luc": "2027-01-03 09:00:00", "phai_tra": 550000, "da_tra": 150000}, {"name": "900002", "giao_luc": None, "phai_tra": 300000, "da_tra": 100000}]
	la("gom", [(d["so"], d["tien"], d["ngay"], d["don"], d["tieu"]) for d in K.gom_soat_tien(ds)], [(2, 600000, "2027-01-03", "900001", "2 đơn chưa rõ khách trả thêm hay là tiền cọc")])
	la("hết", K.gom_soat_tien([]), [])


@ca("v1361 CỔNG CHẶN: chỉ người ghi sổ thấy; giám đốc, quản lý bếp mang vai kế toán, Sales, kho không thấy")
def _vai():
	for loai in K.LOAI:
		la(loai, [V.thay_duoc(loai, set(v)) for v in (["AP Kiểm soát (FIN)"], ["AP Kiểm soát (FIN)", "Accounts Manager", "Sales Manager"],
			["AP Kiểm soát (FIN)", "AP Giám đốc"], ["Accounts Manager", "Accounts User", "Manufacturing Manager"],
			["Sales Manager"], ["Stock User"])], [True, True, False, False, False, False])
		dung("có nhãn chip, vào được khi không mang vai bán hàng", loai in [x[0] for x in V.LOAI_PHIEU] and loai in V.VIEC_KHONG_CAN_BAN_HANG)
	la("đủ hàm đọc", set(K.HAM), set(K.LOAI))


class _Kho(dict):
	def get_value(self, k):
		return self.get(k)

	def set_value(self, k, v, expires_in_sec=None):
		dung("bản nhớ phải có hạn", 0 < (expires_in_sec or 0) <= 300)
		self[k] = v


@ca("v1361: mở màn luôn đọc tươi; con số trang chủ dùng bản nhớ, kể cả khi đang là 0 việc")
def _nho():
	kho, goi, co = _Kho(), [], {}
	with um.patch.object(K, "_cong_ty", lambda: "CT A"), \
			um.patch.dict(K.HAM, {"kt_sao_ke": lambda: goi.append(1) or []}), um.patch.object(frappe, "cache", lambda: kho, create=True), \
			um.patch.object(frappe, "flags", co, create=True):
		K.viec("kt_sao_ke"); K.viec("kt_sao_ke")
		la("màn đọc tươi", len(goi), 2)
		co["vcl_chi_dem"] = 1
		K.viec("kt_sao_ke")
		la("đếm dùng bản nhớ", len(goi), 2)


@ca("v1361 (Codex #1434) CỔNG CHẶN: bản nhớ tách theo công ty, người công ty B không nhận số việc của công ty A")
def _nho_hai_cong_ty():
	from vagabond import xuat_kho

	dang = {"ct": "CT A"}
	viec = {"CT A": [{"ma": "a1"}, {"ma": "a2"}], "CT B": [{"ma": "b1"}]}
	kho = _Kho()
	with um.patch.object(xuat_kho, "_cong_ty", lambda: dang["ct"]), um.patch.dict(K.HAM, {"kt_but_toan": lambda: viec[dang["ct"]]}), \
			um.patch.object(frappe, "cache", lambda: kho, create=True), um.patch.object(frappe, "flags", {"vcl_chi_dem": 1}, create=True):
		la("A", len(K.viec("kt_but_toan")), 2)
		dang["ct"] = "CT B"
		la("B", K.viec("kt_but_toan"), [{"ma": "b1"}])
		dang["ct"] = "CT A"
		viec["CT A"] = []
		la("A vẫn dùng bản nhớ của mình", len(K.viec("kt_but_toan")), 2)


@ca("v1361 (Codex #1434) CỔNG CHẶN: khoản 242 vừa ghi sổ hiện ngay mà không ghi gì vào bảng kê; khoản đã huỷ, phiếu xuất đã có số tháng không tính")
def _khoan_moi():
	from vagabond import chi_phi_242 as P

	g = lambda vt, vn, con: frappe._dict(voucher_type=vt, voucher_no=vn, ngay="2027-01-09", con=con)
	k = lambda khoa, tt, gia, so_ky=0: frappe._dict(khoa=khoa, trang_thai_hien=tt, nguyen_gia=gia, so_ky=so_ky, ky_bat_dau="2027-01" if so_ky else "", ngay="2027-01-02")
	so = [g("Purchase Invoice", "M1", 70), g("Journal Entry", "M2", 0), g("Stock Entry", "M3", 50), g("Stock Entry", "M4", 30),
		g("Journal Entry", "C1", 12), g("Journal Entry", "C2", 0), g("Journal Entry", "C3", 9), g("Journal Entry", "C4", 8)]
	bang = [k("Journal Entry:C1", P.TT_CHO, 10), k("Journal Entry:C2", P.TT_CHO, 20), k("Journal Entry:C3", P.TT_DANG, 9, 3),
		k("Journal Entry:C4", P.TT_HUY, 8), k("Tay:1", P.TT_CHO, 5)]
	cam = lambda *a, **b: dung("việc chỉ đọc mà lại ghi", False)
	db = um.Mock(has_column=lambda *a: True, set_value=cam, sql=cam)
	with um.patch.object(P, "_dong_tu_so_cai", lambda c: so), um.patch.object(P, "_rows", lambda c: bang), um.patch.object(P, "quet", cam), \
			um.patch.object(frappe, "db", db), um.patch.object(frappe, "new_doc", cam, create=True), um.patch.object(frappe, "get_all", lambda dt, **b: ["M4"]):
		for _lan in (1, 2):
			la("tiền từng khoản", [x["tien"] for x in P.khoan_cho_khai("CT A")], [12, 8, 5, 70, 50])


@ca("v1361 (Codex #1434): nháp 242 của tháng này và tháng cũ vẫn hiện tới khi ghi sổ, không mất khi sang tháng; nháp Meta cũ quá ba tháng cũng vậy")
def _nhap_cu():
	from vagabond import chi_phi_242 as P
	from vagabond import chi_phi_meta as M

	tt = {("242", "2027-01"): BN.TT_NHAP, ("242", "2026-10"): BN.TT_SUA_TAY, ("meta", "2026-06"): BN.TT_NHAP}
	loai = {BN.LOAI_242: "242", BN.LOAI_META: "meta"}
	je = {("242", "2027-01"): "A", ("242", "2026-10"): "B", ("242", "2026-09"): "C", ("meta", "2026-06"): "D"}

	def doc(dt, filters=None, pluck=None, **k):
		if dt == BN.DT:
			return [frappe._dict(ky=ky, journal_entry=j) for (l, ky), j in je.items() if l == loai[filters["loai"]]]
		la("chỉ hỏi bút toán nháp", (dt, filters["docstatus"]), ("Journal Entry", 0))
		return [j for j in filters["name"][1] if j != "C"]

	with um.patch.object(P, "_cty", lambda cty=None: "CT A"), um.patch.object(M, "_cty", lambda cty=None: "CT A"), \
			um.patch.object(P, "khoan_cho_khai", lambda c: []), \
			um.patch.object(P, "_can_thang", lambda c, ky: ([{"so_tien": 40}] if (("242", ky) in tt) else [], [])), \
			um.patch.object(BN, "doc_ban_ghi", lambda l, c, ky: (loai[l], ky)), um.patch.object(BN, "tinh_trang", lambda b: (tt.get(b, BN.TT_CHUA),)), \
			um.patch.object(frappe, "get_all", doc):
		for nay in (NAY, "2027-03-05"):
			with um.patch.object(K, "_hom_nay", lambda: nay):
				la(nay, [(d["ma"], d["tt"], d["tien"], d["ky"]) for d in K.but_toan()], [
					("ke_242_2027-01", "cho_duyet", 40, "2027-01"), ("ke_242_2026-10", "cho_duyet", 40, "2026-10"),
					("meta_2026-06", "cho_duyet", 0, "2026-06")])


@ca("v1361 chạy app thật: bấm từng dòng mở đúng màn, lọc sẵn đúng nhóm, bộ lọc cũ bị xoá")
def _man():
	if not shutil.which("node"):
		return
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "viec_ke_toan_1348.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=120)
	dung("node chạy được: " + r.stderr[-600:], r.returncode == 0)
	kq = json.loads(r.stdout.strip().splitlines()[-1])
	la("sao kê", kq["sao_ke"], ["vagabond.sao_ke_cho.danh_sach", {"chieu": "ra", "nhom": "khac", "so_ngay": 0, "tu_khoa": ""}])
	la("máy soạn", kq["may_soan"], ["vagabond.sao_ke_cho.danh_sach", {"chieu": "", "nhom": "", "so_ngay": 0, "tu_khoa": ""}])
	la("hoá đơn", kq["hoa_don"], ["vagabond.doi_chieu_mua.danh_sach", {"so_ngay": 60, "nhom": "lech", "tu_khoa": ""}])
	la("soát tiền mở đúng đơn, xoá lọc ngày cũ", kq["soat_tien"], ["SDD", "900001", ""])
	la("đơn treo", kq["don_treo"], ["vagabond.ban_hang.don_treo", {"so_ngay": 14, "ca_hom_nay": 0}])
	la("đơn sót mở đúng phần", kq["don_sot"][0], "vagabond.soat_tu_don.danh_sach")
	la("Meta", kq["meta"], ["vagabond.chi_phi_meta.chi_tiet_thang", {"ky": "2026-12"}])
	la("242 chờ khai", [kq["khai_242"][0], kq["khai_242"][1].get("trang_thai"), kq["khai_242"][1].get("khoang")],
		["vagabond.chi_phi_242.danh_sach", "Chờ khai số tháng", ""])
	la("242 tháng", kq["thang_242"], ["vagabond.chi_phi_242.xem_thang", {"ky": "2026-12"}])
