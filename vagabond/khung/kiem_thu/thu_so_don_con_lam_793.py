"""#793 Bán hàng trực tiếp: màn Quản lý đơn hàng đặt trước tách số còn phải làm khỏi tổng của kỳ.

Trước đây đầu màn đếm mọi đơn chưa huỷ là "đơn cần làm": 24 đơn trong ngày gồm 16 đã
giao vẫn ghi "24 đơn cần làm", khung Cần chuẩn bị và tiền Cần thu khi giao cũng cộng
cả đơn đã giao. Đơn cần xử lý (tạm dừng vì lỗi) vẫn giữ bánh nên vẫn tính.

Mã của màn chạy thật trong node: ba ca đầu chạy từng hàm, ca cuối nạp cả màn (hanh_vi/so_don_con_lam_793.js). Dữ liệu giả.
"""

import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu import loc_gon_ma, thu_so_don_745 as g  # noqa: E402

GOC_JS = os.path.join(os.path.dirname(__file__), "..", "..", "public", "js", "bep")


def _node(ma):
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy: " + r.stderr[-300:], r.returncode, 0)
	return json.loads(r.stdout or "{}")


def _js(tep, *ten):
	src = open(os.path.join(GOC_JS, tep), encoding="utf-8").read()
	return "\n".join(g._ham_js(src, x) for x in ten)


def _bien(tep, ten):
	src = open(os.path.join(GOC_JS, tep), encoding="utf-8").read()
	a = src.index("\nvar " + ten + " = ") + 1
	return src[a:src.index(";\n", a) + 2]


NEN = """
var sdd = { tim: '', tt: '', ngay: 'hom_nay', diem: '', nguon: '', tu: '', len: '' };
function h(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function money(n) { return String(Math.round(Number(n) || 0)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); }
"""


def _ma(than):
	return (NEN + loc_gon_ma.ma() + _bien("63-don-dat-truoc.js", "SDD_LOC") + _bien("63-don-dat-truoc.js", "SDD_CO") + _bien("63-don-dat-truoc.js", "SDD_MAU").replace("\n};\n", "\n};\n") + "\nvar SDD_CHUA_RO = '_chua_ro';\n"
		+ _js("63-don-dat-truoc.js", "sddCoLoc", "sddConLam", "sddPhamVi", "sddXemGap", "sddKhoangNgay", "sddTenDiem", "sddDemCai", "sddTongMon", "sddTongThu",
			"sddTomTat", "sddDongDoi", "sddNutCo", "sddCoDs", "sddCoChon", "sddCoKhoa", "sddChipCo", "coNut", "sddMonDong", "sddBangMon", "sddXemMon", "sddMaTran", "sddLaMa", "sddCacMa", "sddNhieuMa", "sddVeXa", "sddVeDs", "sddRieng", "sddThieuDiem", "sddThieuDiaChi", "sddTrongO", "sddDemO", "sddViecTra", "sddViecPhu", "sddHaiNut", "sddGoiY", "sddNhanTt") + _js("15-khuon-danh-sach.js", "dsDemTheo") + _js("12-van-don.js", "vdSoLuong", "vdSl") + _js("00-nen.js", "anhMon") + """
var kq = { cac_diem: [{ ma: 'TCV', ten: '9TCV' }], nguon: [{ k: 'chat', ten: 'Chat' }],
  nhom: [{ k: 'xu', ten: 'Cần xử lý' }, { k: 'tra', ten: 'Chờ trả tiền' }, { k: 'gan', ten: 'Cần phân công' }, { k: 'xong', ten: 'Đã giao' }, { k: 'huy', ten: 'Đã huỷ' }] };
var SDD_MAN_RIENG = {}, bang = '';
function sddSheet(x) { bang = x; }
var rows = [];
for (var i = 0; i < 16; i++) rows.push({ khoa: 'g' + i, nhom: 'xong', thu: 100000, mon: [{ ma: 'BANH-A', ten: 'Bánh A', sl: 1 }] });
var tt8 = ['gan', 'gan', 'lay', 'dang', 'gan', 'xu', 'xu', 'tra'];
tt8.forEach(function (t, i) { rows.push({ khoa: 'c' + i, nhom: t, thu: 50000, mon: [{ ma: 'BANH-B', ten: 'Bánh B', sl: 2 }] }); });
""" + than)


@ca("#793 24 đơn gồm 16 đã giao, 8 chờ: ghi 8 đơn còn phải làm, tổng kỳ 24 đơn có 16 đã giao; chuẩn bị và tiền thu chỉ tính 8 đơn")
def _tach_tong():
	kq = _node(_ma("""
sddXemMon(rows);
var a = sddTomTat(rows, kq, 0), b = bang;
process.stdout.write(JSON.stringify({ a: a, b: b, con: sddConLam(rows).length }));
"""))
	a, b = kq["a"], kq["b"]
	dung("không còn ghi 24 đơn cần làm", "24 đơn cần làm" not in a and "cần làm" not in a)
	dung("8 đơn còn phải làm", "8 đơn còn phải làm" in a and "16 bánh" in a)
	dung("tổng của kỳ nói rõ phạm vi", "trong 24 đơn hôm nay, mọi điểm" in a)
	dung("tiền cần thu chỉ đơn chưa giao", "400.000đ</b>" in a and "Còn thu" in a)
	dung("chuẩn bị chỉ đơn chưa giao, cả đơn cần xử lý", bool(re.search(r"Bánh B</div><b[^>]*>16 cái</b>", b)) and "Bánh A" not in b)
	la("đơn cần xử lý (tạm dừng) vẫn tính còn phải làm", kq["con"], 8)


@ca("#793 hết việc trong kỳ: 0 đơn còn phải làm, không có khung chuẩn bị, tổng kỳ vẫn đủ số đã giao và đã huỷ")
def _het_viec():
	kq = _node(_ma("""
var r2 = rows.slice(0, 16).concat([{ khoa: 'h1', nhom: 'huy', thu: 90000, mon: [{ ma: 'BANH-C', ten: 'Bánh C', sl: 1 }] }]);
sdd.diem = 'TCV'; sdd.nguon = 'chat';
process.stdout.write(JSON.stringify({ a: sddTomTat(r2, kq, 0) }));
"""))
	dung("0 đơn còn phải làm tại điểm", "0 đơn còn phải làm" in kq["a"])
	dung("tổng kỳ theo điểm và nguồn", "trong 17 đơn hôm nay, 9TCV, Chat" in kq["a"])
	dung("không có tiền cần thu", "<b style=\"color:#1d2939\">0đ</b>" in kq["a"])
	dung("không có dòng chuẩn bị", "Cần chuẩn bị" not in kq["a"])


@ca("#793 lọc không ra đơn: câu rỗng nói rõ đang lọc trong ngày, điểm, nguồn, trạng thái, chữ tìm nào")
def _rong():
	kq = _node(_ma("""
sdd.ngay = ''; sdd.tu = '2026-12-24'; sdd.diem = '_chua_ro'; sdd.nguon = 'chat'; sdd.tt = 'xu'; sdd.tim = '<x>';
process.stdout.write(JSON.stringify({ a: sddVeDs([], kq) }));
"""))
	dung("phạm vi đủ, chữ tìm được thoát", "Không có đơn nào khớp bộ lọc trong ngày 24/12, chưa rõ điểm, Chat, trạng thái Cần xử lý, tìm \"&lt;x&gt;\"" in kq["a"])


@ca("#793 Codex #823: nạp cả màn (scrSoDonDatTruoc), bấm chip ngày, điểm, nguồn, trạng thái, Xem đủ món, ô tìm; số trên DOM đúng (hanh_vi/so_don_con_lam_793.js)")
def _ca_man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "so_don_con_lam_793.js")],
		capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-800:], r.returncode, 0)
	dung("đủ 15 ca", "15 ca đạt, 0 ca hỏng" in r.stdout)
