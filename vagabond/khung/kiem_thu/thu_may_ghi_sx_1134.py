# -*- coding: utf-8 -*-
"""Ca kiểm v1134: máy tự ghi sản xuất mỗi đêm (anh Việt chọn 28/12/2026). Dữ liệu giả cùng dạng."""

import unittest.mock as um
from datetime import date
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import may_ghi_sx as M  # noqa: E402
from vagabond import tin_hao_hut as th  # noqa: E402
from vagabond import tru_kho_bu as tb  # noqa: E402

SALES, D1, BEP = "Kho Sales Thử - TV", "Kho D1 Thử - TV", "Pastry - Thành phẩm - TV"
DIEM = {SALES, D1}


@ca("v1134 số cần làm: bớt tồn tại điểm bán, tồn ở kho bếp thì chờ chuyển chứ không làm thêm, tồn của điểm bán khác không bớt sang")
def _so_can():
	lam, cho = M.tinh_can_lam({("BANH01", D1): 10, ("BANH01", SALES): 4}, {("BANH01", D1): 2, ("BANH01", BEP): 5}, DIEM)
	la("bếp còn 5: D1 chờ chuyển 5, làm 3; Sales làm đủ 4", (lam, cho),
		({("BANH01", D1): 3, ("BANH01", SALES): 4}, {("BANH01", D1): 5}))
	lam, cho = M.tinh_can_lam({("BANH01", D1): 3}, {("BANH01", SALES): 9}, DIEM)
	la("Sales còn 9 là bánh của Sales", (lam, cho), ({("BANH01", D1): 3}, {}))
	lam, cho = M.tinh_can_lam({("BANH01", D1): 3}, {("BANH01", D1): 3}, DIEM)
	la("đủ tồn: không làm", (lam, cho), ({}, {}))
	la("tồn âm không cộng thành thiếu thêm", M.tinh_can_lam({("B", D1): 3}, {("B", D1): -2}, DIEM)[0], {("B", D1): 3})


@ca("v1134 phần dư theo Kiểm bánh: bếp làm 28, bán 26 thì ghi 28; chạy lại không ghi thêm; đã có phiếu tay hay kiểm kê thì trừ ra")
def _du():
	lam, _ = M.tinh_can_lam({("B", SALES): 26}, {}, DIEM, {"B": 28}, {}, SALES)
	la("đêm đầu", lam, {("B", SALES): 28})
	lam, _ = M.tinh_can_lam({}, {("B", SALES): 2}, DIEM, {"B": 28}, {"B": 28}, SALES)
	la("chạy lại", lam, {})
	# Đêm hai: làm thêm 30, bán 30 (2 lấy từ tồn, còn thiếu 28).
	lam, _ = M.tinh_can_lam({("B", SALES): 28}, {}, DIEM, {"B": 58}, {"B": 28}, SALES)
	la("đêm hai còn dư đúng 2", lam, {("B", SALES): 30})
	la("bếp đã tự hoàn tất 20", M.tinh_can_lam({}, {}, DIEM, {"B": 28}, {"B": 20}, SALES)[0], {("B", SALES): 8})
	la("bán nhiều hơn số Bếp làm: theo số bán", M.tinh_can_lam({("B", SALES): 9}, {}, DIEM, {"B": 5}, {}, SALES)[0], {("B", SALES): 9})
	la("bán 5, bếp còn 5 chưa chuyển: phần dư không làm lại 5 cái đó",
		M.tinh_can_lam({("B", SALES): 5}, {("B", BEP): 5}, DIEM, {"B": 5}, {}, SALES), ({}, {("B", SALES): 5}))
	la("không rõ kho Kiểm bánh: không ghi dư", M.tinh_can_lam({}, {}, DIEM, {"B": 5}, {}, "")[0], {})


@ca("v1134 thiếu nguyên liệu: thử cả số, một nửa, một phần tư; bánh đếm cái tròn số nguyên")
def _lan_thu():
	la("cái", M.cac_lan_thu(9.0, True), [9.0, 4.0, 2.0, 1.0])
	la("cần nhiều vẫn thử tới 1 cái", M.cac_lan_thu(100.0, True), [100.0, 50.0, 25.0, 12.0, 6.0, 3.0, 1.0])
	la("cần rất nhiều", M.cac_lan_thu(5000.0, True)[-1], 1.0)
	la("gram thử tới nhỏ nhất", M.cac_lan_thu(100.0, False)[-1] <= 0.002, True)
	la("một cái", M.cac_lan_thu(1.0, True), [1.0])
	la("gram", M.cac_lan_thu(1.5, False, 3), [1.5, 0.75, 0.375])
	la("không", M.cac_lan_thu(0, True), [])
	la("Món, Cái, PCS không bật số nguyên vẫn đếm nguyên", [M.dem_nguyen(d, 0) for d in ("Món", "Cái", "PCS", "Hũ")], [True] * 4)
	la("gram, ML lẻ được", [M.dem_nguyen(d, 0) for d in ("Gram", "ML", "Kg", "")], [False] * 4)
	la("đơn vị bật số nguyên", (M.dem_nguyen("Nos", 1), M.dem_nguyen("Gram", 1)), (True, True))
	la("tròn lên", (M.lam_tron(2.2, True), M.lam_tron(2.0000001, True), M.lam_tron(2.2, False)), (3.0, 2.0, 2.2))


@ca("v1134 bán thành phẩm cấp dưới: chỉ làm phần thiếu, giữ phần của lệnh cấp trên như app")
def _con():
	vt = [{"ma": "C1", "can": 2}, {"ma": "C2", "can": 4}, {"ma": "NVL", "can": 60}]
	la("thiếu", M.ke_hoach_con(vt, 1, {"C1": 1}, {"C1", "C2"}), [("C1", 1.0), ("C2", 4.0)])
	giu = M.giu_cua_lenh(vt, 1, {})
	la("giữ", giu, {"C1": 2.0, "C2": 4.0, "NVL": 60.0})
	la("lệnh con không ăn phần giữ", M.ke_hoach_con([{"ma": "C1", "can": 4}], 1, {"C1": 2}, {"C1"}, giu), [("C1", 4.0)])
	la("làm một nửa lệnh", M.ke_hoach_con(vt, 0.5, {}, {"C2"}), [("C2", 2.0)])


@ca("v1134 lý do ngắn: bỏ thẻ HTML, mã lệnh, câu bảo bếp bấm nút")
def _ly_do():
	la("câu", M.gon_ly_do("Chưa hoàn tất được lệnh LSX-1: kho Pastry chưa đủ nguyên liệu. <b>Bơ</b> cần 5 g. Lệnh này chưa ghi sổ. Bấm Gửi"),
		"kho Pastry chưa đủ nguyên liệu. Bơ cần 5 g.")
	la("trống", M.gon_ly_do(None), "lỗi chưa rõ")


@ca("v1134 trống ngày bật là TẮT: không khoá, không đọc, không ghi, không xếp việc; ngày bật chưa tới cũng vậy")
def _tat():
	xep = []
	for m in (None, "2099-01-01"):
		with um.patch("vagabond.hach_toan_kho._moc", lambda o, m=m: m), um.patch.object(M, "nowdate", lambda: "2026-12-28"), \
				um.patch.object(M, "getdate", lambda x: date.fromisoformat(str(x)[:10])), \
				um.patch.object(frappe, "db", NS(), create=True), \
				um.patch.object(frappe, "enqueue", lambda *a, **k: xep.append(a), create=True):
			la("tắt", M.chay(), {"tat": 1})
			M.xep()
	la("không xếp việc", xep, [])


@ca("v1134 đã bật: hoá đơn trước ngày bật không tự lấy bánh máy ghi, nút Trừ bù bấm tay vẫn thấy")
def _hd_cu():
	loc = []

	def get_all(dt, filters=None, **k):
		loc.append(filters.get("posting_date"))
		return []
	with um.patch.object(tb.frappe, "get_all", get_all, create=True), um.patch("vagabond.hach_toan_kho._moc", lambda o: "2026-10-01"):
		for may in (date(2026, 12, 28), None, date(2026, 9, 1)):
			with um.patch.object(M, "moc_hieu_luc", lambda may=may: may):
				tb._hd_cho(None)
				tb._hd_cho(None, tu_dong=False)
	la("mốc đọc", [x[1] for x in loc], ["2026-12-28", "2026-10-01", "2026-10-01", "2026-10-01", "2026-10-01", "2026-10-01"])


@ca("v1134 đang lượt máy ghi: phiếu nhập kho điểm bán không xếp việc trừ bù, không báo từng phiếu vào nhóm")
def _im_lang():
	from vagabond import tin_kho
	them, bao = [], []
	doc = Doi(purpose="Manufacture", items=[Doi(t_warehouse=D1)])
	db = NS(after_commit=NS(add=them.append))
	for dang in (True, False):
		with um.patch.object(tb.frappe, "flags", {"vgb_dang_may_ghi_sx": dang}, create=True), um.patch.object(tb.frappe, "db", db, create=True), \
				um.patch.object(tb, "tat_ca_kho_diem", lambda: {D1}), um.patch.object(tin_kho, "_loai_phieu", lambda d: "san_xuat"), \
				um.patch.object(tin_kho, "_bao_bep_xuat_nvl", bao.append):
			tb.khi_nhap_kho(doc)
			tin_kho.khi_ghi_so_phieu_kho(doc)
		la("đang lượt %s" % dang, (len(them), len(bao)), (0, 0) if dang else (1, 1))


@ca("v1134 món nước đã trừ nguyên liệu theo công thức thì bản tin thôi nhắc; chưa trừ, chưa chốt, chốt thiếu nguyên liệu thì vẫn nhắc")
def _mon_nuoc():
	can = {("SUA", D1): 200, ("TRA", D1): 5}
	chot = {("SUA", D1): 400, ("TRA", D1): 10}
	la("đủ", th.da_tru_theo_ct(can, chot, 0), True)
	la("còn chưa trừ kho", th.da_tru_theo_ct(can, chot, 1), False)
	la("chưa chốt", th.da_tru_theo_ct(can, None, 0), False)
	la("chốt rỗng", th.da_tru_theo_ct(can, {}, 0), False)
	la("món không bung ra gì", th.da_tru_theo_ct({}, chot, 0), False)
	la("chốt của ly khác, thiếu trà của món này", th.da_tru_theo_ct(can, {("SUA", D1): 400}, 0), False)
	la("khách đổi sữa hết", th.da_tru_theo_ct(can, {("TRA", D1): 10, ("YEN", D1): 400}, 0, {"SUA"}), True)
	ban = [{"ma": "N1", "ten": "Trà sữa thử", "sl": 2, "dvt": "Ly", "ton": 0, "hd": "A", "da_ct": True},
		{"ma": "N1", "ten": "Trà sữa thử", "sl": 1, "dvt": "Ly", "ton": 0, "hd": "B"}]
	x = th.ban_chua_xac_minh(ban)
	la("chỉ còn tờ B", (x["mon"], x["hd"], x["theo_dvt"]), (1, 1, {"ly": 1.0}))


@ca("v1134 bản tin: bật máy ghi thì nêu số đã ghi, món chưa ghi kèm lý do, việc về kế toán giá thành; tin bếp thôi nhắc hoàn tất lệnh")
def _tin():
	ban = [{"ma": "B1", "ten": "Bánh thử", "sl": 4, "dvt": "Cái", "ton": 1, "bep": "Pastry"}]
	g = th.mon_ban_chua_lenh(ban, set())
	may = {"da": [{"ma": "B2", "ten": "Bánh hai", "sl": 7, "dvt": "Cái"}],
		"chua": [{"ma": "B1", "ten": "Bánh thử", "sl": 4, "dvt": "Cái", "ly_do": "kho Pastry chưa đủ nguyên liệu"}]}
	tin = th.soan("2026-12-21", "2026-12-27", g, None, [], [], [], 0, 0, may=th.may_ghi_gon(may))
	dung("số đã ghi", "Máy đã tự ghi sản xuất theo số bán và Kiểm bánh: 1 món, 7 cái." in tin)
	dung("món chưa ghi", "1 món. Nhiều nhất: Bánh thử 4 cái (kho Pastry chưa đủ nguyên liệu)." in tin)
	dung("không giao bếp", "[Bếp]" not in tin)
	d = {"ban": ban, "da_lam": set(), "kho_bep": [], "lan_cuoi": {}, "may": may}
	la("tin bếp Pastry", th.theo_bep(d, "2026-12-27")["Pastry"][0], None)
	la("BC18", [(x["muc"], x["so"]) for x in th.dong_bao_cao(d, "2026-12-27") if x["muc"] in (th.MUC_MAY, th.MUC_MAY_DA)],
		[(th.MUC_MAY, 4.0), (th.MUC_MAY_DA, 7.0)])
	d["may"] = None
	dung("chưa bật: tin bếp như cũ", th.theo_bep(d, "2026-12-27")["Pastry"][0]["mon"] == 1)
	dung("chưa bật: tin kế toán như cũ", "[Bếp] Bánh giữ tồn" in th.soan("2026-12-21", "2026-12-27", g, None, [], [], [], 0, 0))


@ca("v1134 lịch 23:35 chỉ xếp việc, sau chuỗi ghi sổ hoá đơn 23:00")
def _lich():
	from vagabond import hooks
	dung("có lịch", "vagabond.may_ghi_sx.xep" in hooks.scheduler_events["cron"]["35 23 * * *"])


@ca("v1134 chạy lại trong cùng ngày: báo cáo chỉ đọc lỗi của lượt cuối, vẫn cộng các kho trong lượt đó")
def _nhat_ky_theo_luot():
	from vagabond import nhat_ky_dong_bo as nk
	kho, luc = [], [0]

	def ghi(nhip, ma_don, doi_tuong, ten, viec, truong="", cu="", moi="", can=0, ghi_chu=""):
		kho.append(NS(nhip=nhip, ma_don=ma_don, doi_tuong=doi_tuong, ten_doi_tuong=ten, gia_tri_moi=str(moi), ghi_chu=ghi_chu))

	def lay(dt, filters=None, order_by="", limit_page_length=0, **k):
		if dt == "Stock Entry":  # v1416: phiếu chuyển bánh theo Sổ lệnh, ca này không có
			return []

		def dat(d):
			for o, v in filters.items():
				x = getattr(d, o)
				if not (v[1][0] <= x <= v[1][1] if isinstance(v, list) else x == v):
					return False
			return True
		ra = [d for d in kho if dat(d)]
		if order_by.endswith("desc"):
			ra.sort(key=lambda d: getattr(d, order_by.split()[0]), reverse=True)
		return ra[:limit_page_length or None]

	def gio():
		luc[0] += 1
		from datetime import datetime
		return datetime(2026, 12, 28, 23, 35, luc[0])

	def thieu():
		return [(x["ma"], x["sl"]) for x in M.cho_bao_cao("2026-12-28", "2026-12-28")["chua"]]
	thieu_2_kho = {"da": {}, "hd": 0, "chua": {("B", SALES): {"so": 2, "ly_do": "x"}, ("B", D1): {"so": 3, "ly_do": "y"}}}
	with um.patch.object(nk, "ghi", ghi), um.patch.object(M.frappe, "get_all", lay), um.patch.object(M, "now_datetime", gio), \
			um.patch.object(M, "moc", lambda: date(2026, 12, 28)), um.patch.object(tb, "tat_ca_kho_diem", lambda: DIEM), \
			um.patch.object(M, "getdate", lambda x: date.fromisoformat(str(x))), \
			um.patch.object(M.frappe, "db", NS(sql=lambda *a, **k: [])), \
			um.patch.object(M.frappe, "get_cached_value", lambda *a, **k: "Cái", create=True):
		M._ghi_nhat_ky("2026-12-28", thieu_2_kho)
		la("cộng hai kho", thieu(), [("B", 5.0)])
		M._ghi_nhat_ky("2026-12-28", thieu_2_kho)
		la("chạy lại vẫn thiếu: không cộng đôi", thieu(), [("B", 5.0)])
		M._ghi_nhat_ky("2026-12-28", {"da": {("B", SALES): 5}, "hd": 1, "chua": {}})
		la("lượt cuối đủ: hết thiếu", thieu(), [])


@ca("v1391 thử số nhỏ hơn mà gặp lỗi khác: vẫn giữ lý do thiếu nguyên liệu của lần thử đầu")
def _giu_ly_do():
	def hong(ma, bom, sl, *a):
		raise frappe.ValidationError("kho Bếp chưa đủ nguyên liệu. Bột thử cần 9" if sl > 4 else "Lỗi khác của ERPNext")
	db = NS(savepoint=lambda d: None, commit=lambda: None)
	with um.patch.object(M, "_lam", hong), um.patch.object(M.frappe, "db", db, create=True), \
			um.patch.object(M.frappe, "generate_hash", lambda length=10: "x", create=True), \
			um.patch.object(M.frappe, "flags", {}, create=True), um.patch.object(M.frappe, "local", NS(), create=True), \
			um.patch.object(M.frappe, "get_traceback", lambda: "", create=True), \
			um.patch.object(M, "_la_thieu", lambda e: "chưa đủ nguyên liệu" in str(e)), \
			um.patch("vagabond.lo_hang.lui_diem_luu", lambda *a: None), um.patch("vagabond.loi_csdl.chet_giao_dich", lambda e: False):
		dat, ly_do = M._thu_lam("B", "BOM-B", 9.0, True, "K", "D", "TV", "", False)
	la("không ghi gì", dat, 0)
	la("đủ hai lý do, thiếu nguyên liệu đứng trước", ly_do, "kho Bếp chưa đủ nguyên liệu. Bột thử cần 9; Lỗi khác của ERPNext")
