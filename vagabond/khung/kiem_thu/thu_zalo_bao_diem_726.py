# -*- coding: utf-8 -*-
"""v726 (anh Việt 06/12/2026): tin Zalo "Báo điểm Club đang có".

Anh muốn nhắc khách dùng điểm Club đặt bánh mùa lễ. Điểm chưa có ai sắp hết hạn
(sổ điểm bắt đầu 08/2026, hạn 12 tháng), nên tin nói số điểm ĐANG CÓ, gửi khách
có từ 50.000 điểm, tin chăm sóc không voucher.

Mỗi ca chốt một đường lỗi có thật:
  - xếp cả hàng nghìn dòng chờ một lần: dòng quá 48 giờ bị bỏ, khách mất lượt;
  - dòng bị bỏ vì quá hạn chờ chặn khách tới hết khoảng không gửi lại;
  - khách đã dùng bớt điểm, hay vào Danh sách không quảng cáo, vẫn nhận tin;
  - ô ngưỡng gõ 0 hay để trống bị hiểu sai;
  - mẫu nhắc điểm sắp hết hạn (667533) đòi ma_khach mà máy không điền: Zalo
    từ chối cả tin khi tới lúc nhắc, gửi thử cũng hỏng.
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import BAY_GIO, D, Moi, _cau, _gop  # noqa: E402

D8 = dt.date
fr = zk.frappe

# Bộ tham số dự kiến của mẫu báo điểm (đăng ký với Zalo cùng PR này).
TS_BD = [{"name": n, "type": "STRING", "maxLength": m, "require": True} for n, m in (
	("ten_khach", 30), ("tong_diem", 30), ("hang", 30), ("ma_khach", 30))]
# Bộ tham số THẬT của mẫu 667533 (nhắc điểm sắp hết hạn), đọc trên site 06/12/2026.
TS_NHAC_DIEM = [{"name": n, "type": t, "maxLength": m, "require": True} for n, t, m in (
	("ten_khach", "STRING", 30), ("diem_het_han", "STRING", 30), ("ngay_het_han", "DATE", 20),
	("tong_diem", "STRING", 30), ("hang", "STRING", 30), ("ma_khach", "STRING", 30))]


# ------------------------------------------------------------ phần thuần

@ca("v726 ngưỡng điểm: trống hay chữ về 50.000; gõ 0 là mọi khách có điểm (từ 1), không phải mọi khách")
def _nguong():
	la("trống", zk.nguong_bao_diem(""), 50000)
	la("None", zk.nguong_bao_diem(None), 50000)
	la("chữ", zk.nguong_bao_diem("abc"), 50000)
	la("số âm", zk.nguong_bao_diem("-5"), 50000)
	la("gõ 0 là từ 1 điểm", zk.nguong_bao_diem("0"), 1)
	la("gõ 80000", zk.nguong_bao_diem("80000"), 80000)
	la("mặc định của kịch bản đúng mức anh chọn", zk.kich_ban("bao_diem")["so_ngay"], 50000)


@ca("v726 dòng cũ chặn gửi lại: mọi dòng đều chặn, trừ dòng bỏ vì quá hạn chờ (chưa từng tới tay Zalo)")
def _dong_chan():
	la("câu quá hạn một nguồn", zk.LY_DO_QUA_HAN, "Quá 48 giờ chưa gửi được.")
	for tt, loi in ((zk.TT_GUI, ""), (zk.TT_CHO, ""), (zk.TT_LOI, "Số này chưa dùng Zalo."),
			(zk.TT_BO, "Khách không còn đủ số điểm để báo (đã dùng bớt điểm)."), (zk.TT_BO, "Khách chưa có số điện thoại.")):
		dung("chặn: %s %s" % (tt, loi), zk.dong_chan_bao_diem(tt, loi))
	dung("không chặn: quá hạn chờ", not zk.dong_chan_bao_diem(zk.TT_BO, zk.LY_DO_QUA_HAN))
	dung("không chặn: quá hạn chờ có khoảng trắng", not zk.dong_chan_bao_diem(zk.TT_BO, " " + zk.LY_DO_QUA_HAN + " "))
	dung("Lỗi cùng câu vẫn chặn", zk.dong_chan_bao_diem(zk.TT_LOI, zk.LY_DO_QUA_HAN))


@ca("v726 chọn khách: đủ ngưỡng, nhiều điểm trước, bỏ khách gộp, đúng số chỗ còn lại (25 ứng viên, không chỉ trang đầu)")
def _chon():
	uv = [("K%02d" % i, 40000 + i * 1000) for i in range(25)]  # K10 trở đi đủ 50.000
	uv += [("Khách lẻ Online", 9000000), ("", 99999999), (None, 99999999), ("KX", "abc"), ("KY", None)]
	ds = zk.chon_bao_diem(uv, 50000, 100, _gop)
	la("đủ ngưỡng, nhiều điểm trước", ds, ["K%02d" % i for i in range(24, 9, -1)])
	la("đúng số chỗ còn lại", zk.chon_bao_diem(uv, 50000, 3, _gop), ["K24", "K23", "K22"])
	la("hết chỗ thì không ai", zk.chon_bao_diem(uv, 50000, 0, _gop), [])
	la("chỗ hỏng thì không ai", zk.chon_bao_diem(uv, 50000, "abc", _gop), [])
	la("bằng điểm thì theo tên, cố định", zk.chon_bao_diem([("KB", 60000), ("KA", 60000)], 50000, 5), ["KA", "KB"])
	la("đúng ngưỡng vẫn nhận", zk.chon_bao_diem([("KA", 50000)], 50000, 5), ["KA"])


@ca("v726 kịch bản: tin chăm sóc (không voucher, không tính trần tuần), quét theo ngày, ô số ghi rõ là điểm")
def _kich_ban():
	kb = zk.kich_ban("bao_diem")
	la("tin chăm sóc", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"]), (0, "", 0, 0))
	la("không gửi lại 180 ngày", kb["nhac_lai"], 180)
	dung("ô số nói là điểm", "ĐIỂM" in kb["nhan_ngay"])
	la("quét theo ngày", zk.QUET_THEO_NGAY.get("bao_diem"), "quet_bao_diem")
	la("dòng mới luôn tắt, chưa gắn mẫu", kb["mau"], "")


# ------------------------------------------------------------ phần chạm hệ

def _quet(cau_hinh, dang_cho, tra_sql, hom_nay=D8(2026, 12, 7)):
	ghi, sql = [], []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return list(tra_sql)

	with um.patch.object(zk, "_cau_hinh", lambda ma: dict(cau_hinh, ma=ma)), \
			um.patch.object(fr.db, "count", lambda *a, **k: dang_cho, create=True), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_la_khach_gop", _gop), \
			um.patch.object(zk, "_ghi_cho", lambda ma, khoa, kh, **k: ghi.append((ma, khoa, kh)) or True):
		n = zk.quet_bao_diem(hom_nay)
	return n, ghi, sql


@ca("v726 quét: chỉ xếp đủ chỗ còn lại của trần ngày (dòng chờ quá 48 giờ bị bỏ); tắt hay hết chỗ thì không đọc gì")
def _quet_tran():
	uv = [("K%03d" % i, 200000 - i) for i in range(70)]
	n, ghi, sql = _quet({"bat": 0}, 0, uv)
	la("tắt thì không làm gì", (n, ghi, sql), (0, [], []))
	n, ghi, sql = _quet({"bat": 1, "so_ngay": 50000, "nhac_lai_ngay": 180, "tran_ngay": 300}, 300, uv)
	la("đủ dòng chờ cho trần thì không đọc khách", (n, sql), (0, []))
	n, ghi, sql = _quet({"bat": 1, "so_ngay": 50000, "nhac_lai_ngay": 180, "tran_ngay": 300}, 280, uv)
	la("chỉ xếp 20 chỗ còn lại", n, 20)
	la("khoá theo khách và ngày", ghi[0], ("bao_diem", "bao_diem:K000:2026-12-07", "K000"))
	la("nhiều điểm trước", [g[2] for g in ghi][:3], ["K000", "K001", "K002"])
	q, ts = sql[0]
	la("tham số câu đọc", ts, (50000, D8(2026, 6, 10), zk.TT_BO, zk.LY_DO_QUA_HAN, 70))
	dung("loại Danh sách không quảng cáo", "khong_quang_cao, 0) = 0" in q)
	dung("loại khách không có số", "ifnull(h.sdt, '') != '' or ifnull(c.mobile_no, '') != ''" in q)
	dung("not in an toàn với giá trị rỗng", "t.khach is not null" in q)
	n, ghi, sql = _quet({"bat": 1, "so_ngay": "0", "nhac_lai_ngay": "", "tran_ngay": ""}, 0, [("KA", 5), ("KB", 0)])
	la("gõ 0: khách có từ 1 điểm; trống: 180 ngày, trần 300", sql[0][1][0:2] + (sql[0][1][4],), (1, D8(2026, 6, 10), 350))
	la("khách 0 điểm không nhận", [g[2] for g in ghi], ["KA"])


def _hs(diem, kqc=0, ten="Lan Anh"):
	return {"ten": ten, "sdt84": "84900000001", "dong_y": False, "kqc": kqc, "diem": diem, "hang": "EXPLORER", "sinh_nhat": None}


@ca("v726 gửi: đọc lại điểm lúc gửi; dùng bớt điểm hay vào Danh sách không quảng cáo thì bỏ; tin đi cả khách chưa đồng ý tin quảng cáo (tin chăm sóc)")
def _gui():
	c = _cau("bao_diem", ma_mau="700001", mau_tham_so=json.dumps(TS_BD), ctkm="", so_ngay=50000)
	rows = [D(name="T1", khach="K1", khoa="bao_diem:K1:2026-12-07", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", khoa="bao_diem:K2:2026-12-07", trang_thai="Chờ gửi"),
		D(name="T3", khach="K3", khoa="bao_diem:K3:2026-12-07", trang_thai="Chờ gửi")]
	m = Moi(c, rows, {"K1": _hs(1250000), "K2": _hs(40000), "K3": _hs(90000, kqc=1)}, [])
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["bao_diem:K1:2026-12-07"])
	la("tham số", m.goi[0][2], {"ten_khach": "Lan Anh", "tong_diem": "1.250.000", "hang": "EXPLORER", "ma_khach": "K1"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua"})
	ly = {n: v.get("loi") for d, n, v in m.sv if d == zk.DT_TIN and v.get("trang_thai") == "Bỏ qua"}
	dung("lý do hết điểm", "đã dùng bớt điểm" in ly["T2"])
	dung("lý do không quảng cáo", "không quảng cáo" in ly["T3"])
	la("không phát voucher", m.voucher_moi(), [])


@ca("v726 mẫu nhắc điểm sắp hết hạn 667533 đòi ma_khach: máy phải điền, không thì Zalo từ chối cả tin (-1122); gửi thử cũng đủ tham số")
def _nhac_diem_ma_khach():
	from vagabond import diem_han, diem_web
	row = D(name="T1", khach="K9", khoa="nhac_diem:K9:2027-08-15")
	kh = {"ten": "Lan Anh", "diem": 85000, "hang": "EXPLORER"}
	with um.patch.object(diem_han, "_cd", lambda: {"cach": "Cuon chieu", "han_thang": 12}), \
			um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "so_ngay": 30}), \
			um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), \
			um.patch.object(fr.db, "sql", lambda *a, **k: []), \
			um.patch.object(diem_web, "sap_het_han", lambda *a, **k: {"diem": 12000, "ngay": "2027-08-15"}):
		gt, loi = zk._gia_tri_nhac_diem(row, kh)
	la("không lỗi", loi, "")
	data, thieu = zk.du_lieu_mau(gt, TS_NHAC_DIEM)
	la("đủ tham số mẫu thật", thieu, [])
	la("mã khách", data["ma_khach"], "K9")
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS_NHAC_DIEM)
	la("gửi thử nhắc điểm đủ tham số", thieu, [])
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS_BD)
	la("gửi thử báo điểm đủ tham số", thieu, [])


@ca("v726 câu hỏi khi bật (Codex #664): kịch bản quét theo ngày không voucher nói rõ gửi cả khách cũ, không nói 'mỗi đơn từ bây giờ'")
def _cau_bat():
	theo_ma = {k["ma"]: k for k in zk.KICH_BAN}
	for ma in zk.QUET_THEO_NGAY:
		cau = zk.cau_bat_kich_ban(theo_ma[ma], {"ma": ma, "tran_ngay": 300})
		dung("%s không nói theo đơn" % ma, "mỗi đơn" not in cau)
		dung("%s có trần ngày" % ma, "tối đa 300 tin mỗi ngày" in cau)
	cau = zk.cau_bat_kich_ban(theo_ma["bao_diem"], {"ma": "bao_diem", "so_ngay": 50000, "tran_ngay": 1000})
	dung("báo điểm nói khách cũ và ngưỡng", "kể cả khách cũ" in cau and "50.000 điểm" in cau and "1.000 tin" in cau)
	dung("báo điểm ngưỡng 0 là từ 1 điểm", "từ 1 điểm" in zk.cau_bat_kich_ban(theo_ma["bao_diem"], {"so_ngay": 0}))
	dung("nhắc điểm nói khách cũ", "kể cả khách cũ" in zk.cau_bat_kich_ban(theo_ma["nhac_diem"], {"tran_ngay": 300}))
	# Tin theo đơn và tin có voucher giữ đúng câu cũ.
	dung("sau mua theo đơn", "mỗi đơn khách nhận" in zk.cau_bat_kich_ban(theo_ma["sau_mua"], {"tran_ngay": 300}))
	dung("voucher phát", "phát voucher" in zk.cau_bat_kich_ban(theo_ma["sinh_nhat"], {"tran_ngay": 300}))
	dung("mã có sẵn", "gửi mã cho khách" in zk.cau_bat_kich_ban(theo_ma["den_bu_nhe"], {"tran_ngay": 300}))


@ca("v726 màn bật kịch bản dùng đúng câu máy chủ soạn: chạy crmZlBat thật trong node, đọc chữ hộp hỏi")
def _cau_bat_man():
	import os
	import subprocess
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	js = r"""
const fs = require('fs'); const vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
const i = src.indexOf('async function crmZlBat(');
const j = src.indexOf('\nfunction crmZlMuc(', i);
let hoi = '';
const ctx = { crmZlDl: { ds: [JSON.parse(process.argv[2])] }, money: (v) => String(v),
  hoiCo: async (t, noi) => { hoi = noi; return false; }, busy() {}, toast() {}, api: async () => ({}), scrCrmZalo() {}, errMsg: (e) => String(e) };
vm.createContext(ctx);
vm.runInContext('function crmZlTim(ma) { return ((crmZlDl || {}).ds || []).filter(function (k) { return k.ma === ma; })[0] || {}; }\n' + src.slice(i, j) + '\nthis.chay = crmZlBat;', ctx);
ctx.chay(JSON.parse(process.argv[2]).ma).then(() => process.stdout.write(hoi));
"""
	def chay(k):
		r = subprocess.run(["node", "-e", js, os.path.join(goc, "public", "js", "bep", "58-crm.js"), json.dumps(k)],
			capture_output=True, text=True, timeout=30)
		return r.stdout + r.stderr
	theo_ma = {k["ma"]: k for k in zk.KICH_BAN}
	c = {"ma": "bao_diem", "so_ngay": 50000, "tran_ngay": 1000}
	k = {"ma": "bao_diem", "ten": "Báo điểm Club đang có", "bat": 0, "km": 0, "kieu": "", "tran_ngay": 1000,
		"san_sang": 1, "cau_bat": zk.cau_bat_kich_ban(theo_ma["bao_diem"], c)}
	ra = chay(k)
	dung("hộp hỏi nói khách cũ", "kể cả khách cũ" in ra)
	dung("hộp hỏi không nói theo đơn", "mỗi đơn" not in ra)
	k2 = dict(k, ma="sau_mua", cau_bat="")
	dung("thiếu câu máy chủ thì giữ câu cũ", "mỗi đơn khách nhận" in chay(k2))
