# -*- coding: utf-8 -*-
"""v705 (anh Việt 01/12/2026, Marketing báo khách đặt Bûche chỉ chọn được 1 dĩa, 1 nĩa):
Bûche của mùa đang chạy mặc định 10 bộ mỗi chiếc, và Marketing ghi số dĩa, nĩa tặng mỗi
chiếc cho TỪNG bánh ở Nội dung bánh (ô dung_cu). Số riêng thắng mọi luật mặc định (theo cỡ,
Bûche 10, Panettone 0); trống là theo luật; cả đơn vẫn tối đa MAX_SL. Hai phía (trang khách
thuan.js và máy chủ don_hang, noi_dung_web) chạy cùng một bộ số ở đây; máy chủ đọc bản ĐÃ
xuất bản và chốt lại số khi tạo đơn."""

import json
import subprocess
import sys
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_dia_nia_theo_co_692 as t692
from vagabond.khung.kiem_thu.thu_su_co_290 import nap

GOC = Path(__file__).resolve().parents[3]

# (mô tả, [(mã, cỡ cm, số lượng)], khong_dc, rieng, trần mong đợi)
BO_SO = [
	("Bûche một cỡ, Marketing chưa ghi số, máy chủ báo là Bûche: 10", [("BU1", 0, 1)], [], {"BU1": 10}, 10),
	("Bûche Marketing ghi 6: 6", [("BU1", 0, 1)], [], {"BU1": 6}, 6),
	("hai Bûche ghi 6: 12", [("BU1", 0, 2)], [], {"BU1": 6}, 12),
	("bánh 12cm ghi 4 thay vì 10", [("BAWC00139", 12, 1)], [], {"BAWC00139": 4}, 4),
	("bánh 18cm ghi 0: không tặng", [("BAWC00141", 18, 1)], [], {"BAWC00141": 0}, 0),
	("Panettone ghi 2 thắng luật không tặng", [("P1", 0, 1)], ["P1"], {"P1": 2}, 2),
	("Panettone không ghi: vẫn 0", [("P1", 0, 1)], ["P1"], {}, 0),
	("bánh không ghi vẫn theo cỡ, cộng với bánh có ghi", [("BAWC00139", 12, 1), ("BU1", 0, 1)], [], {"BU1": 5}, 15),
	("cả đơn vẫn tối đa 20", [("BU1", 0, 3)], [], {"BU1": 10}, 20),
	("phụ kiện có ghi cũng không tính", [("BAPK00002", 0, 2)], [], {"BAPK00002": 9}, 0),
]

# Giá trị ô dung_cu và số đọc ra (None: trống hay sai, theo luật).
O_DUNG_CU = [("", None), ("  ", None), ("0", 0), ("10", 10), (" 7 ", 7), ("20", 20), ("21", None), ("-1", None),
	("5.5", None), ("abc", None), ("٣", None), ("100", None), (None, None), (True, None), (8, 8)]


def _nd():
	g = {"re": __import__("re"), "DUNG_CU_TOI_DA": 20}
	nap("noi_dung_web.py", "so_dung_cu", g)
	nap("noi_dung_web.py", "dung_cu_rieng", g)
	return g


@ca("v705 dĩa, nĩa riêng từng bánh (máy chủ): số riêng thắng luật mặc định, Bûche 10, trống theo luật, cả đơn tối đa 20")
def _may_chu():
	g = t692._dh()
	la("hằng số Bûche", t692._hang_so("DC_BO_BUCHE"), 10)
	for mo, dong, kd, rieng, mong in BO_SO:
		la(mo, g["tran_dung_cu"](dong, set(kd), rieng), mong)
	la("không truyền rieng thì như v692", g["tran_dung_cu"]([("BU1", 0, 1)]), 1)
	n = _nd()
	for v, mong in O_DUNG_CU:
		la("đọc ô dung_cu %r" % (v,), n["so_dung_cu"](v), mong)
	la("chỉ lấy ô hợp lệ", n["dung_cu_rieng"]({"A": {"dung_cu": "6"}, "B": {"dung_cu": ""}, "C": {"khau_phan": "8 người"}, "D": {"dung_cu": "30"}, "E": "x"}), {"A": 6})


@ca("v705 dĩa, nĩa riêng từng bánh: trang khách (thuan.js chạy thật) cùng bộ số với máy chủ, nhận cả bảng số lẫn hàm đọc Nội dung bánh")
def _hai_phia():
	ma = """import * as T from './vagabond/public/web_vue/kho/thuan.js';
const bo = JSON.parse(process.argv[1]), o = JSON.parse(process.argv[2]);
const dongGio = (dong, kd) => dong.map(([id, cm, qty]) => kd.includes(id) ? {id, cm, qty, mua: 1, loai: 'panettone'} : {id, cm, qty});
console.log(JSON.stringify(bo.map(([mo, dong, kd, rieng]) => T.tranDcGio(dongGio(dong, kd), rieng))));
console.log(JSON.stringify(bo.map(([mo, dong, kd, rieng]) => T.tranDcGio(dongGio(dong, kd), ma => rieng[ma] === undefined ? '' : String(rieng[ma])))));
console.log(JSON.stringify(o.map(v => T.soDungCu(v))));
const bu = {id: 'BU1', cm: 0, qty: 1, mua: 1, loai: 'buche'};
console.log(JSON.stringify([T.DC_BO_BUCHE, T.tranDcGio([bu]), T.tranDcGio([bu], {BU1: '3'}), T.tranDcGio([bu], () => '')]));
console.log(JSON.stringify(T.hangGui([Object.assign({adds: []}, bu)], {dia: 20, nia: 9}, {BU1: '4'})));
console.log(JSON.stringify(T.gomDcCu([], {dia: 15, nia: 15}, [bu], {BU1: '7'})));
"""
	bo = [[m, d, kd, r] for m, d, kd, r, _ in BO_SO]
	o = [v for v, _ in O_DUNG_CU]
	r = subprocess.run(["node", "--input-type=module", "-e", ma, json.dumps(bo), json.dumps(o)], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được: " + r.stderr[-800:], r.returncode, 0)
	dong = r.stdout.strip().splitlines()
	mong = [m for *_, m in BO_SO]
	la("bảng số: cùng trần từng giỏ với máy chủ", json.loads(dong[0]), mong)
	la("hàm đọc Nội dung bánh (chuỗi): cùng trần", json.loads(dong[1]), mong)
	la("đọc ô dung_cu cùng máy chủ", json.loads(dong[2]), [m for _, m in O_DUNG_CU])
	la("Bûche: mặc định 10 bằng máy chủ, ghi 3 thì 3, ô trống thì 10", json.loads(dong[3]), [t692._hang_so("DC_BO_BUCHE"), 10, 3, 10])
	la("gửi máy chủ đã kẹp theo số riêng 4", json.loads(dong[4]),
		[{"variation_id": "BU1", "quantity": 1}, {"variation_id": "BAPK00020", "quantity": 4}, {"variation_id": "BAPK00018", "quantity": 4}])
	la("giỏ lưu cũ kẹp theo số riêng 7", json.loads(dong[5]), {"dia": 7, "nia": 7})


@ca("v705 máy chủ chốt khi tạo đơn: Bûche của mùa đang chạy được 10, số Marketing ghi thắng, đọc lỗi thì về luật cũ và ghi Error Log")
def _chot():
	g = t692._dh()
	loi = []
	g["frappe"] = types.SimpleNamespace(log_error=lambda *a, **k: loi.append(a[-1] if a else ""), get_traceback=lambda: "tb")
	import vagabond

	def dat(mua=None, nd=None):
		cu = {k: (getattr(vagabond, k, None), sys.modules.get("vagabond." + k)) for k in ("mua_vu_web", "noi_dung_web")}
		for k, m in (("mua_vu_web", mua), ("noi_dung_web", nd)):
			setattr(vagabond, k, m)
			sys.modules["vagabond." + k] = m
		return cu

	def tra(cu):
		for k, (a, m) in cu.items():
			if a is None:
				delattr(vagabond, k)
			else:
				setattr(vagabond, k, a)
			if m is None:
				sys.modules.pop("vagabond." + k, None)
			else:
				sys.modules["vagabond." + k] = m

	def mo(**ham):
		return types.SimpleNamespace(**ham)

	def hong():
		raise RuntimeError("đọc hỏng")

	ten = {"BU1": "Bánh Greenwood Buche", "BAWC00139": "Bánh Candle, size 12cm"}
	hang = [{"variation_id": "BU1", "quantity": 1}, {"variation_id": "BAPK00020", "quantity": 20}, {"variation_id": "BAPK00018", "quantity": 20}]
	sl = lambda ra: [h["quantity"] for h in ra if h["variation_id"] in ("BAPK00020", "BAPK00018")]  # noqa: E731
	ca_thu = [
		("Bûche, Marketing chưa ghi: 10", mo(ma_khong_dung_cu=lambda: set(), ma_buche=lambda: {"BU1"}), mo(dung_cu_rieng=lambda: {}), [10, 10]),
		("Bûche, Marketing ghi 6: 6", mo(ma_khong_dung_cu=lambda: set(), ma_buche=lambda: {"BU1"}), mo(dung_cu_rieng=lambda: {"BU1": 6}), [6, 6]),
		("không phải Bûche, chưa ghi: bánh một cỡ 1", mo(ma_khong_dung_cu=lambda: set(), ma_buche=lambda: set()), mo(dung_cu_rieng=lambda: {}), [1, 1]),
		("đọc Nội dung bánh hỏng: vẫn Bûche 10", mo(ma_khong_dung_cu=lambda: set(), ma_buche=lambda: {"BU1"}), mo(dung_cu_rieng=hong), [10, 10]),
		("đọc mùa hỏng: số Marketing ghi vẫn áp", mo(ma_khong_dung_cu=hong, ma_buche=hong), mo(dung_cu_rieng=lambda: {"BU1": 8}), [8, 8]),
	]
	for mo_ta, mua, nd, mong in ca_thu:
		cu = dat(mua, nd)
		try:
			ra = g["_chot_dung_cu"]([dict(h) for h in hang], ten)
		finally:
			tra(cu)
		la(mo_ta, sl(ra), mong)
	la("hai lần đọc hỏng đều ghi Error Log", len(loi), 2)
	src = (GOC / "vagabond/noi_dung_web.py").read_text(encoding="utf-8")
	i = src.index("def dung_cu_rieng(")
	dung("máy chủ đọc bản đã xuất bản, không đọc nháp", "_ban_cong_khai()" in src[i:src.index("\ndef ", i + 5)] and "ban_nhap" not in src[i:src.index("\ndef ", i + 5)])


@ca("v705 Nội dung bánh: ô Dĩa, nĩa tặng mỗi chiếc nhận số 0 tới 20 hoặc trống, số khác bị từ chối khi lưu với câu nói rõ")
def _luu():
	g = _nd()
	nap("noi_dung_web.py", "kiem_san_pham", g)
	for v in ("", "0", "10", "20"):
		g["kiem_san_pham"]({"BU1": {"dung_cu": v, "khau_phan": "8 người"}})
	for v in ("21", "-1", "5.5", "abc"):
		try:
			g["kiem_san_pham"]({"BU1": {"dung_cu": v}})
			dung("phải từ chối %r" % v, False)
		except ValueError as e:
			dung("câu báo nói rõ cho %r: %s" % (v, e), "từ 0 tới 20" in str(e))
	try:
		g["kiem_san_pham"]({"BU1": {"dung_cu": 5}})
		dung("ô phải là chữ như mọi ô nội dung", False)
	except ValueError:
		pass
	src = (GOC / "vagabond/noi_dung_web.py").read_text(encoding="utf-8")
	dung("lưu nháp và xuất bản đều đi qua kiem_san_pham", 'kiem_san_pham(du_lieu.get("san_pham", {}))' in src[src.index("def chuan_hoa("):])
	ed = (GOC / "vagabond/public/web_order/bien-tap.js").read_text(encoding="utf-8")
	dung("trình biên tập có ô dung_cu kiểu số 0 tới 20", "['dung_cu','Dĩa, nĩa tặng mỗi chiếc" in ed and "o.type = 'number'; o.min = '0'; o.max = '20'" in ed)


@ca("v705 Codex #639 P2: tải lại trang, giỏ khôi phục trước khi nội dung về; Bûche Marketing ghi 15 giữ 15 dĩa, 15 nĩa, ghi 6 thì kẹp 6, tải lỗi hay không ghi thì về 10")
def _khoi_phuc():
	"""Bẫy: phucHoiGio chạy trước napNoiDung nên trần lúc khôi phục là mặc định 10; kẹp ngay thì mất số
	khách đã chọn và không tự lên lại (hanh_vi/dung_cu_khoi_phuc_705.mjs chạy kho trang thật)."""
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/dung_cu_khoi_phuc_705.mjs")], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được: " + r.stderr[-800:], r.returncode, 0)
	k = json.loads(r.stdout)
	for ten, sau, tran in (("ghi_15", [15, 15], 15), ("ghi_6", [6, 6], 6), ("tai_loi", [10, 10], 10), ("khong_ghi", [10, 10], 10)):
		la(ten, k[ten], {"da_luu_15": True, "truoc_khi_ve": [15, 15], "sau_khi_ve": sau, "tran": tran, "gui": sau})
