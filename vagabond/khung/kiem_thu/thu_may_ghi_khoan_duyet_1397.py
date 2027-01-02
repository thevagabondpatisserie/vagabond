# -*- coding: utf-8 -*-
"""v1397 (anh Việt chọn 02/01/2027 "Chỉ khoản anh đã duyệt chi"): lượt 07:50 tự ghi sổ hồ sơ, lô chi giám đốc đã
duyệt khi sao kê về. Ca thuần; Nợ/Có trên ERPNext thật ở kiem_that/thu_may_ghi_khoan_duyet_1397. Dữ liệu giả."""

import importlib
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import may_ghi_khoan_duyet as M  # noqa: E402
from vagabond import tu_ghi_nhan_app as tg  # noqa: E402

A, B, C = ("APP-270101-00000%d" % i for i in (1, 2, 3))


@ca("v1397 chỉ hồ sơ có chữ ký giám đốc, chưa từng bị huỷ bút toán; tiền ra từ 01/01/2027")
def _():
	la("lọc", M.duoc_xet([{"name": A, "gd_boi": "gd@example.com"}, {"name": B, "gd_boi": ""}, {"name": "X", "gd_boi": None},
		{"name": C, "gd_boi": "gd@example.com"}], {C}), [A])
	la("mốc", [M.du_moc(x) for x in ("2026-12-31", "2027-01-01", "2027-01-01 23:59:00", None, "", "2027")], [False, True, True, False, False, False])


@ca("v1397 cùng một lý do chỉ lên dòng thời gian một lần, kể cả khi bản lưu bọc thẻ HTML; lý do khác thì ghi")
def _():
	cau = "Chưa tự ghi nhận đã thanh toán ở lượt buổi sáng: Kỳ đã <b>khoá</b> & chờ"
	la("so", [tg.vet_con_moi(cau, x) for x in ([], None, ["<div>Chưa tự ghi nhận đã thanh toán ở lượt buổi sáng: Kỳ đã khoá &amp; chờ</div>"],
		["Chưa tự ghi nhận đã thanh toán khi duyệt: Kỳ đã khoá & chờ"])], [True, True, False, True])


@ca("v1397 lượt chạy: khoản hỏng lùi riêng, khoản sau vẫn ghi; lô chỉ nhận mã đã ký; không có khoản nào thì không đọc lô")
def _():
	nhat, lo = [], []

	def mot(ten, phieu):
		nhat.append((ten, phieu))
		if ten == A:
			raise RuntimeError("khoá chết")
		return 1

	with patch.object(M, "_ho_so", lambda t=None: [A, B]), patch.object(M, "_phieu", lambda t=None: [C]), patch.object(M, "_mot", mot), \
			patch.object(M, "_lo", lambda t=None: ["LO-1", "LO-2"]), patch.object(M, "_mot_lo", lambda ma, d: lo.append((ma, d)) or 2), \
			patch.object(fr.db, "commit", lambda: nhat.append("lưu"), create=True), patch.object(fr.db, "rollback", lambda **k: nhat.append("lùi"), create=True), \
			patch.object(fr, "get_traceback", lambda: "", create=True), patch.object(fr, "log_error", lambda *a, **k: None, create=True):
		la("kết quả", M.chay(), {"rieng": 2, "lo": 4})
		la("thứ tự", nhat, [(A, False), "lùi", (B, False), "lưu", (C, True), "lưu", "lưu", "lưu"])
		la("lô nhận đúng mã", lo, [("LO-1", {A, B, C}), ("LO-2", {A, B, C})])
		with patch.object(M, "_ho_so", lambda t=None: []), patch.object(M, "_phieu", lambda t=None: []), patch.object(M, "_lo", lambda t=None: 1 / 0):
			la("trống", M.chay(), {"rieng": 0, "lo": 0})


@ca("v1397 lịch 07:50 mỗi ngày: sau lượt nối sao kê 07:40, trước tin sáng của Kế toán; không mở cửa cho người gọi từ ngoài")
def _():
	h = importlib.import_module("vagabond.hooks").scheduler_events["cron"]
	dung("có lịch", "vagabond.may_ghi_khoan_duyet.chay" in h.get("50 7 * * *", []))
	dung("nối sao kê chạy trước", "vagabond.duyet_chi.noi_sao_ke_con_thieu" in h.get("40 7 * * *", []))
	dung("không whitelist", not getattr(M.chay, "whitelisted", False) and "whitelist" not in open(M.__file__, encoding="utf-8").read())


@ca("v1397 đầu màn Việc cần làm (node): thẻ Financier Kiểm Kế chỉ hiện với người có việc Kế toán, kể cả khi đang lọc; có hình thật trong kho tệp")
def _():
	import os
	import subprocess

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	ma = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	dau = ma.index("function vclFinancier(")
	than = ma[dau:ma.index("\n}\n", dau) + 3]
	js = "var APPVER='1';" + than + (
		"var co=[[{k:'kt_sao_ke'}],[{k:'nhap_kho'},{k:'kt_hoa_don'}],[{k:'nhap_kho'}],[],null].map(function(c){return vclFinancier({chip_loai:c})});"
		"console.log(JSON.stringify(co.map(function(x){return x?1:0}))+(vclFinancier(null)===''?'ok':'')+co[0])")
	ra = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60).stdout
	dung("hiện đúng người", ra.startswith("[1,1,0,0,0]ok"))
	dung("tên và hình", "Financier Kiểm Kế" in ra and "/assets/vagabond/images/nhan_vien_ao/financier.webp" in ra)
	dung("hình có thật", os.path.getsize(os.path.join(goc, "public/images/nhan_vien_ao/financier.webp")) > 1000)
	dung("màn gọi thẻ", "body += vclFinancier(kq);" in ma)
