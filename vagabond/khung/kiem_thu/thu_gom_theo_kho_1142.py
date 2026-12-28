"""v1142: Gom yêu cầu mua lập mỗi kho nhận một đơn mua, bản in ghi rõ kho nhận.

Thu mua báo 28/12/2026: chốt một nhà cung cấp mà hàng về hai kho thì ra MỘT đơn, bản in chỉ
ghi địa chỉ kho của dòng đầu, nhà cung cấp giao hết về một chỗ. Dữ liệu trong ca là giả.
Bench tạo đơn thật ở kiem_that/thu_gom_theo_kho_1142.py.
"""
import datetime
import os
import subprocess
import unittest.mock as um

from vagabond import gom_mua as gm, in_don_mua as im
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import X, Y, _chot

K1, K2 = "Kho giả 1 - TV", "Kho giả 2 - TV"


def _dong(d):
	return [(x.warehouse, x.qty * x.conversion_factor, x.material_request_item) for x in d.items]


@ca("v1142 chốt một nhà cung cấp, hàng về hai kho: hai đơn, mỗi đơn đúng một kho, đủ số, câu báo ghi kho")
def _hai_kho():
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000}], kho=(K1, K2))
	la("không lỗi", r.get("loi"), None)
	la("hai đơn cùng nhà", (r["cac_don"], [d.supplier for d in don]), (["PO-1", "PO-2"], ["A", "A"]))
	la("mỗi đơn một kho", [_dong(d) for d in don], [[(K1, 5000, "r1")], [(K2, 1000, "r2")]])
	dung("câu báo: " + r["ghi_chu"], "giao Kho giả 1," in r["ghi_chu"] and "giao Kho giả 2," in r["ghi_chu"])


@ca("v1142 cùng một kho vẫn một đơn; kho sau không được mua thì không ra đơn rỗng; hai nhà hai kho thì tách theo cả hai")
def _canh():
	_r, don, _ = _chot([{"ma": "KEM", "sl": 6000}], kho=(K1, K1))
	la("một kho một đơn, hai phiếu chung một dòng (v1148)", [_dong(d) for d in don], [[(K1, 6000, None)]])
	_r, don, _ = _chot([{"ma": "KEM", "sl": 5000}], kho=(K1, K2))
	la("mua đủ cho kho đầu", [_dong(d) for d in don], [[(K1, 5000, "r1")]])
	_r, don, _ = _chot([{"ma": "KEM", "sl": 4000, "ten": X, "ncc": "A"}, {"ma": "KEM", "sl": 2000, "ten": Y, "ncc": "B"}], kho=(K1, K2))
	la("nhà của nhóm trước, rồi theo kho", [(d.supplier, _dong(d)) for d in don],
		[("A", [(K1, 4000, "r1")]), ("B", [(K1, 1000, "r1")]), ("B", [(K2, 1000, "r2")])])


@ca("v1142 thuế ước ở Gom theo đơn của từng kho: kho cần trong tháng 12 giữ 8%, kho cần tháng 1 tính 10%")
def _thue():
	han = datetime.date(2026, 12, 31)
	def tinh(*mon):
		g = gm.gom([{"ten": "D%d" % i, "phieu": "P%d" % i, "ma": m, "xin": 1, "ngay": n, "kho": k} for i, (m, n, k) in enumerate(mon)],
			{m: "NCC" for m, _n, _k in mon}, gia={m: 100000 for m, _n, _k in mon}, thue={m: 8 for m, _n, _k in mon})
		g = gm.doi_thue_theo_ngay(g, "2026-12-28", han)[0]
		return [m["thue"] for m in g["mon"]], g["tien_thue"]
	la("hai kho hai mức", tinh(("A", "2026-12-29", K1), ("B", "2027-01-02", K2)), ([8, 10], 18000))
	la("cùng kho thì theo ngày sớm nhất", tinh(("A", "2026-12-29", K1), ("B", "2027-01-02", K1)), ([8, 8], 16000))


@ca("v1142 thứ tự phiếu trên màn Gom đúng thứ tự chia hàng lúc chốt, kể cả tên dòng ngược thứ tự dòng (Codex PR 1129)")
def _thu_tu():
	d = [{"ten": "z", "phieu": "P1", "ma": "A", "xin": 5, "ngay": "2026-12-29", "kho": K1},
		{"ten": "a", "phieu": "P1", "ma": "A", "xin": 1, "ngay": "2026-12-29", "kho": K2},
		{"ten": "b", "phieu": "P0", "ma": "A", "xin": 2, "ngay": "2026-12-28", "kho": K2}]
	la("hai nơi một thứ tự", [[p["dong"] for p in gm.gom(d, {})[0]["mon"][0]["phieu"]], [x["ten"] for x in gm.xep_dong(d)]], [["b", "z", "a"]] * 2)
	with um.patch.object(gm, "_gan_con_lai", lambda r, cong_ty=None: d[:2]), um.patch.object(gm, "_da_duyet_chua_dat", lambda m, cong_ty=None: d[2:]), \
			um.patch.object(gm.frappe, "db", um.MagicMock()):
		la("dòng đã duyệt trước mà cần sớm thì cũng được chia trước", [x["ten"] for x in gm.dong_cho_gom()], ["b", "z", "a"])


@ca("v1142 bản in: đơn nhiều kho ghi kho dưới từng món, một kho thì không; chèn đúng một lần, mẫu lạ thì không đoán")
def _ban_in():
	d1, d2 = {"warehouse": K1}, {"warehouse": K2}
	la("nhiều kho", [im.vgb_kho_giao({"items": [d1, d2]}, x) for x in (d1, d2)], ["Giao: Kho giả 1", "Giao: Kho giả 2"])
	la("một kho, dòng thiếu kho", [im.vgb_kho_giao({"items": ds}, ds[-1]) for ds in ([d1, d1], [d1, d2, {}])], ["", ""])
	cu = "<td>{{ row.item_name }}{% if row.vgb_hang_mua %}<br><b>{{ row.vgb_hang_mua | e }}</b>{% endif %}</td>"
	moi = im.chen_kho_giao(cu)
	dung("có câu kho, còn tên hãng", im.DAU_KHO in moi and "vgb_hang_mua | e" in moi)
	la("chạy lại không đổi", im.chen_kho_giao(moi), moi)
	la("không thấy ô tên món", im.chen_kho_giao("<td>{{ row.item_code }}</td>"), None)
	hk = open(os.path.join(os.path.dirname(im.__file__), "hooks.py"), encoding="utf-8").read()
	dung("đăng ký hàm in", '"vagabond.in_don_mua.vgb_kho_giao"' in hk)


@ca("v1142 màn Gom: chip và câu xác nhận nói số kho, món gõ 0 không tính; nhiều đơn thì mở danh sách đơn mua")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "gom_theo_kho_1142.js")], capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-300:], r.returncode, 0)
