"""Ca kiểm v1267: phiếu phạt nhân sự chỉ ghi lỗi (anh Việt chọn 30/12/2026 "Chỉ ghi lỗi, không tính tiền").

Phần thuần của phieu_phat_ns.py, lời hứa không chạm tiền, phép, công, và hành vi màn ở
hanh_vi/phieu_phat_1267.js. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import json
import re
import subprocess
from pathlib import Path

from vagabond import cham_cong as cc
from vagabond import phieu_phat_ns as pp
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
HN = datetime.date(2026, 12, 30)


@ca("v1267 kiểm phiếu phạt trước khi lập: lỗi trong danh mục, ngày không ở tương lai, bắt buộc có sự việc")
def _kiem():
	tot = {"loi": pp.MUON, "ngay": "2026-12-30", "mo_ta": " Trễ 20 phút "}
	loi, gt = pp.kiem(tot, HN)
	la("hợp lệ", (loi, gt), ("", {"ngay": HN, "loi": pp.MUON, "mo_ta": "Trễ 20 phút"}))
	for sai in ({"loi": "Lỗi lạ"}, {"loi": ""}, {"ngay": "2026-12-31"}, {"ngay": ""}, {"ngay": "abc"}, {"mo_ta": "  "}):
		dung("chặn %s" % sai, bool(pp.kiem(dict(tot, **sai), HN)[0]))
	dung("rỗng", bool(pp.kiem(None, HN)[0]))


@ca("v1267 cùng người, cùng ngày, cùng lỗi chỉ một phiếu còn hiệu lực; phiếu đã huỷ, từ chối thì lập lại được; Lỗi khác không bị coi là trùng")
def _trung():
	la("trùng", pp.trung(pp.MUON, [{"loi": pp.MUON, "trang_thai": pp.CHO, "name": "P1"}])["name"], "P1")
	dung("trùng phiếu đã duyệt", pp.trung(pp.MUON, [{"loi": pp.MUON, "trang_thai": pp.DUYET}]))
	for tt in (pp.HUY, pp.TU_CHOI):
		la(tt, pp.trung(pp.MUON, [{"loi": pp.MUON, "trang_thai": tt}]), None)
	la("lỗi khác tên", pp.trung(pp.MUON, [{"loi": pp.SOM, "trang_thai": pp.CHO}]), None)
	la("Lỗi khác", pp.trung(pp.KHAC, [{"loi": pp.KHAC, "trang_thai": pp.CHO}]), None)


@ca("v1267 ai làm được gì: quản lý không duyệt, không ai xử lý phiếu của mình, phiếu đã đóng không mở lại")
def _xu_ly():
	k = lambda tt, v, kt=False, lap=False, minh=False: pp.kiem_xu_ly(tt, v, kt, lap, minh)[1]  # noqa: E731
	la("kế toán duyệt", k(pp.CHO, "duyet", kt=True), pp.DUYET)
	la("kế toán từ chối", k(pp.CHO, "tu_choi", kt=True), pp.TU_CHOI)
	la("quản lý không duyệt phiếu mình lập", k(pp.CHO, "duyet", lap=True), None)
	la("quản lý không từ chối", k(pp.CHO, "tu_choi", lap=True), None)
	la("người lập huỷ khi chờ", k(pp.CHO, "huy", lap=True), pp.HUY)
	la("người lập không huỷ khi đã duyệt", k(pp.DUYET, "huy", lap=True), None)
	la("kế toán huỷ phiếu đã duyệt", k(pp.DUYET, "huy", kt=True), pp.HUY)
	la("quản lý khác không huỷ", k(pp.CHO, "huy"), None)
	for v in ("duyet", "tu_choi", "huy"):
		la("phiếu của chính mình, %s" % v, k(pp.CHO, v, kt=True, lap=True, minh=True), None)
		for tt in (pp.TU_CHOI, pp.HUY):
			la("%s, %s" % (tt, v), k(tt, v, kt=True, lap=True), None)
	la("duyệt lại", k(pp.DUYET, "duyet", kt=True), None)
	la("việc lạ", k(pp.CHO, "xoa", kt=True), None)


def _lich(ma, ngay="2026-12-29", nv="E1"):
	return {"name": ma, "ngay": ngay, "nhan_vien": nv, "ho_ten": "Nhân viên A", "ten_ca": "Ca sáng", "gio_vao": "06:00", "gio_ra": "14:30", "bo_phan": "BP"}


@ca("v1267 gợi ý từ chấm công: đi muộn, về sớm, nghỉ không phép; quên Ra ca, quên Vào ca, nghỉ phép, đúng giờ thì KHÔNG gợi ý")
def _goi_y():
	ds = [(_lich("L1"), {"k": "di_muon", "muon": 20, "som": 0}), (_lich("L2"), {"k": "di_muon", "muon": 9, "som": 30}),
		(_lich("L3"), {"k": "nghi_khong_phep", "muon": 0, "som": 0})]
	r = pp.loc_goi_y(ds, set(), [])
	la("bốn lỗi của ba ca", sorted((x["lich"], x["loi"]) for x in r), sorted([("L1", pp.MUON), ("L2", pp.MUON), ("L2", pp.SOM), ("L3", pp.NGHI)]))
	cau = {(x["lich"], x["loi"]): x["mo_ta"] for x in r}
	la("câu sự việc", cau[("L1", pp.MUON)], "Vào ca Ca sáng (06:00 - 14:30) trễ 20 phút, không có đơn xin đi muộn.")
	la("câu nghỉ", cau[("L3", pp.NGHI)], "Có lịch Ca sáng (06:00 - 14:30) nhưng không vào ca, không có đơn xin nghỉ.")
	for k in ("quen_ra", "quen_vao", "nghi_phep", "dung_gio", "dang_lam", "chua_cham", "phat_sinh", "huy", "sap_toi"):
		la("không gợi ý " + k, pp.loc_goi_y([(_lich("L9"), {"k": k, "muon": 40, "som": 40})], set(), []), [])


@ca("v1267 gợi ý bỏ ca còn đơn chờ duyệt và việc đã có phiếu, kể cả phiếu bị từ chối hay đã huỷ")
def _goi_y_bo():
	ds = [(_lich("L1"), {"k": "di_muon", "muon": 20})]
	la("đơn đang chờ", pp.loc_goi_y(ds, {"L1"}, []), [])
	la("đã có phiếu theo dòng lịch", pp.loc_goi_y(ds, set(), [{"lich_ca": "L1", "loi": pp.MUON, "nhan_vien": "E1", "ngay": "2026-12-29"}]), [])
	la("đã có phiếu tay cùng ngày", pp.loc_goi_y(ds, set(), [{"lich_ca": "", "loi": pp.MUON, "nhan_vien": "E1", "ngay": datetime.date(2026, 12, 29)}]), [])
	la("phiếu của người khác không che", len(pp.loc_goi_y(ds, set(), [{"lich_ca": "", "loi": pp.MUON, "nhan_vien": "E2", "ngay": "2026-12-29"}])), 1)
	la("lỗi khác không che", len(pp.loc_goi_y(ds, set(), [{"lich_ca": "L1", "loi": pp.SOM, "nhan_vien": "E1", "ngay": "2026-12-29"}])), 1)


@ca("v1267 gợi ý chạy trên phép tính công thật: có đơn đi muộn đã duyệt hoặc trong phút cho phép thì không ra lỗi")
def _tinh_that():
	cd = cc.lay_cai_dat({})
	r = dict(_lich("L1"), vao_luc="2026-12-29 06:20:00", ra_luc="2026-12-29 14:30:00", nghi_giua=30, cho_muon=5, cho_som=0, can_ra=1, he_so=1,
		loai_nv="", phat_sinh=0, trang_thai=cc.DA_GUI)
	bg = datetime.datetime(2026, 12, 30, 9, 0)
	la("trễ 20 phút", [x[0] for x in pp.loi_tu_ca(cc.tinh_ca(r, cd, bg))], [pp.MUON])
	la("có đơn 20 phút", pp.loi_tu_ca(cc.tinh_ca(r, cd, bg, None, {"di_muon": 20})), [])
	la("trong phút cho phép", pp.loi_tu_ca(cc.tinh_ca(dict(r, vao_luc="2026-12-29 06:04:00"), cd, bg)), [])
	la("quên Ra ca", pp.loi_tu_ca(cc.tinh_ca(dict(r, ra_luc=None), cd, bg)), [])
	la("không đi làm", [x[0] for x in pp.loi_tu_ca(cc.tinh_ca(dict(r, vao_luc=None, ra_luc=None), cd, bg))], [pp.NGHI])
	la("nghỉ có phép", pp.loi_tu_ca(cc.tinh_ca(dict(r, vao_luc=None, ra_luc=None), cd, bg, "Phép năm")), [])


@ca("v1267 số phiếu trong năm chỉ đếm phiếu Đã duyệt của đúng năm")
def _dem():
	p = [("E1", "2026-01-01", pp.DUYET), ("E1", "2026-12-31", pp.DUYET), ("E1", "2025-12-31", pp.DUYET), ("E1", "2026-05-01", pp.HUY),
		("E2", "2026-05-01", pp.CHO)]
	la("đếm", pp.dem_nam([{"nhan_vien": a, "ngay": b, "trang_thai": c} for a, b, c in p], 2026), {"E1": 2})


@ca("v1267 lời hứa không tiền, không phép: doctype không có ô tiền; bảng lương, tính công, phép năm không đọc phiếu phạt; mã phiếu không ghi bảng khác")
def _khong_tien():
	j = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_phieu_phat/vagabond_phieu_phat.json").read_text())
	la("không ô tiền, số thực", [f["fieldname"] for f in j["fields"] if f["fieldtype"] in ("Currency", "Float", "Percent")], [])
	la("lỗi trên doctype trùng danh mục", tuple([f for f in j["fields"] if f["fieldname"] == "loi"][0]["options"].split("\n")), pp.TEN_LOI)
	la("chỉ quản trị đọc trên Desk", [p["role"] for p in j["permissions"]], ["System Manager"])
	for t in ("luong_ky.py", "bang_ns.py", "cham_cong.py", "ttnb_thuong.py", "trang_doi_tac_ns.py"):
		src = (GOC / "vagabond" / t).read_text()
		dung(t + " không đọc phiếu phạt", "phieu_phat" not in src and "Vagabond Phieu Phat" not in src)
	src = (GOC / "vagabond/phieu_phat_ns.py").read_text()
	la("chỉ ghi doctype của mình", (len(re.findall(r"frappe\.get_doc\(dict\(gt, doctype=DT", src)), "set_value(" in src, "delete_doc" in src), (1, False, False))
	dung("doctype chặn ghi ngoài app", "vgb_phieu_phat" in (GOC / "vagabond/vagabond/doctype/vagabond_phieu_phat/vagabond_phieu_phat.py").read_text())


@ca("v1267 màn phiếu phạt chạy thật trong node (hanh_vi/phieu_phat_1267.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/phieu_phat_1267.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	dung("đủ ca", "ca dat" in r.stdout)
