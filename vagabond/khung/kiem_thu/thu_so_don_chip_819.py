"""v819-v821 Quản lý đơn hàng đặt trước: thẻ đơn kiểu A (cột giờ), xếp theo giờ; mỗi nhóm chip là một hàng cuộn ngang, chip Chọn ngày
nằm trong hàng ngày, hộp Điểm làm đơn web dùng hộp chọn chuẩn (anh Việt 15/12/2026).

Mã của màn chạy thật trong node. Dữ liệu giả, không đụng site.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu import thu_so_don_745 as g  # noqa: E402

GOC_JS = os.path.join(os.path.dirname(__file__), "..", "..", "public", "js", "bep")

def _node(ma):
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy: " + r.stderr[-300:], r.returncode, 0)
	return json.loads(r.stdout or "{}")


def _js(tep, *ten):
	src = open(os.path.join(GOC_JS, tep), encoding="utf-8").read()
	return "\n".join(g._ham_js(src, x) for x in ten)


NEN = """
var SDD_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
var sdd = { tim: '' };
function h(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function money(n) { return String(Math.round(Number(n) || 0)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); }
function vgbKhop(ds, q) { return ds.join(' ').toLowerCase().indexOf(String(q).toLowerCase()) >= 0; }
"""


@ca("v819 khuôn danh sách: màn khai cuon thì mỗi họ chip là MỘT hàng cuộn ngang không xuống dòng; màn chưa khai giữ hàng cũ; chip riêng nối cuối hàng")
def _cuon():
	ma = NEN + _js("13-khuyen-mai.js", "kmHangChip") + _js("09-tinh-tien-quay.js", "posChipNut") + \
		_js("15-khuon-danh-sach.js", "dsccHang", "dsCongCu") + """
var ho = [{ k: 'diem', chon: '', tatCa: 'Mọi điểm', dem: { tat_ca: 3, A: 2, B: 1 }, ds: [{ k: 'A', ten: 'A' }, { k: 'B', ten: 'B' }], them: '<button id="x">X</button>' }];
process.stdout.write(JSON.stringify({ cuon: dsCongCu({ ma: 'sdd', cuon: 1, ho: ho }), cu: dsCongCu({ ma: 'k', ho: ho }) }));
"""
	kq = _node(ma)
	dung("cuộn ngang", 'class="cuon-ngang ds-cuon"' in kq["cuon"] and "flex-wrap:nowrap" in kq["cuon"] and "flex-wrap:wrap" not in kq["cuon"])
	dung("màn cũ giữ xuống dòng", "flex-wrap:wrap" in kq["cu"] and "cuon-ngang" not in kq["cu"])
	dung("chip riêng cuối hàng", kq["cuon"].index('id="x"') > kq["cuon"].index('data-dscc="diem|B"'))


@ca("v819 màn Quản lý đơn hàng đặt trước khai cuon, chip Chọn ngày nằm trong hàng ngày; sheet điểm làm đơn web dùng hộp chọn chuẩn, không còn nút .btn hai dòng")
def _man():
	src = open(os.path.join(GOC_JS, "63-don-dat-truoc.js"), encoding="utf-8").read()
	man = g._ham_js(src, "scrSoDonDatTruoc")
	dung("cuon", "ma: 'sdd', cuon: 1" in man)
	dung("chip ngày", "them: chipNgay" in man and "id=\"sddBoNgay\"" not in man)
	cd = g._ham_js(src, "sddCaiDat")
	dung("hoiChon", "hoiChon(" in cd and "class=\"btn" not in cd)


@ca("v821 xếp đơn trong ngày theo giờ bắt đầu thật: 7h trước 10:15, 13h30 sau 13h, chưa có giờ xuống cuối; đơn huỷ vẫn cuối ngày")
def _sap_gio():
	from vagabond import so_don_thuan as t
	la("phút", [t.phut_gio(x) for x in ("7h - 9h", "10:15", "13h30 - 15h", "13h - 15h", "", "Sáng", "09:00", "25h")],
		[420, 615, 810, 780, 9999, 9999, 540, 9999])
	rows = [
		{"ma": "A", "ngay": "2026-12-15", "gio": "13h - 15h", "tt": "cho_giao"},
		{"ma": "B", "ngay": "2026-12-15", "gio": "10:15", "tt": "cho_giao"},
		{"ma": "C", "ngay": "2026-12-15", "gio": "7h - 9h", "tt": "da_huy"},
		{"ma": "D", "ngay": "2026-12-15", "gio": "", "tt": "cho_giao"},
		{"ma": "E", "ngay": "2026-12-15", "gio": "7h - 9h", "tt": "cho_giao"},
		{"ma": "F", "ngay": "2026-12-14", "gio": "18h", "tt": "cho_giao"},
	]
	la("thứ tự", [r["ma"] for r in t.sap_xep(rows)], ["F", "E", "B", "A", "D", "C"])


@ca("v821 thẻ đơn kiểu A: cột giờ tô màu trạng thái, giờ bắt đầu to; tên khách, ảnh món, món, lời chúc, nơi giao, tiền thu, chưa rõ điểm, nguồn và mã; chữ khách được thoát HTML")
def _the_a():
	ma = NEN + """
var SDD_MAU = { cho_giao: { ic: '📦', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' }, can_xu: { ic: '⚠️', nen: '#fee2e2', chu: '#991b1b', mau: '#b42318' } };
function dsNhanGon(s) { return s; }
var SDD_YC = [];
""" + _js("00-nen.js", "anhMon") + _js("63-don-dat-truoc.js", "sddYcKhoa", "sddYcTen", "sddYcChip", "sddMonChu", "sddTenDiem", "sddGioCot", "sddThe") + """
var kq = { cac_diem: [{ ma: 'TCV', ten: '9TCV' }] };
var a = sddThe({ khoa: 'chat:1', ma: 'CHT-1', nhan_nguon: 'Chat', gio: '13h - 15h', khach: 'Chị <b>Giả</b>', tt: 'cho_giao', nhan_tt: 'Chờ giao',
  mon: [{ ten: 'Bánh A', sl: 2 }], anh: '/files/banh-a.jpg', loi_chuc: 'Chúc mừng', dia_chi: '1 Đường Giả', diem: 'TCV', thu: 450000 }, kq);
var b = sddThe({ khoa: 'web:2', ma: 'W-2', nhan_nguon: 'Web', gio: '', khach: 'Anh Giả', tt: 'can_xu', nhan_tt: 'Cần xử lý', mon: [], tu_lay: 1, diem: '' }, kq);
process.stdout.write(JSON.stringify({ a: a, b: b }));
"""
	kq = _node(ma)
	a, b = kq["a"], kq["b"]
	dung("cột giờ màu chờ giao", "background:#e0f2fe" in a and '<b style="font-size:17px">13h</b><span>15h</span>' in a)
	dung("đủ thông tin", all(x in a for x in ("Bánh A x2", "✍️ Chúc mừng", "🛵 1 Đường Giả", "💵 Thu 450.000đ", "Chat · CHT-1", "Chờ giao")))
	dung("thoát HTML", "Chị &lt;b&gt;Giả&lt;/b&gt;" in a)
	dung("cần xử lý tô đỏ, chưa có giờ, tự lấy, chưa rõ điểm", "background:#fee2e2" in b and "Chưa có giờ" in b and "🏬 Tự lấy" in b and "Chưa rõ điểm" in b)
	dung("không thu thì không có dòng thu", "Thu " not in b)
	dung("ảnh món (2b.4): có ảnh thì ảnh, thiếu ảnh ô 🍰", '<img class="imm" src="/files/banh-a.jpg"' in a and 'class="imm immp">🍰' in b)
	dung("chạm được", 'data-sddthe="chat:1"' in a and "min-height:44px" in a and "flex-direction:row" in a)
