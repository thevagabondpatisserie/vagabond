"""v1217 tách phân hệ Bán hàng (anh Việt chốt 29/12/2026): ô Đơn hàng và Sales, ô Thu ngân POS.

Mở trang chủ thật bằng node (hanh_vi/tach_marketing_1101.js) với đúng vai của từng gói. Bảng chia ở
docs/nghiep-vu/tach-sales-thu-ngan-30-12-2026.md, chép tay lại ở đây để đổi nhầm bố cục là ca đỏ.
"""
import json
import os
import subprocess

from vagabond.danh_ba_o import bo_cuc
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tach_marketing_1101 import _goi, _mo

SALES = {
	"Đơn khách": ["HTK", "QLDT", "KBD", "EVT", "DDT", "TQV", "DATBAN", "KSK"],
	"Bánh sỉ": ["BSI", "BSIKH", "CN", "HDG"],
	"Tiền của khách": ["SODU", "PHHUY", "DTREO", "SOTANG"],
	"Menu và khuyến mãi": ["BTM", "KM"],
}
QUAY = {
	"Bán tại quầy": ["POS", "KBD", "DGQ", "DATBAN", "KSK", "OTP"],
	"Cuối ca, đối soát": ["BNTM", "DTREO", "DSCK", "PHHUY", "SODU", "SOTANG"],
}
CHUNG = {"KBD", "DATBAN", "KSK", "SODU", "PHHUY", "DTREO", "SOTANG"}


@ca("v1217 hai phân hệ Đơn hàng và Sales, Thu ngân POS xếp đúng bảng chia, đứng cạnh nhau, đủ 23 ô cũ")
def _():
	ds = [p["k"] for p in bo_cuc()]
	la("đứng cạnh nhau", ds[ds.index("BH"):ds.index("BH") + 2], ["BH", "TN"])
	p = {x["k"]: x for x in bo_cuc()}
	la("tên", [p["BH"]["ten"], p["TN"]["ten"]], ["Đơn hàng và Sales", "Thu ngân POS"])
	for k, bang in (("BH", SALES), ("TN", QUAY)):
		la(k + " theo nhóm", {n["t"]: n["keys"] for n in p[k]["nhom"]}, bang)
		la(k + " ô nào cũng nằm trong đúng một nhóm", sorted(p[k]["keys"]), sorted(x for n in bang.values() for x in n))
	la("ô dùng chung", set(p["BH"]["keys"]) & set(p["TN"]["keys"]), CHUNG)
	la("đủ ô cũ", len(set(p["BH"]["keys"]) | set(p["TN"]["keys"])), 23)


@ca("v1217 trang chủ thật: Sales và quầy thấy cả hai ô; Bếp, giao hàng, Marketing không thấy Thu ngân POS thừa; ô tìm không lặp")
def _():
	g = _goi()
	r = _mo(dict({k: g[k] for k in ("sales", "quay", "bep", "shipper", "marketing")}, khong_goi=[]))
	for k in ("sales", "quay"):
		dung(k + " có hai ô lớn cạnh nhau", "BH,TN" in ",".join(r[k]["luoi"]))
		dung(k + " Tính tiền chỉ ở Thu ngân POS", "POS" in r[k]["TN"] and "POS" not in r[k]["BH"])
	for k in ("bep", "shipper", "marketing", "khong_goi"):
		dung(k + " vẫn vào được Kiểm bánh", "KBD" in r[k]["BH"] and "BH" in r[k]["luoi"])
		dung(k + " không thấy Thu ngân POS chỉ có Kiểm bánh", "TN" not in r[k]["luoi"])
	for k in r:
		la(k + ": ô tìm không lặp", r[k]["timLap"], [])


@ca("v1217 địa chỉ cũ /phan-he-ban-hang vẫn mở phân hệ của Sales, /phan-he-thu-ngan-pos mở đúng các ô của quầy")
def _():
	v = _mo({"quay": {"vai": _goi()["quay"], "mo": ["phan-he-ban-hang", "phan-he-thu-ngan-pos"]}})["quay"]
	la("Sales", set(v["mo"]["phan-he-ban-hang"]), set(v["BH"]))
	la("Thu ngân", set(v["mo"]["phan-he-thu-ngan-pos"]), set(v["TN"]))


@ca("v1217 trang Kiểm bánh lùi về đúng phân hệ vừa mở, bấm qua thẻ Bánh mùa vẫn nhớ")
def _():
	tep = os.path.join(os.path.dirname(__file__), "hanh_vi", "kiem_banh_lui_1217.js")
	kq = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("chạy được: " + kq.stderr[-500:], kq.returncode == 0)
	s, b = ["/phan-he-ban-hang", None], ["/phan-he-thu-ngan-pos", "Về Thu ngân POS"]
	la("các lượt", json.loads(kq.stdout), {"tu_sales": s, "tu_quay": b, "quay_roi_the": b, "quay_roi_sales": s, "mo_thang": s, "khoa_bo_nho": b})
