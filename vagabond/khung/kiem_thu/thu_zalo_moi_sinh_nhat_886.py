# -*- coding: utf-8 -*-
"""v886 (anh Việt 17/12/2026): tin Zalo "Mời khách thêm ngày sinh".

Khách chưa có ngày sinh thì không bao giờ nhận tin chúc mừng sinh nhật kèm voucher.
Kịch bản này mời họ vào trang thành viên thêm ngày sinh. Luật anh chốt:
  - chỉ khách đã đồng ý nhận tin Zalo, chưa có ngày sinh, ngoài Danh sách không quảng cáo;
  - mỗi khách tối đa một tin trong 180 ngày, có trần số tin mỗi ngày;
  - ngay trước khi gửi xem lại, khách đã thêm ngày sinh thì bỏ qua;
  - xem trước số khách sẽ nhận; mặc định tắt.

Mỗi ca chốt một đường lỗi có thật:
  - xếp hàng nghìn dòng chờ một lần: dòng quá 48 giờ bị bỏ, khách mất lượt;
  - khách thêm ngày sinh giữa lúc quét và lúc gửi vẫn nhận lời mời;
  - khách rút đồng ý hay vào Danh sách không quảng cáo vẫn nhận tin (tin chăm sóc
    như báo điểm không xét đồng ý, kịch bản này phải xét);
  - số xem trước đếm theo điều kiện khác với điều kiện quét;
  - ô không gửi lại gõ 0 bị hiểu thành 180 (luật "is None", không "or mặc định").
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _gop  # noqa: E402

D8 = dt.date
fr = zk.frappe

# Bộ tham số dự kiến của mẫu mời thêm ngày sinh (Marketing đăng ký sau PR này).
TS_MOI = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "ma_khach")]


# ------------------------------------------------------------ phần thuần

@ca("v886 kịch bản: tin chăm sóc không voucher, không tính trần tuần, 180 ngày, quét theo ngày, có xem trước, xếp sau cùng")
def _kich_ban():
	kb = zk.kich_ban("moi_sinh_nhat")
	la("tin chăm sóc", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"]), (0, "", 0, 0))
	la("không gửi lại 180 ngày", kb["nhac_lai"], 180)
	la("chưa gắn mẫu (dòng mới luôn tắt)", kb["mau"], "")
	la("quét theo ngày", zk.QUET_THEO_NGAY.get("moi_sinh_nhat"), "quet_moi_sinh_nhat")
	dung("có xem trước", kb.get("xem_truoc"))
	dung("chỉ kịch bản này có xem trước", [k["ma"] for k in zk.KICH_BAN if k.get("xem_truoc")] == ["moi_sinh_nhat"])
	la("xếp sau cùng (ưu tiên thấp nhất)", zk.KICH_BAN[-1]["ma"], "moi_sinh_nhat")
	dung("ô số ngày gửi không hiện (không dùng)", not kb.get("nhan_ngay"))
	dung("ô không gửi lại có nhãn", "KHÔNG GỬI LẠI" in kb["nhan_nhac"])
	dung("giải thích nói Danh sách không quảng cáo và xem lại trước khi gửi",
		"không quảng cáo" in kb["giai_thich"] and "đã thêm ngày sinh thì bỏ qua" in kb["giai_thich"])


@ca("v886 ô không gửi lại: trống, chữ, số âm về 180; gõ 0 là 0, không bị đổi thành 180")
def _nhac_lai():
	for v in ("", None, "abc", "-3"):
		la("về 180: %r" % (v,), zk.nhac_lai_moi_sn(v), 180)
	la("gõ 0", zk.nhac_lai_moi_sn("0"), 0)
	la("gõ 90", zk.nhac_lai_moi_sn(90), 90)


@ca("v886 câu xem trước: trừ khách đã mời, tính số ngày gửi hết theo trần, trần 0 nói rõ, số liệu hỏng không làm vỡ")
def _xem_truoc():
	r = zk.cau_xem_truoc_moi_sn({"du": 2450, "da_moi": 450, "dang_cho": 12}, 300, 180)
	la("sẽ nhận", r["se_nhan"], 2000)
	la("số ngày gửi hết (làm tròn lên)", r["so_ngay"], 7)
	dung("câu đủ điều kiện", "2.450 khách đã đồng ý nhận tin Zalo mà chưa có ngày sinh" in r["dong"][0])
	dung("câu đã mời", "450 khách đã nhận lời mời trong 180 ngày qua" in r["dong"][1])
	dung("câu trần", any("trần 300 tin mỗi ngày, gửi hết trong khoảng 7 ngày" in d for d in r["dong"]))
	dung("câu đang chờ", any("Đang chờ gửi: 12 tin" in d for d in r["dong"]))
	r = zk.cau_xem_truoc_moi_sn({"du": 10, "da_moi": 0}, "0", 180)
	la("trần 0: không có số ngày", (r["se_nhan"], r["so_ngay"]), (10, 0))
	dung("trần 0 nói rõ", any("Trần số tin mỗi ngày đang là 0" in d for d in r["dong"]))
	r = zk.cau_xem_truoc_moi_sn({"du": 5, "da_moi": 9}, 300, 180)
	la("đã mời không vượt đủ điều kiện", r["se_nhan"], 0)
	r = zk.cau_xem_truoc_moi_sn(None, "", 180)
	la("số hỏng về 0, trần trống về 300", (r["se_nhan"], r["so_ngay"]), (0, 0))
	for d in zk.cau_xem_truoc_moi_sn({"du": 3}, 300, 180)["dong"]:
		dung("không em dash: " + d, "\u2014" not in d and "\u2013" not in d)


@ca("v886 câu hỏi khi bật: nói khách cũ, chưa có ngày sinh, trần ngày, nhắc Xem trước; không nói theo đơn")
def _cau_bat():
	cau = zk.cau_bat_kich_ban(zk.kich_ban("moi_sinh_nhat"), {"ma": "moi_sinh_nhat", "tran_ngay": 1000})
	dung("khách cũ", "kể cả khách cũ" in cau)
	dung("chưa có ngày sinh", "chưa có ngày sinh" in cau)
	dung("trần ngày", "tối đa 1.000 tin mỗi ngày" in cau)
	dung("nhắc Xem trước", "Xem trước" in cau)
	dung("không nói theo đơn", "mỗi đơn" not in cau)


# ------------------------------------------------------------ phần chạm hệ

def _quet(cau_hinh, dang_cho, tra_sql, hom_nay=D8(2026, 12, 17)):
	ghi, sql = [], []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return list(tra_sql)

	with um.patch.object(zk, "_cau_hinh", lambda ma: dict(cau_hinh, ma=ma)), \
			um.patch.object(fr.db, "count", lambda *a, **k: dang_cho, create=True), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_la_khach_gop", _gop), \
			um.patch.object(zk, "_ghi_cho", lambda ma, khoa, kh, **k: ghi.append((ma, khoa, kh)) or True):
		n = zk.quet_moi_sinh_nhat(hom_nay)
	return n, ghi, sql


@ca("v886 quét: tắt thì không đọc gì; chỉ xếp đủ chỗ còn lại của trần ngày; đúng điều kiện khách; khoá theo khách và ngày")
def _quet_tran():
	uv = [("K%03d" % i,) for i in range(70)]
	n, ghi, sql = _quet({"bat": 0}, 0, uv)
	la("tắt thì không làm gì", (n, ghi, sql), (0, [], []))
	c = {"bat": 1, "nhac_lai_ngay": 180, "tran_ngay": 300}
	n, ghi, sql = _quet(c, 300, uv)
	la("đủ dòng chờ cho trần thì không đọc khách", (n, sql), (0, []))
	n, ghi, sql = _quet(c, 280, uv + [("Khách lẻ Online",), ("",)])
	la("chỉ xếp 20 chỗ còn lại", n, 20)
	la("khoá theo khách và ngày", ghi[0], ("moi_sinh_nhat", "moi_sinh_nhat:K000:2026-12-17", "K000"))
	q, ts = sql[0]
	la("tham số câu đọc: 180 ngày, bỏ dòng quá hạn chờ, đọc dư", ts, (D8(2026, 6, 20), zk.TT_BO, zk.LY_DO_QUA_HAN, 70))
	dung("chưa có ngày sinh", "c.vgb_sinh_nhat is null" in q)
	dung("đã đồng ý Zalo", "h.dy_zalo, '') = 'Đồng ý'" in q)
	dung("loại Danh sách không quảng cáo", "khong_quang_cao, 0) = 0" in q)
	dung("loại khách gộp", "la_gop, 0) = 0" in q)
	dung("loại khách không có số", "ifnull(h.sdt, '') != '' or ifnull(c.mobile_no, '') != ''" in q)
	dung("not in an toàn với giá trị rỗng", "t.khach is not null" in q)
	dung("chặn khách đã mời trong khoảng", "not c.name in (select t.khach" in q and "kich_ban = 'moi_sinh_nhat'" in q)
	dung("khách mua gần nhất trước", "order by h.lan_cuoi desc" in q)
	n, ghi, sql = _quet({"bat": 1, "nhac_lai_ngay": "", "tran_ngay": ""}, 0, [("KA",), ("Khách lẻ Online",), ("KB",)])
	la("trống: 180 ngày, trần 300", (sql[0][1][0], sql[0][1][3]), (D8(2026, 6, 20), 350))
	la("bỏ khách gộp", [g[2] for g in ghi], ["KA", "KB"])
	n, ghi, sql = _quet({"bat": 1, "nhac_lai_ngay": "0", "tran_ngay": 300}, 0, [("KA",)])
	la("gõ 0 thì không chặn theo ngày (mốc là hôm nay)", sql[0][1][0], D8(2026, 12, 17))


@ca("v886 xem trước dùng ĐÚNG điều kiện quét (một nguồn TU_MOI_SN, DA_MOI_SN), đếm theo cài đặt đã lưu, không gửi gì")
def _xem_truoc_he():
	sql = []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return [[120]] if " and c.name in" in q else [[1000]]

	with um.patch.object(zk, "_quyen", lambda *a, **k: None), \
			um.patch.object(zk, "_dam_bao", lambda: None), \
			um.patch.object(zk, "_bay_gio", lambda: dt.datetime(2026, 12, 17, 9, 0)), \
			um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 0, "nhac_lai_ngay": 180, "tran_ngay": 200}), \
			um.patch.object(fr.db, "count", lambda *a, **k: 0, create=True), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_gui_mau", lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được gửi"))):
		r = zk.xem_truoc_kich_ban("moi_sinh_nhat")
	la("sẽ nhận", r["se_nhan"], 880)
	la("số ngày gửi hết với trần 200", r["so_ngay"], 5)
	la("tên và trạng thái", (r["ten"], r["bat"]), ("Mời khách thêm ngày sinh", 0))
	dung("đếm đủ điều kiện bằng đúng điều kiện quét", sql[0][0] == "select count(*)" + zk.TU_MOI_SN)
	dung("đếm đã mời bằng đúng điều kiện chặn", sql[1][0] == "select count(*)" + zk.TU_MOI_SN + " and" + zk.DA_MOI_SN)
	la("tham số chặn", sql[1][1], (D8(2026, 6, 20), zk.TT_BO, zk.LY_DO_QUA_HAN))
	try:
		with um.patch.object(zk, "_quyen", lambda *a, **k: None):
			zk.xem_truoc_kich_ban("bao_diem")
		dung("kịch bản không có xem trước phải báo lỗi", False)
	except Exception as e:
		dung("kịch bản khác báo câu dễ hiểu", "chưa có phần xem trước" in str(e))


def _hs(sinh_nhat=None, dong_y=True, kqc=0, ten="Lan Anh"):
	return {"ten": ten, "sdt84": "84900000001", "dong_y": dong_y and not kqc, "kqc": kqc, "diem": 25400, "hang": "EXPLORER",
		"sinh_nhat": sinh_nhat}


@ca("v886 gửi: xem lại hồ sơ ngay trước khi gửi; đã thêm ngày sinh, rút đồng ý, vào Danh sách không quảng cáo thì bỏ; không voucher")
def _gui():
	c = _cau("moi_sinh_nhat", ma_mau="700886", mau_tham_so=json.dumps(TS_MOI), ctkm="")
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="moi_sinh_nhat:K%d:2026-12-17" % i, trang_thai="Chờ gửi") for i in range(1, 5)]
	m = Moi(c, rows, {"K1": _hs(), "K2": _hs(sinh_nhat=D8(1992, 3, 8)), "K3": _hs(dong_y=False), "K4": _hs(kqc=1)}, [])
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["moi_sinh_nhat:K1:2026-12-17"])
	la("tham số", m.goi[0][2], {"ten_khach": "Lan Anh", "ma_khach": "K1"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua", "T4": "Bỏ qua"})
	ly = {n: v.get("loi") for d, n, v in m.sv if d == zk.DT_TIN and v.get("trang_thai") == "Bỏ qua"}
	dung("lý do đã thêm ngày sinh", "đã thêm ngày sinh" in ly["T2"])
	dung("lý do rút đồng ý", "không còn đồng ý" in ly["T3"])
	dung("lý do không quảng cáo", "không quảng cáo" in ly["T4"])
	la("không phát voucher", m.voucher_moi(), [])
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS_MOI)
	la("gửi thử đủ tham số", thieu, [])


@ca("v886 màn: thẻ có nút Xem trước chỉ khi máy chủ bật cờ; bấm thì gọi đúng hàm, tấm hiện số khách và đúng các câu máy chủ soạn")
def _man():
	import os
	import subprocess
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	js = r"""
const fs = require('fs'); const vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
function cat(a, b) { const i = src.indexOf(a); const j = src.indexOf(b, i); return src.slice(i, j); }
let goi = [], tam = '';
const ctx = { money: (v) => String(v), h: (s) => String(s == null ? '' : s), busy() {}, toast() {}, errMsg: (e) => String(e),
  crmTag: (t) => '<i>' + t + '</i>', crmCongTac: () => '', CRM_ZL_IC: {},
  api: async (m, a) => { goi.push([m, a]); return JSON.parse(process.argv[3]); },
  crmMoSheet: (html) => { tam = html; return {}; } };
vm.createContext(ctx);
vm.runInContext(cat('function crmZlTrangThai(', '\nfunction crmZlSo(') + cat('function crmZlSo(', '\n/* Một dòng hạn mức') +
  cat('function crmZlNhom(', '\nvar crmZlLoc') + cat('/* v886: Xem trước số khách', '\nfunction crmZlSheetThu(') +
  '\nthis.the = crmZlThe; this.xt = crmZlXemTruoc;', ctx);
const k = JSON.parse(process.argv[2]);
const ra = { co: ctx.the(k, 1).indexOf('data-crmzlxt=') >= 0, khong: ctx.the(Object.assign({}, k, { xem_truoc: 0 }), 1).indexOf('data-crmzlxt=') >= 0 };
ctx.xt(k.ma).then(() => { ra.goi = goi; ra.tam = tam; process.stdout.write(JSON.stringify(ra)); });
"""
	k = {"ma": "moi_sinh_nhat", "ten": "Mời khách thêm ngày sinh", "bat": 0, "km": 0, "san_sang": 0, "xem_truoc": 1, "giai_thich": "x",
		"mau_trang_thai": "Chưa kiểm", "dem": {}}
	tra = dict(zk.cau_xem_truoc_moi_sn({"du": 1000, "da_moi": 120}, 200, 180), ten="Mời khách thêm ngày sinh", bat=0)
	r = subprocess.run(["node", "-e", js, os.path.join(goc, "public", "js", "bep", "58-crm.js"), json.dumps(k), json.dumps(tra)],
		capture_output=True, text=True, timeout=30)
	try:
		ra = json.loads(r.stdout)
	except ValueError:
		dung("chạy được trong node: " + r.stderr[-400:], False)
		return
	dung("có nút Xem trước khi máy chủ bật cờ", ra["co"])
	dung("không có nút khi không bật cờ", not ra["khong"])
	la("gọi đúng hàm và mã", ra["goi"], [["vagabond.zalo_kich_ban.xem_truoc_kich_ban", {"ma": "moi_sinh_nhat"}]])
	dung("tấm hiện số khách sẽ nhận", ">880</b>" in ra["tam"] and "khách sẽ nhận tin" in ra["tam"])
	dung("tấm hiện đủ câu máy chủ soạn", all(d in ra["tam"] for d in tra["dong"]))
	dung("tấm nói kịch bản đang tắt", "Kịch bản đang tắt" in ra["tam"])
