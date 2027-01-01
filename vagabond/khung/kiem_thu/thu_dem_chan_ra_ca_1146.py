# -*- coding: utf-8 -*-
"""v1146: anh Việt 28/12/2026, phiếu Đếm hôm nay là việc phải làm, chưa đếm xong thì không Ra ca.

Dữ liệu trong ca là giả. Đường Ra ca thật chạy ở kiem_that/thu_dem_chan_ra_ca_1146.
"""
import subprocess
import unittest.mock as um
from pathlib import Path
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import cong_viec as cv, kiem_ke as kk, viec_can_lam as vcl, viec_tu_dong as vtd  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
NGAY = "2026-12-28"
PASTRY, BAKER, LAB, TONG = "Pastry - Nguyên liệu - TV", "Baker - Nguyên liệu - TV", "Kho Lab - TV", "Kho tổng 307 - TV"
DS = [BAKER, LAB, TONG, PASTRY]


def _toi(hs="Bếp Pastry - TV", tk="", vai=("Kiểm kê viên",), bat=True, phieu=None, mon=10, ngay_ca=(NGAY,), duoc=True, hs_nay=""):
	hoi = []

	def doc_phieu(kho, ngay):
		hoi.append((kho, ngay))
		return phieu
	with um.patch.object(kk, "nowdate", lambda: NGAY), um.patch.object(_fr, "get_roles", lambda *a: list(vai), create=True), \
			um.patch.object(vtd, "bat", lambda ma: bat), um.patch.object(kk, "kho_dem_ngay", lambda: DS), \
			um.patch.object(vcl, "_bo_phan", lambda *a: tk), um.patch.object(kk, "_bo_phan_ho_so", lambda: hs_nay), um.patch.object(kk, "duoc_dem_kho", lambda k: duoc), \
			um.patch.object(kk, "_phieu_hom_nay", doc_phieu), um.patch.object(kk, "lich_kho", lambda k, n: {"dong": [{}] * mon}):
		return kk.viec_dem_cua_toi(hs, list(ngay_ca)), hoi


@ca("v1146: mỗi bộ phận đếm đúng kho của mình; bộ phận khác không có việc đếm")
def _dung_kho():
	la("bốn nơi", [kk.kho_dem_cua_phong(p, DS) for p in ("Bếp Pastry - TV", "Bếp Baker", "Sonneto Lab - TV", "Bếp Lab", "Kho - TV")],
		[PASTRY, BAKER, LAB, LAB, TONG])
	la("bộ phận khác", [kk.kho_dem_cua_phong(p, DS) for p in ("Phục vụ - TV", "Kế toán - TV", "", None, "Kho tổng 307")], [None] * 5)
	la("người Lab có hồ sơ ghi Bếp Pastry thì đếm Kho Lab", _toi(tk="Sonneto Lab - TV")[0]["kho"], LAB)
	la("tài khoản chưa gắn bộ phận thì theo hồ sơ", _toi()[0]["kho"], PASTRY)


@ca("v1332: tài khoản đổi sang bếp khác không thoát việc đếm của hồ sơ nhân sự; văn phòng có tài khoản ghi bếp thì không bị giữ")
def _theo_ho_so():
	la("thủ kho, tài khoản ghi Bếp Pastry", _toi(hs="Kho - TV", tk="Bếp Pastry - TV")[0]["kho"], TONG)
	la("thủ kho, tài khoản ghi Lab", _toi(hs="Kho - TV", tk="Sonneto Lab - TV")[0]["kho"], TONG)
	la("Baker, tài khoản ghi Kho", _toi(hs="Bếp Baker - TV", tk="Kho - TV")[0]["kho"], BAKER)
	la("kế toán, tài khoản ghi Bếp Baker", _toi(hs="Kế toán - TV", tk="Bếp Baker - TV")[0], None)
	la("Codex #1402: lịch xếp lúc còn ở Pastry, nay hồ sơ đã sang Kho", _toi(hs="Bếp Pastry - TV", tk="Kho - TV", hs_nay="Kho - TV")[0]["kho"], TONG)
	la("lịch cũ ghi Kho, nay đã sang văn phòng", _toi(hs="Kho - TV", tk="Kho - TV", hs_nay="Kế toán - TV")[0], None)
	la("hồ sơ chưa ghi bộ phận thì theo tài khoản", [_toi(hs=x, tk="Bếp Baker - TV")[0]["kho"] for x in ("", None)], [BAKER, BAKER])


@ca("v1332: không ai tự đổi bộ phận, kho phụ trách của chính mình; quản trị, đường nội bộ và ô khác thì được")
def _tu_doi():
	import ast
	cay = ast.parse((GOC / "vagabond/nhan_su.py").read_text())
	lop = next(n for n in cay.body if isinstance(n, ast.ClassDef) and n.name == "NguoiDung")
	lop.bases, lop.body = [], [n for n in lop.body if getattr(n, "name", "") == "_giu_bo_phan"]
	ham = [n for n in cay.body if getattr(n, "name", "") == "doi_bo_phan" or (isinstance(n, ast.Assign) and n.targets[0].id == "O_BO_PHAN")]
	ns = {"frappe": _fr}
	exec(compile(ast.Module(body=ham + [lop], type_ignores=[]), "nhan_su", "exec"), ns)

	class CamQuyen(Exception):
		pass

	def nem(cau, lop=None, *k, **kw):
		raise (lop or RuntimeError)(cau)

	def luu(cu, moi, ai="toi", vai=(), moi_tao=False, bo_qua=False):
		d = ns["NguoiDung"]()
		d.name, d.flags = "toi", NS(ignore_permissions=bo_qua)
		d.is_new, d.get_doc_before_save, d.get = (lambda: moi_tao), (lambda: cu), moi.get
		with um.patch.object(_fr, "session", NS(user=ai)), um.patch.object(_fr, "get_roles", lambda *a: list(vai), create=True), \
				um.patch.object(_fr, "PermissionError", CamQuyen, create=True), um.patch.object(_fr, "throw", nem):
			try:
				d._giu_bo_phan()
				return "luu"
			except CamQuyen:
				return "chan"
	kho, bep = {"custom_phong_ban": "Kho - TV", "custom_kho_phu_trach": None}, {"custom_phong_ban": "Bếp Pastry - TV"}
	la("tự đổi", luu(kho, bep), "chan")
	la("tự điền khi trống", luu({}, bep), "chan")
	la("tự đổi kho phụ trách", luu(kho, dict(kho, custom_kho_phu_trach=TONG)), "chan")
	la("ô khác, trống và None là một", luu(kho, dict(kho, custom_kho_phu_trach="", first_name="A")), "luu")
	la("quản trị, người khác, tạo mới, đường nội bộ", [luu(kho, bep, vai=("System Manager",)), luu(kho, bep, ai="ql"),
		luu(kho, bep, moi_tao=True), luu(kho, bep, bo_qua=True)], ["luu"] * 4)


@ca("v1332: ca hôm trước mà kho chưa đếm thì đếm phiếu hôm nay; hôm trước đã đếm, hay ca trước mốc, thì thôi")
def _ca_hom_truoc():
	def doc(hom_qua, hom_nay, ngay_ca="2027-01-04"):
		ph = {"2027-01-04": hom_qua, "2027-01-05": hom_nay}
		with um.patch.object(kk, "nowdate", lambda: "2027-01-05"), um.patch.object(_fr, "get_roles", lambda *a: ["Kiểm kê viên"], create=True), \
				um.patch.object(vtd, "bat", lambda ma: True), um.patch.object(kk, "kho_dem_ngay", lambda: DS), um.patch.object(vcl, "_bo_phan", lambda *a: ""), \
				um.patch.object(kk, "duoc_dem_kho", lambda k: True), um.patch.object(kk, "_bo_phan_ho_so", lambda: ""), \
				um.patch.object(kk, "lich_kho", lambda k, n: {"dong": [{}] * 10}), \
				um.patch.object(kk, "_phieu_hom_nay", lambda k, n: ph.get(n) and {"trang_thai": ph[n], "so_mon": 10, "da_dem": 1}):
			d = kk.viec_dem_cua_toi("Kho - TV", [ngay_ca])
			return d and d["xong"]
	la("qua 0 giờ: chưa có phiếu, đếm dở là còn giữ", [doc(None, None), doc("Đang kiểm", None), doc("Đang kiểm", "Đang kiểm")], [0, 0, 0])
	la("hôm trước đã đếm thì không giữ", [doc(x, None) for x in ("Chờ duyệt", "Đã chốt", "Đã ghi sổ")], [None] * 3)
	la("hôm nay đếm bù rồi", doc(None, "Đã ghi sổ"), 1)
	la("ca trước mốc 02/01/2027, ca ngày mai: không giữ", [doc(None, None, "2027-01-01"), doc(None, None, "2027-01-06")], [None, None])


@ca("v1332: Nghỉ giữa ca khi còn dưới một tiếng coi như về; xin bổ sung giờ ra cũng phải đếm, tắt công tắc thì thôi")
def _loi_khac():
	from vagabond import cham_hoi as ch
	r = {"ngay": NGAY, "gio_vao": "06:00", "gio_ra": "14:00"}
	la("nghỉ", [ch.nghi_la_ve(r, NGAY + x) for x in (" 11:30:00", " 13:00:00", " 13:01:00", " 13:59:00")], [False, False, True, True])

	def xin(d, chan_dem=1):
		with um.patch.object(cv, "cai_dat", lambda: cv.lay_cai_dat({"cai_dat": {"chan_dem": chan_dem}})), um.patch.object(kk, "viec_dem_cua_toi", lambda bp, ng: d):
			try:
				cv.kiem_bo_sung_ra("Bếp Pastry - TV", NGAY)
				return "gui"
			except _fr.ValidationError as e:
				return str(e)
	dung("chưa đếm thì nói cách gỡ: " + xin(_d(0)), "Chốt phiếu rồi gửi lại" in xin(_d(0)))
	la("đã đếm, không có việc, tắt công tắc", [xin(_d(1)), xin(None), xin(_d(0), 0)], ["gui"] * 3)


@ca("v1332: hồ sơ nhân sự ghi Kho thì đếm được Kho tổng dù tài khoản ghi bếp; người bếp thì không")
def _quyen_dem():
	from vagabond import cham_cong as cc

	def duoc(hs):
		with um.patch.object(kk, "duoc_duyet", lambda: False), um.patch.object(vcl, "_bo_phan", lambda *a: "Bếp Pastry - TV"), \
				um.patch.object(vcl, "_kho_cua", lambda *a: []), um.patch.object(cc, "toi", lambda: hs):
			return kk.duoc_dem_kho(TONG)
	la("theo hồ sơ", [duoc({"bo_phan": "Kho - TV"}), duoc({"bo_phan": "Bếp Pastry - TV"}), duoc(None)], [True, False, False])


@ca("v1332: lập phiếu chọn bộ phận khác không đổi bộ phận tài khoản (hanh_vi/bo_phan_phieu_1332.js)")
def _phieu_khong_doi_tk():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/bo_phan_phieu_1332.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	dung((r.stdout + r.stderr)[-1500:], r.returncode == 0)


@ca("v1146: chưa có phiếu, đang đếm dở là chưa xong; đã chốt, chờ kế toán, đã ghi sổ là xong")
def _xong_chua():
	d = _toi()[0]
	la("chưa có phiếu", (d["xong"], d["da_dem"], d["so_mon"], d["ten"]), (0, 0, 10, "Bếp Pastry"))
	for tt, mong in (("Đang kiểm", 0), ("Chờ duyệt", 1), ("Đã chốt", 1), ("Đã ghi sổ", 1)):
		d, hoi = _toi(phieu={"trang_thai": tt, "so_mon": 10, "da_dem": 4})
		la(tt, (d["xong"], d["da_dem"], hoi), (mong, 4, [(PASTRY, NGAY)]))


@ca("v1146: không giữ người lại vì việc họ không làm được: tắt việc, ca hôm qua, không có quyền đếm, kho không có món đến hạn")
def _khong_giu():
	for ten, k in (("tắt Đếm hôm nay", {"bat": False}), ("ca qua đêm của hôm qua", {"ngay_ca": ("2026-12-27",)}), ("không có vai kiểm kê", {"vai": ("Employee",)}),
			("không được đếm kho đó", {"duoc": False}), ("không món nào đến hạn", {"mon": 0}), ("bộ phận khác", {"hs": "Phục vụ - TV"})):
		la(ten, _toi(**k)[0], None)
	dung("hai ca nối tiếp, ca sau của hôm nay thì có việc", _toi(ngay_ca=("2026-12-27", NGAY))[0])


def _d(xong, da=3):
	return {"kho": PASTRY, "ten": "Bếp Pastry", "so_mon": 10, "da_dem": da, "xong": xong}


def _ra(dem, chan_ra, viec=(), chan_dem=1):
	"""Chạy kiem_ra_ca và cho_cua_toi thật, chỉ thay phần đọc dữ liệu. dem: dict, None hay lỗi."""
	def doc(bp, ngay):
		if isinstance(dem, Exception):
			raise dem
		return dem
	cd, nk = cv.lay_cai_dat({"cai_dat": {"chan_ra": chan_ra, "chan_dem": chan_dem}}), []
	dong = [_fr._dict(name="LC-1", ngay=NGAY, bo_phan="Bếp Pastry - TV", ca="", phat_sinh=1)]
	with um.patch.object(cv, "cai_dat", lambda: cd), um.patch.object(cv, "dam_bao", lambda *a: 0), um.patch.object(cv, "viec_cua_dong", lambda r: list(viec)), \
			um.patch.object(kk, "viec_dem_cua_toi", doc), um.patch.object(_fr, "log_error", lambda *a, **k: nk.append("log")), \
			um.patch.object(_fr, "get_traceback", lambda: "", create=True):
		try:
			cv.kiem_ra_ca(dong)
			ra = "ra"
		except _fr.ValidationError as e:
			ra = str(e)
		return ra, cv.cho_cua_toi(None, dong, NGAY + " 14:00:00"), nk


def _viec(tt):
	return _fr._dict(name="VC-1", ten_viec="Quét sân", trang_thai=tt, chan_ra=1, han_den=NGAY + " 15:00:00",
		han_tu=None, ten_ca="", bang_chung="", ho_ten_xong="", ly_do="", cach="chung")


@ca("v1146: chưa đếm thì chặn Ra ca kể cả Ca phát sinh và khi công tắc chung đang tắt; việc khác vẫn theo công tắc chung")
def _chan():
	ra, the, _n = _ra(_d(0), 0, [_viec(cv.CHUA)])
	dung("chặn, nói cách gỡ: " + ra, "Bếp Pastry chưa đếm xong 10 món hôm nay (đã đếm 3)" in ra and "Chốt phiếu" in ra)
	la("thẻ: việc đếm đứng đầu, chỉ việc đếm chặn", (the["con_chan"], the["chan_bat"], the["tong"], the["xong"], the["ds"][0]["ten"], "Quét sân" in the["cau_chan"]),
		(1, 1, 2, 0, "Đếm 10 món Bếp Pastry", False))
	ra, the, _n = _ra(_d(1), 0, [_viec(cv.CHUA)])
	la("đếm xong, công tắc chung tắt: ra được, không khoá nút", (ra, the["con_chan"], the["chan_bat"], the["xong"]), ("ra", 0, 0, 1))
	ra, the, _n = _ra(_d(1), 1, [_viec(cv.CHUA)])
	la("đếm xong, công tắc chung bật: việc khác vẫn chặn", ("Quét sân" in ra, the["con_chan"]), (True, 1))
	la("hai thứ cùng thiếu", _ra(_d(0), 1, [_viec(cv.CHUA)])[1]["con_chan"], 2)


@ca("v1146: tắt công tắc Đếm 10 món, bộ phận không phải đếm hay máy đọc lỗi thì Ra ca bình thường")
def _khong_chan():
	la("công tắc tắt", _ra(_d(0), 0, chan_dem=0)[:2], ("ra", None))
	la("không có việc đếm", _ra(None, 0)[:2], ("ra", None))
	ra, the, nk = _ra(RuntimeError("hỏng"), 0)
	la("lỗi máy: ghi lỗi, không giữ người", (ra, the, nk), ("ra", None, ["log", "log"]))
	la("chưa ai chỉnh cài đặt thì công tắc đang bật; tắt là tắt", [cv.lay_cai_dat({"cai_dat": x})["cai_dat"]["chan_dem"] for x in ({}, {"chan_ra": 0}, {"chan_dem": 0})], [1, 1, 0])


@ca("v1146: phiếu máy chia không bỏ bớt món được để chốt cho nhanh; thêm món, phiếu lập tay thì như cũ")
def _khong_bo_mon():
	def luu(ma, dau=1, tt="Đang kiểm", da_dem=0, tu="Đang kiểm"):
		def p(ds, tt="Đang kiểm"):
			x = {"kho": PASTRY, "ngay_kiem": NGAY, "vgb_may_chia": dau, "trang_thai": tt,
				"items": [{"item_code": m, "item_name": "Món " + m, "da_dem": da_dem} for m in ds]}
			return NS(get=lambda k, d=None: x.get(k, d), **x)
		d = p(ma, tt)
		d.get_doc_before_save = lambda: p(["A", "B"], tu)
		with um.patch.object(kk, "duoc_dem_kho", lambda k: True):
			try:
				kk.giu_dau_may_chia(d)
				return d.vgb_may_chia
			except _fr.ValidationError as e:
				return str(e)
	dung("bỏ món B", "không bỏ bớt món: Món B" in str(luu(["A"])))
	la("đủ món, thêm món", (luu(["A", "B"]), luu(["B", "A", "C"])), (1, 1))
	la("phiếu lập tay", luu(["A"], dau=0), 0)
	# Lưu thẳng trạng thái (không qua nút Chốt phiếu) cũng không lách được việc đếm.
	for tt in ("Chờ duyệt", "Đã chốt"):
		dung(tt + " khi chưa đếm", "Còn 2 món chưa nhập số" in str(luu(["A", "B"], tt=tt)))
		la(tt + " khi đã đếm đủ", luu(["A", "B"], tt=tt, da_dem=1), 1)
	# Codex #1143: huỷ rồi khôi phục là hai lần lưu, lần sau không được coi là đã đếm.
	for tt in ("Chờ duyệt", "Đã chốt", "Đã ghi sổ"):
		dung("khôi phục phiếu đã huỷ sang " + tt, "Còn 2 món chưa nhập số" in str(luu(["A", "B"], tu="Đã huỷ", tt=tt)))
	for tt, tu in (("Đã huỷ", "Đang kiểm"), ("Đang kiểm", "Đã huỷ"), ("Chờ duyệt", "Chờ duyệt")):
		dung("bỏ món khi %s sang %s" % (tu, tt), "không bỏ bớt món" in str(luu(["A"], tu=tu, tt=tt, da_dem=1)))
	la("phiếu đã chốt từ bản cũ còn món chưa đếm: kế toán vẫn ghi sổ được", luu(["A", "B"], tu="Chờ duyệt", tt="Đã ghi sổ"), 1)
	la("huỷ phiếu thì được, vì phải đếm phiếu mới", luu(["A", "B"], tt="Đã huỷ"), 1)


@ca("v1146 màn Chấm công thật: nút Ra ca khoá, bấm việc đếm mở thẳng phiếu (hanh_vi/dem_chan_ra_ca_1146.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/dem_chan_ra_ca_1146.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	dung((r.stdout + r.stderr)[-1500:], r.returncode == 0)
