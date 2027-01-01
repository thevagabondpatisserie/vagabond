"""v819-v821 Quản lý đơn hàng đặt trước: thẻ đơn kiểu A (cột giờ), xếp theo giờ; mỗi nhóm chip là một hàng cuộn ngang, chip Chọn ngày
nằm trong hàng ngày, hộp Điểm làm đơn web dùng hộp chọn chuẩn (anh Việt 15/12/2026).

Mã của màn chạy thật trong node. Dữ liệu giả, không đụng site.
"""

import re
import json
import os
import subprocess

from vagabond.khung.kiem_thu import loc_gon_ma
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


@ca("v952 khuôn danh sách (thay hàng cuộn v819): mọi bộ lọc chung MỘT hàng chip gọn, hàng chip của từng bộ lọc ẩn tới khi bấm; chip riêng nối cuối hàng")
def _cuon():
	ma = NEN + _js("13-khuyen-mai.js", "kmHangChip") + _js("09-tinh-tien-quay.js", "posChipNut") + \
		_js("15-khuon-danh-sach.js", "dsccHang", "dsCongCu") + loc_gon_ma.ma() + """
var ho = [{ k: 'diem', chon: '', tatCa: 'Mọi điểm', dem: { tat_ca: 3, A: 2, B: 1 }, ds: [{ k: 'A', ten: 'A' }, { k: 'B', ten: 'B' }], them: '<button id="x">X</button>' }];
process.stdout.write(JSON.stringify({ gon: dsCongCu({ ma: 'sdd', ho: ho }) }));
"""
	kq = _node(ma)
	dung("một hàng cuộn ngang", kq["gon"].count('class="cuon-ngang lcg-h"') == 1)
	dung("một chip cho bộ lọc Điểm", kq["gon"].count("data-lcgn=") == 1 and 'title="Điểm"' in kq["gon"])
	dung("hàng chip của bộ lọc ẩn sẵn", kq["gon"].index(" hidden>") < kq["gon"].index('data-dscc="diem|"'))
	dung("chip riêng cuối hàng", kq["gon"].index('id="x"') > kq["gon"].index('data-dscc="diem|B"'))


@ca("v819 màn Quản lý đơn hàng đặt trước dùng thanh công cụ chung, chip Chọn ngày nằm trong hàng ngày; sheet điểm làm đơn web dùng hộp chọn chuẩn, không còn nút .btn hai dòng")
def _man():
	src = open(os.path.join(GOC_JS, "63-don-dat-truoc.js"), encoding="utf-8").read()
	man = g._ham_js(src, "scrSoDonDatTruoc")
	dung("thanh công cụ chung", "ma: 'sdd'," in man and "dsCongCu(" in man)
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
var VD_HANG_XE = [], SDD_MAN_RIENG = {}, NUT = { k: 'gan', chu: 'Phân công', chinh: 1 };
function sddViec(r) { return r.nhom === 'gan' ? NUT : null; }
var SDD_MAU = { gan: { ic: '📦', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' }, xu: { ic: '⚠️', nen: '#fee2e2', chu: '#991b1b', mau: '#b42318' } };
function dsNhanGon(s) { return s; }
var SDD_YC = [];
""" + _js("00-nen.js", "anhMon") + re.search(r"var VD_GC_MAU = .*;\n", open(os.path.join(GOC_JS, "12-van-don.js"), encoding="utf-8").read()).group(0) + _js("12-van-don.js", "vdDauXn", "vdChipXn", "vdNhay", "vdGcHang", "vdSoLuong", "vdSl", "vdGcKem", "vdGcBanh", "vdGcDau", "vdGcCuoi") + _js("63-don-dat-truoc.js", "sddYcKhoa", "sddYcTen", "sddYcChip", "sddGc", "sddChipMon", "sddMonThe", "sddChipCo", "sddTenDiem", "sddGioGon", "sddLien", "sddMa", "sddChipMa", "sddHangMa", "sddMoi", "sddChipMoi", "sddLucDat", "sddXepMoi", "sddNgayNgan", "sddConPhut", "sddDauNham", "sddGonDong", "sddGioCot", "sddRieng", "sddThieuDiem", "sddThieuDiaChi", "sddNhanTt", "sddChipTt", "sddNguoiGiao", "sddNut", "sddThe", "sddTrongO", "sddDemO", "sddViecTra", "sddViecPhu", "sddHaiNut", "sddGoiY", "sddNguonNhan", "sddChipNguon", "sddTienEvent", "sddChuThieuDc") + """
var kq = { cac_diem: [{ ma: 'TCV', ten: '9TCV' }], nhom: [{ k: 'gan', ten: 'Cần phân công' }, { k: 'xu', ten: 'Cần xử lý' }] };
var a = sddThe({ khoa: 'chat:1', ma: 'CHT-1', nhan_nguon: 'Chat', gio: '13h - 15h', khach: 'Chị <b>Giả</b>', tt: 'cho_giao', nhom: 'gan', nhan_tt: 'Chờ giao',
  mon: [{ ten: 'Bánh A', sl: 2 }], anh: '/files/banh-a.jpg', loi_chuc: 'Chúc mừng', dia_chi: '1 Đường Giả', diem: 'TCV', thu: 450000 }, kq);
var b = sddThe({ khoa: 'web:2', ma: 'W-2', nhan_nguon: 'Web', gio: '', khach: 'Anh Giả', tt: 'can_xu', nhom: 'xu', nhan_tt: 'Không giao được', mon: [], tu_lay: 1, diem: '' }, kq);
process.stdout.write(JSON.stringify({ a: a, b: b }));
"""
	kq = _node(ma)
	a, b = kq["a"], kq["b"]
	dung("cột giờ màu chờ giao", "background:#e0f2fe" in a and '<b style="font-size:17px">13h</b><span>15h</span>' in a)
	# So chữ người dùng đọc, không so thẻ bọc (mã đơn, giờ nằm trong thẻ chống ngắt dòng).
	chu_a, chu_b = (re.sub(r"<[^>]+>", "", x).replace("&nbsp;", " ") for x in (a, b))
	dung("đủ thông tin", all(x in chu_a for x in ("Bánh A2 cái", "Lời chúcChúc mừng", "📍 1 Đường Giả", "💵 Thu 450.000đ", "Cần phân công")) and re.search(r"data-sddma[^>]*>CHT-1</b>.*?<span[^>]*>(<span[^>]*>)?Chat</span>", a) and 'data-sddviec="gan"' in a)
	dung("thoát HTML", "Chị &lt;b&gt;Giả&lt;/b&gt;" in a)
	dung("cần xử lý tô đỏ, chưa có giờ, tự lấy, chưa rõ điểm", "background:#fee2e2" in b and "Chưa có giờ" in chu_b and "🏬 Tự lấy" in b and "Chưa rõ điểm" in b)
	dung("đơn cần xử lý nói rõ chuyện gì", "Không giao được" in b and "data-sddviec" not in b)
	dung("không thu thì không có dòng thu", "Thu " not in b)
	dung("ảnh món (2b.4): có ảnh thì ảnh, thiếu ảnh ô 🍰", '<img class="imm" src="/files/banh-a.jpg"' in a and 'class="imm immp">🍰' in b)
	dung("chạm được", 'data-sddthe="chat:1"' in a and "min-height:44px" in a and "flex-direction:row" in a)
