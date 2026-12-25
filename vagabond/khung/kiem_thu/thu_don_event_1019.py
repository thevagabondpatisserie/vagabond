# -*- coding: utf-8 -*-
"""v1019: đơn event đợt 2 (anh Việt 24/12/2026): bánh công ty làm từ món có sẵn (cỡ, hộp, nguyên liệu),
việc các bộ phận đồng bộ trên app, tiền của đơn bằng mọi cách trả.

Phần thuần của don_event_thuan.py, sao_ke_duyet.da_thu_sau_ghi và hành vi màn (hanh_vi/don_event_1019.js).
Dữ liệu giả. Phần chạm ERPNext thật ở kiem_that/thu_don_event_1019.py.
"""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond import don_event_thuan as t


def _don(**k):
	d = {"ngay": "2026-12-30", "gia_tri": 30000000, "khach_hang": "KH-GIA", "co_in": 0, "noi_dung_in": "",
		"ban_so": 1, "bep_xem_ban": 1, "mon": [
			{"ma": "", "ten": "Bûche giả cỡ 1/3", "sl": 300.0, "mon_goc": "BANH-GOC", "ty_le": 0.3333, "hop": "HOP-GIA"},
			{"ma": "BANH-GIA-1", "ten": "Croissant giả", "sl": 100.0, "mon_goc": "", "ty_le": 0, "hop": ""}]}
	d.update(k)
	return d


@ca("v1019 cỡ: 1/3, 35%, 35, 0,5 đọc đúng; 0, âm, quá 100%, chữ lạ là lỗi; tên cỡ 1/2, 1/3, 1/4, phần trăm")
def _co():
	la("đọc", [t.chuan_ty_le(x) for x in ("1/3", "35%", "35", "0,5", 0.25, "100", "1")],
		[0.3333, 0.35, 0.35, 0.5, 0.25, 1.0, 1.0])
	la("sai", [t.chuan_ty_le(x) for x in ("0", "-1", "150%", "abc", "", None, "1/0", True)], [None] * 8)
	la("tên", [t.ten_co(x) for x in (0.5, 0.3333, 0.25, 0.35, 1, 0.125)], ["1/2", "1/3", "1/4", "35%", "nguyên cỡ", "12,5%"])


@ca("v1019 dòng làm từ món có sẵn: giữ bánh gốc, cỡ, hộp; thiếu cỡ là lỗi đúng dòng; món có mã không mang bánh gốc")
def _dong():
	ra, loi = t.chuan_dong([
		{"ten": "", "mon_goc": "BANH-GOC", "ty_le": "1/3", "hop": "HOP-GIA", "sl": 300},
		{"ten": "Bûche nhỏ giả", "mon_goc": "BANH-GOC", "ty_le": "", "sl": 10},
		{"ma": "BANH-GIA-1", "ten": "Croissant giả", "sl": 5, "mon_goc": "BANH-GOC", "ty_le": "1/2", "hop": "HOP-GIA"},
		{"ten": "Trà giả", "sl": 2, "hop": "HOP-GIA"},
	])
	la("dòng sạch", [(x["ten"], x["mon_goc"], x["ty_le"], x["hop"], x["lam_rieng"]) for x in ra],
		[("", "BANH-GOC", 0.3333, "HOP-GIA", 1), ("Croissant giả", "", 0, "", 0), ("Trà giả", "", 0, "HOP-GIA", 1)])
	la("một lỗi cỡ", len(loi), 1)
	dung("lỗi nói dòng 2", "Dòng 2" in loi[0] and "cỡ" in loi[0])


@ca("v1019 nguyên liệu: công thức bánh gốc nhân cỡ nhân số cái, cộng dồn nhiều dòng, hộp mỗi cái một; thiếu so với tồn")
def _nvl():
	ct = {"BANH-GOC": (2.0, [("BOT-GIA", 1000.0), ("BO-GIA", 400.0), ("", 5.0), ("DUONG-GIA", 0)])}
	la("một dòng", t.nvl_lam_tu(ct["BANH-GOC"][1], 2.0, 0.25, 8), [("BOT-GIA", 1000.0), ("BO-GIA", 400.0)])
	mon = [{"mon_goc": "BANH-GOC", "ty_le": 0.5, "sl": 4, "hop": "HOP-GIA"},
		{"mon_goc": "BANH-GOC", "ty_le": 0.25, "sl": 8, "hop": "HOP-GIA"},
		{"mon_goc": "CHUA-CO-CT", "ty_le": 0.5, "sl": 4, "hop": ""},
		{"ma": "BANH-GIA-1", "sl": 100}]
	nvl, hop = t.nhu_cau_don(mon, ct)
	la("cộng dồn nguyên liệu", nvl, [("BOT-GIA", 2000.0), ("BO-GIA", 800.0)])
	la("hộp", hop, [("HOP-GIA", 12.0)])
	la("thiếu", t.thieu_hang(nvl + hop, {"BOT-GIA": 2500, "BO-GIA": 300, "HOP-GIA": 12}), [("BO-GIA", 800.0, 300.0, 500.0)])
	# Codex #1002: hộp của bánh bán lẻ trong công thức gốc không nhân cỡ; giá vốn cùng quy tắc.
	bb = lambda ma: ma.startswith("HOP")
	la("bỏ bao bì khỏi công thức gốc", t.bo_bao_bi([("BOT-GIA", 1000.0, 50000), ("HOP-LON", 1.0, 20000), ("", 1, 1)], bb),
		[("BOT-GIA", 1000.0, 50000)])
	la("giá vốn một cái không gồm hộp gốc", round(t.von_lam_tu(t.bo_bao_bi([("BOT-GIA", 1000.0, 60000), ("HOP-LON", 2.0, 40000)], bb), 2, "1/2")),
		15000)
	dung("cần kiểm hàng khi có bánh gốc hoặc hộp", t.can_thu_mua(mon) and not t.can_thu_mua([{"ma": "X", "sl": 1}]))


@ca("v1019 khách đổi cỡ, hộp, bánh gốc, in logo: bản mới ghi đúng câu; cỡ, hộp không phải dòng tiền nên Bếp vẫn nhận")
def _so_sanh():
	cu = {"ten": "x", "ngay": "2026-12-30", "mon": [dict(_don()["mon"][0], ten_goc="Bûche giả", ten_hop="Hộp giả", dvt="cái", ghi_chu="")]}
	moi = {"ten": "x", "ngay": "2026-12-30", "co_in": 1, "noi_dung_in": "Logo công ty giả",
		"mon": [dict(cu["mon"][0], ty_le=0.25, hop="HOP-GIA-2", ten_hop="Hộp giả nhỏ")]}
	d = t.so_sanh(cu, moi)
	la("câu đổi", d, ["Cỡ Bûche giả cỡ 1/3: 1/3 → 1/4", "Hộp Bûche giả cỡ 1/3: Hộp giả → Hộp giả nhỏ",
		"In logo, thiệp Không → Có", "Nội dung in (trống) → Logo công ty giả"])
	la("Bếp nhận đủ", t.cho_bep(d), d)
	moi2 = {"ten": "x", "ngay": "2026-12-30", "mon": [dict(cu["mon"][0], mon_goc="BANH-GOC-2", ten_goc="Bánh gốc khác")]}
	la("đổi bánh gốc", t.so_sanh(cu, moi2), ["Bánh gốc Bûche giả cỡ 1/3: Bûche giả → Bánh gốc khác"])
	dung("ô mới nằm trong khoá Desk", {"mon_goc", "ty_le", "hop"} <= set(t.TRUONG_MON)
		and {"co_in", "noi_dung_in", "brief_in", "viec_bo_phan", "tra_sau_hd"} <= set(t.TRUONG_KHOA))
	la("Desk đổi cỡ bị bắt", t.truong_bi_doi({"mon_event": [{"ty_le": 0.3333}]}, {"mon_event": [{"ty_le": 0.25}]}), ["mon_event"])


@ca("v1019 việc các bộ phận: đơn cần ai thì có dòng người đó; bấm xong lưu dấu; khách đổi đúng phần thì mở lại, đổi phần khác thì giữ")
def _viec():
	don = _don()
	v = {x["bp"]: x for x in t.viec_bo_phan(don, {})}
	la("đủ bộ phận (không in thì không Marketing)", sorted(v), ["bep", "ke_toan", "thu_mua"])
	la("Thu mua chờ, hai nút", (v["thu_mua"]["xong"], v["thu_mua"]["nut"]), (0, ["du_hang", "da_dat"]))
	luu = t.bam_xong({}, don, "du_hang", "thu@x.invalid", "2026-12-24 20:00")
	luu = t.bam_xong(luu, don, "da_kiem", "kt@x.invalid", "2026-12-24 20:01")
	v = {x["bp"]: x for x in t.viec_bo_phan(don, luu)}
	la("xong sau khi bấm", (v["thu_mua"]["xong"], v["thu_mua"]["tt"], v["ke_toan"]["xong"]), (1, "Đủ hàng", 1))
	# Khách đổi giá: Kế toán mở lại, Thu mua giữ.
	v = {x["bp"]: x for x in t.viec_bo_phan(dict(don, gia_tri=32000000), luu)}
	la("đổi giá", (v["thu_mua"]["xong"], v["ke_toan"]["xong"], v["ke_toan"]["mo_lai"]), (1, 0, 1))
	# Khách đổi cỡ: Thu mua mở lại, Kế toán giữ.
	mon = [dict(don["mon"][0], ty_le=0.25), don["mon"][1]]
	v = {x["bp"]: x for x in t.viec_bo_phan(dict(don, mon=mon), luu)}
	la("đổi cỡ", (v["thu_mua"]["xong"], v["thu_mua"]["mo_lai"], v["ke_toan"]["xong"]), (0, 1, 1))
	# Ghi chú bếp, số croissant đổi: không mở lại ai trừ Bếp.
	mon = [don["mon"][0], dict(don["mon"][1], sl=120.0)]
	v = {x["bp"]: x for x in t.viec_bo_phan(dict(don, mon=mon, ghi_chu_bep="giao sớm", ban_so=2), luu)}
	la("đổi món có mã", (v["thu_mua"]["xong"], v["ke_toan"]["xong"], v["bep"]["xong"], v["bep"]["mo_lai"]), (1, 1, 0, 1))
	# Phiếu thu chờ ghi sổ là việc kế toán dù đã kiểm.
	v = {x["bp"]: x for x in t.viec_bo_phan(dict(don, cho_ghi_so=2), luu)}
	la("phiếu chờ ghi sổ", (v["ke_toan"]["xong"], v["ke_toan"]["tt"]), (0, "2 phiếu thu chờ ghi sổ"))
	try:
		t.bam_xong({}, don, "khong_co", "x", "y")
		dung("nút lạ phải lỗi", False)
	except ValueError:
		dung("nút lạ phải lỗi", True)


@ca("v1019 Marketing: có in thì cần giao brief; brief đang làm vàng; duyệt là xong; đổi nội dung in sau khi giao thì mở lại")
def _mkt():
	don = _don(co_in=1, noi_dung_in="Logo giả")
	m = lambda d, luu, b: [x for x in t.viec_bo_phan(d, luu, b) if x["bp"] == "mkt"][0]
	la("chưa brief", (m(don, {}, {})["nut"], m(don, {}, {})["xong"]), (["giao_brief"], 0))
	luu = t.gan_dau_brief({}, don, "mkt@x.invalid", "2026-12-24 20:00")
	x = m(don, luu, {"ma": "BRF-1", "trang_thai": "Đang làm"})
	la("đang làm", (x.get("dang"), x["xong"], x["nut"]), (1, 0, ["mo_brief"]))
	la("đã duyệt", m(don, luu, {"ma": "BRF-1", "trang_thai": "Đã duyệt"})["xong"], 1)
	x = m(dict(don, noi_dung_in="Logo giả, thêm thiệp"), luu, {"ma": "BRF-1", "trang_thai": "Đang làm"})
	la("đổi nội dung in khi brief đang làm: sửa brief", (x["xong"], x["mo_lai"], x["nut"]), (0, 1, ["mo_brief", "da_sua_brief"]))
	# Codex #1002 vòng 3: brief ghi tổng số bánh; đổi số lượng sau khi đã duyệt thì giao brief mới.
	mon2 = [dict(m, sl=float(m.get("sl") or 0) * 2) for m in don["mon"]]
	x = m(dict(don, mon=mon2), luu, {"ma": "BRF-1", "trang_thai": "Đã duyệt"})
	la("đổi số lượng sau khi đã duyệt: giao brief mới", (x["xong"], x["mo_lai"], x["nut"]), (0, 1, ["giao_brief", "mo_brief"]))
	# Codex #1002: brief đã duyệt không sửa được, khách đổi nội dung in thì giao brief mới thay.
	x = m(dict(don, noi_dung_in="Logo giả, thêm thiệp"), luu, {"ma": "BRF-1", "trang_thai": "Đã duyệt"})
	la("đổi nội dung in sau khi đã duyệt: giao brief mới", (x["xong"], x["mo_lai"], x["nut"]), (0, 1, ["giao_brief", "mo_brief"]))
	la("brief huỷ thì giao lại", m(don, luu, {"ma": "BRF-1", "trang_thai": "Đã huỷ"})["nut"], ["giao_brief"])


@ca("v1019 tiền của đơn: đã ghi sổ, chờ kế toán, còn phải thu; chặn thu vượt; chọn phiếu đang chờ còn chứa được, không thì lập mới")
def _tien():
	td = t.tien_don(30000000, [{"so_tien": 15000000, "da_thu": 10000000}, {"so_tien": 5000000, "da_thu": 0, "huy": True}],
		[{"so_tien": 10000000, "docstatus": 1}, {"so_tien": 3000000, "docstatus": 0}])
	la("tổng", td, {"gia_tri": 30000000.0, "da_ghi_so": 10000000, "cho_ghi_so": 3000000, "con": 17000000})
	la("được", t.xet_ghi_tien(17000000, td), (True, ""))
	dung("vượt bị chặn", not t.xet_ghi_tien(17000002, td)[0] and "17.000.000" in t.xet_ghi_tien(17000002, td)[1])
	dung("0 bị chặn", not t.xet_ghi_tien(0, td)[0])
	dung("đơn chưa có giá bị chặn", not t.xet_ghi_tien(1000, t.tien_don(0, [], []))[0])
	ph = [{"ma": "P1", "so_tien": 15000000, "da_thu": 10000000}, {"ma": "P2", "so_tien": 9000000, "da_thu": 0, "xong": 1},
		{"ma": "P3", "so_tien": 8000000, "da_thu": 0}]
	la("chọn", [t.chon_phieu_cho(x, ph, {"P1": 3000000}) for x in (2000001, 2000002, 8000000, 9000000)], ["P1", "P3", "P3", ""])


@ca("v1019 ghi sổ phiếu nạp gắn phiếu thanh toán: cộng tiền, đủ thì Đã thu, huỷ trừ lại đối xứng")
def _ghi_huy():
	from vagabond import sao_ke_duyet as skd

	la("ghi một phần", skd.da_thu_sau_ghi(0, 4000000, 10000000, "Cho thu", "Cho thu", "Da thu"), (4000000.0, "Cho thu"))
	la("ghi đủ", skd.da_thu_sau_ghi(4000000, 6000000, 10000000, "Cho thu", "Cho thu", "Da thu"), (10000000.0, "Da thu"))
	la("thiếu 2 đồng vẫn chờ, lệch 1 đồng là đủ", [skd.da_thu_sau_ghi(0, x, 10000000, "Cho thu", "Cho thu", "Da thu")[1] for x in (9999998, 9999999)],
		["Cho thu", "Da thu"])
	la("huỷ lại", skd.da_thu_sau_huy(10000000, 6000000, 10000000, "Da thu", "Cho thu", "Da thu"), (4000000.0, "Cho thu"))
	la("phiếu huỷ giữ huỷ", skd.da_thu_sau_ghi(0, 1, 10, "Huy", "Cho thu", "Da thu"), (1.0, "Huy"))


@ca("v1019 nối đủ: ô đổi tên giữ slug, Việc cần làm có loại đơn event, hàm mới ở cửa ngõ, móc ghi sổ phiếu nạp, trạng thái có dấu thu tiền được")
def _noi():
	from vagabond import duong_app, thu_hop_dong, viec_can_lam

	la("slug", {k: g for k, _t, g in duong_app.MAN}.get("EVT"), "don-event")
	dung("loại Việc cần làm", "don_event" in [x[0] for x in viec_can_lam.LOAI_PHIEU] and "don_event" in viec_can_lam.MA_TRAN
		and "don_event" in viec_can_lam.VIEC_KHONG_CAN_BAN_HANG)
	dung("trạng thái có dấu thu được", "Đang thực hiện" in thu_hop_dong.TT_HD_THU_DUOC and "Dang thuc hien" in thu_hop_dong.TT_HD_THU_DUOC)
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	hk = open(os.path.join(goc, "hooks.py"), encoding="utf-8").read()
	dung("móc on_submit", '"vagabond.sao_ke_duyet.khi_ghi_so_phieu_nap"' in hk)


@ca("v1019 màn app: làm từ món có sẵn (tên theo cỡ, gửi bánh gốc, cỡ, hộp), nút bộ phận đúng người, khối thanh toán, Ghi khách đã trả gắn đơn, xuất điền sẵn")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "don_event_1019.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:400], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("chọn bánh gốc", k.get("goc"), {"ten": "Bûche giả cỡ 1/3", "dvt": "cái", "tinh": True})
	la("đổi cỡ: tên máy đổi theo, tên Sales gõ thì giữ", k.get("co"), ["Bûche giả cỡ 1/4", "Bûche công ty giả"])
	la("gửi máy chủ", k.get("gui"), [["", "BANH-GOC", 0.25, "HOP-GIA"], ["BANH-GIA-1", None, None, None]])
	la("có in mà chưa ghi nội dung thì chặn", k.get("in"), True)
	la("nút bộ phận chỉ người bộ phận đó thấy, bấm gửi đúng bản", k.get("bp"),
		{"du_hang": True, "da_kiem": False, "goi": {"ten": "HDBH-2026-0001", "nut": "du_hang", "ban_so": 3}})
	la("khối thanh toán", k.get("tien"), {"con": True, "de_nghi": True, "ghi_tra": True, "ghi_so": False})
	la("Ghi khách đã trả: khách khoá, không có TK Giám đốc, gửi mã đơn", k.get("nap"),
		{"tieu_de": True, "gd": False, "don_event": "HDBH-2026-0001", "so_tien": 17000000})
	la("khối nguyên liệu dài thì thu gọn: món thiếu lên đầu, không mất dòng nào (Codex #1012)", k.get("gon"),
		{"hien": ["NLGIA28.", "NLGIA29.", "NLGIA0."], "tat_ca": 30, "dem": True, "nut": True, "it": True})
	la("giao brief mang bản đơn lúc mở form", k.get("brief"), "ev:HDBH-2026-0001@3")
	la("xuất cho event điền sẵn theo kho", k.get("xuat"), [["BOT-GIA", 2000, 1500], ["HOP-GIA", 12, 0]])
