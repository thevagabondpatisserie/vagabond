"""v757 (anh Việt duyệt 09/12/2026, Sales báo "chỉ chọn được tới 22/12"): trang Thông tin
đơn hàng chọn ngày nhận trên lịch tháng (thuan.js lichThang chạy thật bằng node).

Chốt:
- ngày thứ k của lịch nằm đúng ô của ngày hôm nay + k, giữ thứ tự, tuần bắt đầu Thứ 2;
- lịch qua tháng (cuối tháng 12 sang tháng 1, cuối tháng 2 năm nhuận) tách thành hai khối;
- chỉ giữ tuần có ngày của lịch, mỗi tuần đủ 7 ô;
- chữ nhỏ chỉ ghi trên ngày của lịch.
Dữ liệu trong ca là GIẢ.
"""
import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, la

GOC = Path(__file__).resolve().parents[3]

MA = """import * as T from './vagabond/public/web_vue/kho/thuan.js';
const bo = JSON.parse(process.argv[1]);
const ra = bo.map(([y, m, d, n, on, off]) => {
  const ngay = [...Array(n).keys()].map(i => ({i, on: i === on, off: off.includes(i), ten: 'T' + i, ngay: 'N' + i}));
  return T.lichThang(ngay, new Date(y, m - 1, d), iso => iso.endsWith('-12-24') ? 'Noel' : '').map(k => ({thang: k.nam + '-' + k.thang,
    tuan: k.tuan.map(w => w.map(c => c.trong ? '.' : c.ngoai ? 'x' + c.d : (c.on ? '*' : '') + c.d + (c.off ? 'o' : '') + (c.ghi ? '!' : '') + '#' + c.i))}));
});
console.log(JSON.stringify(ra));
"""


def _chay(bo):
	r = subprocess.run(["node", "--input-type=module", "-e", MA, json.dumps(bo)], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được: " + r.stderr[-800:], r.returncode, 0)
	return json.loads(r.stdout)


@ca("v757 lịch tháng: 09/12/2026 có 23 ngày tới hết 31/12, tuần bắt đầu Thứ 2, ngày thứ k đúng ô, Noel ghi trên 24/12")
def _():
	(r,) = _chay([[2026, 12, 9, 23, 2, [0, 1]]])
	la("một khối tháng 12", [k["thang"] for k in r], ["2026-12"])
	la("4 tuần, tuần đầu từ Thứ 2 07/12", r[0]["tuan"], [
		["x7", "x8", "9o#0", "10o#1", "*11#2", "12#3", "13#4"],
		["14#5", "15#6", "16#7", "17#8", "18#9", "19#10", "20#11"],
		["21#12", "22#13", "23#14", "24!#15", "25#16", "26#17", "27#18"],
		["28#19", "29#20", "30#21", "31#22", ".", ".", "."]])


@ca("v757 lịch tháng: qua tháng tách khối (28/12 sang 2027, 27/02/2028 năm nhuận), bỏ tuần không có ngày của lịch, giữ thứ tự ngày")
def _():
	a, b = _chay([[2026, 12, 28, 14, 0, []], [2028, 2, 27, 5, -1, [4]]])
	la("hai khối", [k["thang"] for k in a], ["2026-12", "2027-1"])
	la("tháng 12 chỉ còn tuần 28-31", a[0]["tuan"], [["*28#0", "29#1", "30#2", "31#3", ".", ".", "."]])
	la("01/01/2027 là Thứ 6, cột 4", a[1]["tuan"][0], [".", ".", ".", ".", "1#4", "2#5", "3#6"])
	la("tuần thứ hai tháng 1", a[1]["tuan"][1], ["4#7", "5#8", "6#9", "7#10", "8#11", "9#12", "10#13"])
	thu_tu = [int(c.split("#")[1]) for k in a for w in k["tuan"] for c in w if "#" in c]
	la("thứ tự ngày giữ nguyên 0..13", thu_tu, list(range(14)))
	la("năm nhuận có 29/02", [k["thang"] for k in b], ["2028-2", "2028-3"])
	la("tuần cuối tháng 2", b[0]["tuan"], [["x21", "x22", "x23", "x24", "x25", "x26", "27#0"], ["28#1", "29#2", ".", ".", ".", ".", "."]])
	la("tháng 3", b[1]["tuan"], [[".", ".", "1#3", "2o#4", "x3", "x4", "x5"]])


@ca("v757 lịch tháng: không còn hàng cuộn ở mục 03, tab Đặt bánh trước có mũi tên và câu nhắc ngày cuối")
def _():
	mau = (GOC / "vagabond/public/web_vue/banh/mau.js").read_text(encoding="utf-8")
	la("#c-days là lịch, vẽ từ kho.lichNhan", ('class="lich" id="c-days"' in mau, "kho.lichNhan.value" in mau, 'id="c-days"><button' in mau), (True, True, False))
	la("#rail bọc trong rail-cuon", '<rail-cuon id-rail="rail" :cuoi="kho.ngayCuoiDatTruoc.value">' in mau, True)
