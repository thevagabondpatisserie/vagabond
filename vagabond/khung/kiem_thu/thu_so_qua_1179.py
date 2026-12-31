"""v1179 (anh Việt 29/12/2026): "150 hộp đầu tiên không cần tính ngày", "tính theo hộp". Quà giới hạn theo SỐ MÓN, không theo số đơn.

Ca chốt phần thuần: số món còn lại, đơn cuối nhận phần còn lại, quà đơn đang giữ không bị lấy lại, quầy cùng luật. Dữ liệu GIẢ."""
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import khuyen_mai as K  # noqa: E402
from vagabond import qua_tang_don as q  # noqa: E402


def _km(tran=150, qua=(("KHAN", 1),), cach="Mua X tang Y"):
	return {"name": "KM1", "bat": 1, "cach_thuc": cach, "so_qua_toi_da": tran, "dong_mon": [{"vai_tro": "Dieu kien", "item_code": "HOP", "so_luong": 1}]
		+ [{"vai_tro": "Uu dai", "item_code": m, "so_luong": n} for m, n in qua]}


def _giu(**luot):
	return patch.object(K, "luot_qua", lambda ma, khoa=False: dict(luot))


@ca("v1179 số món quà còn lại: trừ lượt của đơn khác, không trừ phần của chính đơn; đã tặng quá thì là 0, đơn cũ vẫn giữ phần mình; 0 là không giới hạn")
def _():
	with _giu(A=60, B=88):
		la("đơn mới, đơn A", [K.qua_con(_km()), K.qua_con(_km(), luot="A")], [2, 62])
		la("giảm trần xuống dưới số đã tặng", [K.qua_con(_km(100)), K.qua_con(_km(100), luot="A")], [0, 60])
		la("không giới hạn, cách thức khác", [K.qua_con(_km(0)), K.qua_con(_km(None)), K.qua_con(_km(cach="Giam gia mon"))], [None] * 3)
		la("hạn mức", [K._hop_han_muc(_km(n))[0] for n in (148, 149, 0)], [False, True, True])


@ca("v1179 đơn cuối nhận phần còn lại, không tặng nửa phần: còn 2 khăn mà mua 5 hộp thì 2 khăn; phần quà hai món mà còn một món thì hết")
def _():
	km = _km()
	la("mua 5 hộp", [q.vua(km, q.qua_cua(km, {"HOP": 5}, 1), bo) for bo in (None, 9, 5, 2, 0)], [{"KHAN": 5}] * 3 + [{"KHAN": 2}, {}])
	hai = _km(qua=(("KHAN", 1), ("TUI", 2)))
	la("một phần ba món", [K.bo_con(hai, c) for c in (None, 2, 3, 8)], [None, 0, 1, 2])
	la("bớt đều các món", q.vua(hai, q.qua_cua(hai, {"HOP": 4}, 1), 2), {"KHAN": 2, "TUI": 4})
	with _giu(A=149):
		la("còn một món: phần ba món coi như hết, câu trên web tự ẩn", [q._con_tang(_km()), q._con_tang(hai)], [True, False])
	with _giu(A=0, B=150):
		la("lượt cũ chưa đếm vẫn giữ một phần", q._bo_cho(_km(), "A"), 1)


@ca("v1179 quầy cùng luật: bill mua 4 hộp lúc còn 3 khăn chỉ được 3, ghi đúng số khăn đã tặng; hết thì báo lý do")
def _():
	gio = [{"item_code": "HOP", "qty": 4, "rate": 500000, "tien": 2000000, "nhom": ""}, {"item_code": "KHAN", "qty": 4, "rate": 60000, "tien": 240000, "nhom": ""}]
	with patch.object(K, "_gia_ban", lambda ma: 60000), patch.object(K, "_ten_mon", lambda ma: ma):
		ra = [K._tinh_mot(dict(_km(), bo_toi_da=b), gio, 2240000) for b in (None, 3, 0)]
	la("giảm, số quà", [(r["giam"], r.get("so_qua", 0)) for r in ra], [(240000, 4), (180000, 3), (0, 0)])


@ca("v1179 khai: giới hạn theo số món cũng là giới hạn, chương trình mọi đơn chỉ cần một trong các ô")
def _():
	mon = {"KHAN": {"disabled": 0, "is_sales_item": 1}}
	km = dict(_km(), dong_mon=[{"vai_tro": "Uu dai", "item_code": "KHAN", "so_luong": 1}])
	la("có ô số món", q.loi_khai(km, mon), "")
	dung("không ô nào", "tổng số món quà" in q.loi_khai(dict(km, so_qua_toi_da=0), mon))


@ca("v1179 đơn đã rời tiệm: chương trình đổi sang mỗi hộp một khăn thì không ghi thêm khăn vào đơn đã đi, chỉ giữ hoặc bớt")
def _():
	co = [{"variation_id": "KHAN", "quantity": 2, "qua_cho": "KM1"}]
	la("giữ, bớt, chưa có dòng quà", [q.khong_them({"KHAN": 5}, co), q.khong_them({"KHAN": 1}, co), q.khong_them({"KHAN": 5}, []), q.khong_them({"TUI": 1}, co)],
		[{"KHAN": 2}, {"KHAN": 1}, {"KHAN": 5}, {}])


@ca("v1179 hoá đơn đơn Pancake cũ (Codex #1180): chỉ dựng đúng số quà sổ lượt đang giữ, không tự lấy phần còn trống; chương trình không giới hạn thì theo số hộp")
def _():
	o = {"id": "D1", "items": [{"quantity": 4, "variation_info": {"display_id": "HOP", "retail_price": 1}}]}
	ra = []
	for tran, so in ((5, 1), (5, 3), (5, 0), (0, 1)):
		with _giu(L1=so, L2=1), patch.object(q, "_dang_giu", lambda *a: {"KM1": "L1"}), patch.object(K, "_doc_ctkm", lambda m: _km(tran)), \
				patch.object(q, "_san_pham", lambda ds: {m: {"gia": 1} for m in ds}):
			ra.append([(r["item_code"], r["qty"]) for r in q.dong_hoa_don(o)])
	la("số khăn", ra, [[("KHAN", 1)], [("KHAN", 3)], [("KHAN", 1)], [("KHAN", 4)]])


@ca("v1179 đơn Pancake đã rời tiệm (Codex #1180): soát lại và dựng hoá đơn đều giữ số quà đã đi, kể cả chương trình không giới hạn; đơn chưa giao vẫn được cấp thêm")
def _():
	import types

	ra = []
	for tran in (150, 0):
		for tt in (1, 3):
			o = {"id": "D1", "status": tt, "items": [{"quantity": 4, "variation_info": {"display_id": "HOP", "retail_price": 1}}]}
			ghi = []
			db = types.SimpleNamespace(get_value=lambda *a, **k: None, set_value=lambda dt, n, c, v, **k: ghi.append(v),
				sql=lambda c, *a, **k: ["KM1"] if k.get("pluck") else [types.SimpleNamespace(name="L1", ctkm="KM1", don="D1", so_qua=1)])
			with _giu(L1=1), patch.object(q, "frappe", types.SimpleNamespace(db=db)), patch.object(K, "khoa_ctkm", lambda ds: None), \
					patch.object(K, "_doc_ctkm", lambda m: _km(tran)), patch.object(q, "_dang_giu", lambda *a: {"KM1": "L1"}), \
					patch.object(q, "_san_pham", lambda ds: {m: {"gia": 1} for m in ds}):
				q.soat_don_cu([o])
				ra.append((ghi, q.dong_hoa_don(o)[0]["qty"]))
	# Đơn chưa giao, có trần: lượt vừa cấp thêm nằm ở sổ thật, bản giả sổ vẫn là 1 nên hoá đơn đọc 1.
	la("số ghi, số trên hoá đơn", ra, [([4], 1), ([], 1), ([4], 4), ([], 1)])


@ca("v1210 đơn Pancake mà Sales đã tự gõ khăn tặng: hoá đơn, vận đơn không thêm lần hai, thiếu bao nhiêu thêm bấy nhiêu; khăn khách mua thêm vẫn là khăn mua")
def _():
	from vagabond import van_don as V

	don = lambda khan, giam=0, **k: {"id": "D1", "status": 1, "total_discount": giam, "items": [  # noqa: E731
		{"quantity": 4, "variation_info": {"display_id": "HOP", "retail_price": 100000}}] + [dict({"quantity": n, "variation_info": {"display_id": "KHAN", "retail_price": g}}, **k) for n, g in khan]}
	ra, vd = [], []
	with _giu(L1=4), patch.object(q, "_dang_giu", lambda *a: {"KM1": "L1"}), patch.object(K, "_doc_ctkm", lambda m: _km()), \
			patch.object(q, "_san_pham", lambda ds: {m: {"gia": 60000, "ten": "Khăn thử"} for m in ds}):
		for o in (don([]), don([(4, 60000)], 240000), don([(4, 0)]), don([(1, 60000)], 60000), don([(2, 60000)]), don([(6, 60000)], 240000),
				don([(4, 60000)], discount_each_product=100, is_discount_percent=True), don([(4, 60000)], is_bonus_product=True), don([(1, 0), (2, 60000)], 60000), don([(1, 60000), (2, 60000)], 60000)):
			ra.append(sum(r["qty"] for r in q.dong_hoa_don(o)))
			vd.append(sum(m["so_luong"] for m in V._mon_tu_pancake(o) if m["ma_hang"] == "KHAN" and m["tang"] and m["ten"] == "Khăn thử"))
		la("đơn ERP đã có dòng quà", q.mon_van_don(dict(don([]), id="VGB2612E0001")), [])
		dong = V._mon_tu_pancake(don([]))[-1]
	la("chưa gõ, giảm cấp đơn, 0 đ, gõ thiếu, khách mua, vừa tặng vừa mua, giảm dòng, hàng tặng, lẫn, giảm chỉ bù một dòng", ra, [4, 0, 0, 3, 4, 0, 0, 0, 2, 3])
	la("vận đơn cùng số với hoá đơn", vd, ra)
	la("dòng trên vận đơn", dong, {"ma_hang": "KHAN", "ten": "Khăn thử", "so_luong": 4.0, "gia": 60000.0, "tang": 1, "ghi_chu": ""})
