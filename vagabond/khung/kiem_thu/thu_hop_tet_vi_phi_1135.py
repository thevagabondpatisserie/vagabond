# -*- coding: utf-8 -*-
"""v1135 (anh Việt 28/12/2026): trang hộp Tết và chữ cam đổi sang xanh Robin.

Ca chốt: mức miễn phí giao theo số hộp ở máy chủ và trang khách ra cùng kết quả; thẻ vị thiếu hình thì giữ danh sách
chữ; mô tả giữ dấu xuống dòng; dữ liệu Google đủ ảnh, vị, giá, tình trạng; không còn chữ cam. Dữ liệu GIẢ."""
import datetime
import json
import random
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import banh_web as bw  # noqa: E402
from vagabond import don_web as dw  # noqa: E402
from vagabond import google_merchant as gm  # noqa: E402
from vagabond import in_san_web as isw  # noqa: E402
from vagabond import mien_phi_km as mp  # noqa: E402
from vagabond.patches import v1135_hop_tet_sau_vi_phi_giao as V  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
HOP = {"ma": "HOP", "tu": 5, "ten": "Hộp Thử", "km": 7}
GIA = {"HOP": 820000, "BANH": 500000}


def _don(hop, banh):
	return [x for x in ({"variation_id": "HOP", "quantity": hop}, {"variation_id": "BANH", "quantity": banh}) if x["quantity"]]


def _phi(hop, banh, giam=0, km=3, mp_hop=HOP, tu_lay=False, nguong=1000000):
	dong = _don(hop, banh)
	tien = hop * GIA["HOP"] + banh * GIA["BANH"]
	du, xet = mp.xet_hop(tien, giam, dong, GIA, mp_hop)
	return dw.quyet_phi_giao(xet, nguong, tu_lay, mp.gan_co({"ok": 1, "total_fee": 42000, "km_thang": km}, 7), du)["phi_khach"]


@ca("v1135 phí giao: 4 hộp tính phí, 5 hộp miễn; ngoài 7 km tính phí; đơn lẫn đủ một trong hai mức; tiền hộp không cộng vào mức bánh thường")
def _():
	la("4 và 5 hộp", (_phi(4, 0), _phi(5, 0)), (42000, 0))
	la("5 hộp ngoài 7 km", _phi(5, 0, km=7.5), 42000)
	la("4 hộp thêm một bánh 500.000", _phi(4, 1), 42000)
	la("1 hộp, bánh thường đúng 1.000.000", _phi(1, 2), 0)
	la("chỉ bánh thường như cũ", (_phi(0, 1), _phi(0, 2)), (42000, 0))
	la("tắt mức tiền thì 5 hộp vẫn miễn", (_phi(5, 0, nguong=0), _phi(0, 9, nguong=0)), (0, 42000))
	la("mùa không khai mức: tính theo tổng tiền như trước", _phi(2, 0, mp_hop=None), 0)
	la("ưu đãi chia theo tiền: bánh thường 1.000.000 còn dưới mức", _phi(1, 2, giam=182000), 42000)


@ca("v1135 máy chủ và trang khách cùng một kết quả trên 300 giỏ ngẫu nhiên")
def _():
	r = random.Random(1135)
	ca_thu = [(r.randint(0, 7), r.randint(0, 4), r.choice([0, 0, 50000, 123457])) for _ in range(300)]
	ca_thu = [(h, b, g if h + b else 0) for h, b, g in ca_thu]
	py = []
	for h, b, g in ca_thu:
		du, xet = mp.xet_hop(h * GIA["HOP"] + b * GIA["BANH"], g, _don(h, b), GIA, HOP)
		py.append([du, xet])
	ma = ("import {xetMienPhi} from './vagabond/public/web_vue/kho/thuan.js'; const H=%s; console.log(JSON.stringify(%s.map(([h,b,g])=>{"
		"const x=xetMienPhi(h*820000+b*500000,g,[{id:'HOP',qty:h,price:820000},{id:'BANH',qty:b,price:500000}],H); return [x.duHop,x.tien];})))") % (json.dumps(HOP), json.dumps(ca_thu))
	k = subprocess.run(["node", "--input-type=module", "-e", ma], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được: " + k.stderr[-300:], k.returncode, 0)
	la("cùng kết quả", json.loads(k.stdout), py)


@ca("v1135 khai mức ở Mùa vụ: thiếu ô thì báo, trống cả ba thì tắt, mã ngoài mùa thì báo")
def _():
	la("trống", (mp.loi_khai_hop("", 0, "", []), mp.hop_cua_mua({}, 7), mp.hop_cua_mua(None, 7)), ("", None, None))
	dung("thiếu số", "điền đủ" in mp.loi_khai_hop("HOP", 0, "Hộp", ["HOP"]))
	dung("mã lạ", "chưa có trong bảng" in mp.loi_khai_hop("LA", 5, "Hộp", ["HOP"]))
	la("đủ", (mp.loi_khai_hop("HOP", 5, "Hộp", ["HOP"]), mp.hop_cua_mua({"mp_ma_hang": "HOP", "mp_tu_so": 5, "mp_ten": " Hộp  Thử "}, 7)), ("", HOP))
	t = lambda k, md, thay=None: md.format(**(thay or {}))  # noqa: E731
	la("câu", (mp.cau_hop(HOP, t), mp.cau_hop(dict(HOP, km=0), t)), ("Hộp Thử: miễn phí giao nội thành từ 5 hộp, trong bán kính 7 km.", "Hộp Thử: miễn phí giao nội thành từ 5 hộp."))


@ca("v1135 thẻ vị: giữ dấu cách dính, thiếu tên hay hình thì trang giữ danh sách chữ, cửa Lưu bánh báo đúng thẻ; hình ngoài site bị từ chối")
def _():
	a = {"ten": " Bánh  Mãng\u00a0Cầu ", "luong": "2 bánh", "mo_ta": "", "anh": "/files/a.webp"}
	la("đọc", bw.doc_vi(json.dumps([a])), [{"ten": "Bánh Mãng\u00a0Cầu", "luong": "2 bánh", "mo_ta": "", "anh": "/files/a.webp"}])
	la("vỏ và nhân hai dòng giữ hai dòng, tên một dòng", [(x["ten"], x["mo_ta"]) for x in bw.doc_vi(json.dumps([dict(a, ten="Bánh\nThử", mo_ta=" Vỏ  xám \r\n\nNhân thử ")]))], [("Bánh Thử", "Vỏ xám\nNhân thử")])
	la("dữ liệu Google nối hai dòng bằng dấu phẩy", gm.gop_mon([[{"ma": "A", "ten": "A", "anh": "/files/a.jpg", "gia": 1, "vi": [dict(a, mo_ta="Vỏ xám\nNhân thử")]}]])[0]["vi"][0]["chu"], "2 bánh. Vỏ xám, Nhân thử")
	for xau in (None, "", "{", "[1]", json.dumps([a, dict(a, anh="")]), json.dumps([dict(a, ten=" ")]), json.dumps([dict(a, anh="https://vi-du.test/a.png")])):
		la("hỏng hay thiếu: %r" % (xau or "")[:20], bw.doc_vi(xau), [])
	nem("thiếu hình", lambda: bw.chuan_vi([a, dict(a, anh="")]))
	nem("quá 12 thẻ", lambda: bw.chuan_vi([a] * 13))
	nem("chữ quá dài", lambda: bw.chuan_vi([dict(a, mo_ta="a" * 161)]))
	la("bỏ hết thẻ được", bw.chuan_vi([]), [])
	la("sáu thẻ của bản vá qua được cửa Lưu", len(bw.chuan_vi(V.VI)), 6)
	dung("đủ sáu tệp hình", all((GOC / "vagabond/public" / x["anh"].replace("/assets/vagabond/", "")).is_file() for x in V.VI))
	la("mô tả giữ xuống dòng", bw.giu_dong("Một.\r\nHai  chữ.\n\n\n\nBa.\n"), "Một.\nHai chữ.\n\nBa.")


@ca("v1135 dữ liệu Google của hộp: đủ ảnh, các vị, giá, tình trạng còn và hết hàng")
def _():
	d = {"mon": [{"ma": "HOP", "ten": "Hộp Thử", "gia": 820000, "anh": "/files/1.jpg", "het": 0}],
		"nhom": [{"khoa": "hop-thu", "anhs": ["/files/%d.jpg" % i for i in range(1, 6)], "vi_hinh": bw.doc_vi(V.VI), "sizes": [{"ma": "HOP"}]}]}
	x = gm.product_ld(gm.gop_mon([gm.mon_theo_mua(d)])[0])
	la("năm ảnh đúng thứ tự, link đầy đủ", x["image"], [gm.GOC + "/files/%d.jpg" % i for i in range(1, 6)])
	la("sáu vị", [p["name"] for p in x["additionalProperty"]][:3], ["Bánh Dứa Truyền Thống", "Bánh Xoài Me", "Bánh Mãng Cầu Dâu Dẻo"])
	la("chữ vị", x["additionalProperty"][5]["value"], "1 bánh, 40 g. Nhân dâu tằm và mứt vỏ cam nhà làm")
	la("giá, tình trạng", (x["offers"]["price"], x["offers"]["availability"]), ("820000", "https://schema.org/InStock"))
	d["mon"][0]["het"] = 1
	x = gm.product_ld(gm.gop_mon([gm.mon_theo_mua(d)])[0])
	la("hết hàng", x["offers"]["availability"], "https://schema.org/OutOfStock")


def _mua(**them):
	"""Kết quả hang_theo_mua giả: một hộp khai đủ nội dung như trang đặt bánh."""
	g = {"khoa": "hop-thu", "ten": 'Hộp Thử "Mới"', "gop": 1, "loai": "panettone", "anhs": ["/files/%d.jpg" % i for i in range(1, 6)], "mo_ta": "Dòng một.\n\nDòng <hai>.",
		"vi_hinh": bw.doc_vi(V.VI), "di_ung": "Sữa", "bao_quan": "Nơi khô ráo", "sizes": [{"ma": "HOP", "gia": 820000}]}
	g.update(them)
	return {"co": 1, "den_ngay": "2027-02-01", "luat": {"panettone": {"truoc": 3, "thu": [2, 4, 6]}}, "mien_phi_hop": HOP, "nhom": [g],
		"mon": [{"ma": z["ma"], "ten": "Tên kế toán " + z["ma"], "gia": z["gia"], "anh": "/files/%s.jpg" % z["ma"], "het": 0, "ruot": "2 x Bánh"} for z in g["sizes"]]}


def _ds(d):
	return gm.gop_mon([[dict(m, tieu_de_gg="Tiêu đề Google", duong="hop-thu") if m["ma"] == "HOP" else m for m in gm.mon_theo_mua(d)]])


@ca("v1339 trang /mon của hộp: tên, 5 ảnh, 6 thẻ vị, lịch nhận, miễn phí giao lấy cùng nguồn và cùng câu với trang đặt bánh")
def _():
	d = _mua()
	m = _ds(d)[0]
	la("tên theo Nhóm trên web; tiêu đề Google, đường trang, nút đặt giữ nguyên", (m["ten"], gm.tieu_de_trang(m), gm.duong_cua(m, ""), gm.duong_sach(gm.duong_dat(m))),
		('Hộp Thử "Mới"', "Tiêu đề Google", "/mon/hop-thu", "/in-season/HOP"))
	la("mô tả gửi Google như cũ, không lẫn mô tả có câu ưu đãi", (m["mo_ta"], "Dòng một" in gm.xml_tep([m]), "Dòng một" in gm.json_ld(m)), ("2 x Bánh", False, False))
	bay = datetime.datetime(2027, 1, 1, 9)
	k = isw.khoi_trang_mon(m, {}, bay)
	dat = isw.html_mua_chi_tiet(d, {}, "hop-thu", bay)
	la("năm ảnh, năm nút ảnh nhỏ", (k["cac_anh"], k["dai_anh"].count("<button")), (["/files/%d.jpg" % i for i in range(1, 6)], 5))
	la("sáu thẻ vị có hình", k["khoi_vi"].count('class="vi-the"'), 6)
	dung("thẻ vị y như trang đặt bánh", isw.html_the_vi(bw.doc_vi(V.VI), lambda kh, md, *a: md) in k["khoi_vi"] and isw.html_the_vi(bw.doc_vi(V.VI), lambda kh, md, *a: md) in dat)
	for c in ("Lịch nhận bánh: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày.", "Hộp Thử: miễn phí giao nội thành từ 5 hộp, trong bán kính 7 km."):
		dung("cùng câu hai trang: " + c, c in k["khoi_lich"] and c in dat)
	dung("hạn nhận đặt", "Nhận đặt tới hết 01/02" in k["khoi_lich"])
	la("tên trong ngoặc kép không bị cắt đôi", gm.giu_cum('Hộp Thử "Một hai"'), 'Hộp Thử "Một\u00a0hai"')
	la("mô tả thoát HTML, giữ xuống dòng", k["mo_ta"], "Dòng một.\n\nDòng &lt;hai&gt;.")


@ca("v1339 trang /mon của bánh khác không hứa nhầm: mã khác mã miễn phí thì không có câu miễn phí, thẻ gộp nhiều size giữ tên và ảnh riêng, bánh không có nội dung thì trang như cũ")
def _():
	d = _mua(sizes=[{"ma": "HOP", "gia": 820000}, {"ma": "NHO", "gia": 300000}])
	nho = gm.tim(_ds(d), "NHO")
	k = isw.khoi_trang_mon(nho, {})
	la("tên riêng của size", nho["ten"], "Tên kế toán NHO")
	la("ảnh của size đứng đầu, tối đa năm", (k["cac_anh"][0], len(k["cac_anh"])), ("/files/NHO.jpg", 5))
	dung("không có câu miễn phí của mã khác", "miễn phí" not in k["khoi_lich"] and "Lịch nhận" in k["khoi_lich"])
	la("tên nhóm chưa đặt: giữ tên món", _ds(_mua(gop=0))[0]["ten"], "Tên kế toán HOP")
	tron = gm.gop_mon([[{"ma": "B", "ten": "Bánh Trơn", "mo_ta": "Chữ cũ", "anh": "/files/b.jpg", "gia": 1000}]])[0]
	for x in (tron, {kh: v for kh, v in tron.items() if kh != "web"}):
		k = isw.khoi_trang_mon(x, {})
		la("trang như cũ, kể cả bộ nhớ đệm bản trước", (k["cac_anh"], k["dai_anh"], k["khoi_lich"], k["khoi_vi"], k["mo_ta"]), ([], "", "", "", "Chữ cũ"))


@ca("v1339 Codex #1418: thẻ Bánh chỉ có một ảnh thì trang /mon vẫn dùng ảnh đó; bánh loại Khác không có lịch nhận vẫn hiện hạn nhận đặt của mùa")
def _():
	d = _mua(anhs=["/files/marketing.jpg"], anh="/files/marketing.jpg", loai="")
	k = isw.khoi_trang_mon(gm.tim(_ds(d), "HOP"), {}, datetime.datetime(2027, 1, 1))
	la("một ảnh biên tập, không dải ảnh nhỏ", (k["cac_anh"], k["dai_anh"]), (["/files/marketing.jpg"], ""))
	dung("loại Khác: có hạn nhận đặt, không có lịch nhận", "Nhận đặt tới hết 01/02" in k["khoi_lich"] and "Lịch nhận bánh" not in k["khoi_lich"])


# Chữ cam còn được dùng: trạng thái, lỗi, nhắc hạn và nhãn nhỏ. Không có tên bánh hay tiêu đề.
CAM_DUOC = {".td-tren", ".gb-dau.gb-nhac b", ".loi", ".trang-thai-don.vang", ".vang", ".td-dau span:first-child"}


@ca("v1135 anh Việt 28/12/2026: tên bánh và tiêu đề trên nền đen là xanh Robin, chữ cam chỉ còn ở trạng thái và lời nhắc")
def _():
	for f in ("web_vue/banh/banh.css", "web_order/thanh-vien.css"):
		css = (GOC / "vagabond/public" / f).read_text(encoding="utf-8")
		cam = {s.strip() for s, than in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if re.search(r"(?<![-\w])color:\s*(?:var\(--amber\)|#db7e2a)", than, re.I)}
		la(f, sorted(cam - CAM_DUOC), [])
	la("bản in sẵn", re.findall(r"(?<![-\w])color[:\"\s]+var\(--amber\)", (GOC / "vagabond/in_san_web.py").read_text(encoding="utf-8")), [])
	dung("bản in sẵn có thẻ vị", 'class="vi-the"' in isw.html_the_vi(bw.doc_vi(V.VI), lambda k, md, *a: md))
