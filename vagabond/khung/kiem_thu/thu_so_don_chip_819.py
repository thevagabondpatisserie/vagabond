"""v819 Quản lý đơn hàng đặt trước: mỗi nhóm chip là một hàng cuộn ngang, chip Chọn ngày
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
