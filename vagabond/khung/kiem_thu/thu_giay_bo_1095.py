"""v1095 Bộ giấy cân theo bánh ở màn In giấy cho bếp (anh Việt 27/12/2026). Dữ liệu GIẢ."""
import re

from vagabond import giay_bep_bo as b
from vagabond import giay_bep_thuan as g
from vagabond.khung.kiem_thu.nen import ca, dung, la

P, K = "Bếp Pastry", "Bếp Baker"


def _d(ma, ten, sl, dvt="Gram", kho=None, note=""):
	return {"ma": ma, "ten": ten, "sl": sl, "dvt": dvt, "sl_kho": sl if kho is None else kho, "note": note}


def _btp(ma, ten, me, bep, *dong):
	return {"ma": ma, "ten": ten, "me": me, "bep": bep, "dong": list(dong)}


def _du_lieu():
	"""Hoa (2 size, có bánh khuôn), Lá, Tart (Baker). Gel nằm trong Kem và Phủ. Kem: Hoa, Lá. Phủ: Hoa. Cốt: Hoa, do Baker làm."""
	gel, kem = "BTPB90001", "BTPB90002"
	btp = {x["ma"]: x for x in (
		_btp(gel, "Gel thử, gel nền", 600, P, _d("NVLT90001", "Nước", 500), _d("NVLT90002", "Bột gel", 100)),
		_btp(kem, "Cream thử, kem thử", 200, P, _d("NVLT90003", "Sữa", 180), _d(gel, "Gel thử, gel nền", 20)),
		_btp("BTPB90003", "Glaze thử, lớp phủ", 100, "", _d(gel, "Gel thử, gel nền", 0.05, "Kg", 50), _d("NVLT90004", "Trứng gà", 1.5, "Quả")),
		_btp("BTPB90004", "Sponge thử, cốt thử", 1000, K, _d("NVLT90005", "Bột mì, Bao 25 kg", 900)),
	)}
	cai = {"BTPB90207": {"ma": "BTPB90207", "me": 2, "dong": [_d("BTPB90004", "Sponge thử, cốt thử", 400), _d(kem, "Cream thử, kem thử", 100)]}}
	def banh(ma, ten, can, bep, *dong):
		return {"ma": ma, "ten": ten, "can": can, "bep": bep, "me": 1, "dvt": "Cái", "dong": list(dong)}
	mon = [
		banh("BAWC90016", "Bánh Hoa, size 16cm", 3, P, _d("BTPB90207", "BTP CAP2 Bánh Hoa Size 16", 1, "Cái"), _d("BTPB90003", "Glaze thử, lớp phủ", 30), _d("NVLT90006", "Lá bạc", 0.005)),
		banh("BAWC90012", "Bánh Hoa, size 12cm", 2, P, _d(kem, "Cream thử, kem thử", 50), _d("BTPB90003", "Glaze thử, lớp phủ", 10)),
		banh("BAWC90020", "Bánh <Lá>", 1, P, _d(kem, "Cream thử, kem thử", 40)),
		banh("BANU90001", "Tart thử", 4, K, _d("NVLT90007", "Quả mọng", 20)),
	]
	return mon, btp, cai


def _bang(mon, btp, cai):
	"""Bảng công thức như _ycsx đọc từ hệ thống: mọi mã, lượng theo đơn vị kho."""
	return {x["ma"]: {"me": x["me"], "dong": [{"ma": d["ma"], "sl": d["sl_kho"]} for d in x["dong"]]} for x in list(btp.values()) + list(cai.values()) + list(mon)}


def _soan(mon, btp, cai):
	return b.soan_bo(mon, btp, cai, _bang(mon, btp, cai))


def _luong(bo):
	return {k["ma"]: round(k["can"], 6) for x in bo for k in x["khoi"]}


def _khoa(bo):
	return [(x["bep"], x["ten"], [r["size"] for r in x["rap"]], [(k["ma"], round(k["can"], 3)) for k in x["khoi"]]) for x in bo]


@ca("v1095 tên bánh gộp mọi size, chữ size đọc đúng")
def _ho():
	la("tách size", [b.ho_banh(t) for t in ("Bánh Hoa, size 16cm", "Bánh Hoa Size 20", "BAWC90001 Bánh Hoa 2.0, size 10,5 cm", "Canelé thử", "", None)],
		[("Bánh Hoa", "16"), ("Bánh Hoa", "20"), ("Bánh Hoa 2.0", "10,5"), ("Canelé thử", ""), ("", ""), ("", "")])


@ca("v1095 gom bộ: từ 2 bánh cùng dùng thì vào Dùng chung, tách xấp theo bếp, đủ lượng, thứ cần trước đứng trước")
def _gom():
	mon, btp, cai = _du_lieu()
	bo = _soan(mon, btp, cai)
	# Kem: Hoa 3 x 50 (nửa khuôn) + 2 x 50, Lá 40. Phủ: 3 x 30 + 2 x 10. Gel: 290 x 0,1 + 110 x 0,5. Cốt: 3 x 200.
	la("các bộ theo thứ tự in", _khoa(bo), [
		(P, "Dùng chung", [], [("BTPB90001", 84.0), ("BTPB90002", 290.0)]),
		(P, "Bánh <Lá>", [""], []),
		(P, "Bánh Hoa", ["12", "16"], [("BTPB90003", 110.0)]),
		(K, "Bánh Hoa", [], [("BTPB90004", 600.0)]),
		(K, "Tart thử", [""], [])])
	la("bán thành phẩm chưa khai bếp theo bếp của bánh, ghi cho bánh nào", (bo[2]["khoi"][0]["ma"], bo[0]["khoi"][0]["cho"]), ("BTPB90003", ["Bánh <Lá>", "Bánh Hoa"]))
	so_kho, _ = g.bung_ycsx({m["ma"]: m["can"] for m in mon}, _bang(mon, btp, cai))
	la("lượng cần khớp Sổ kho máy soạn", _luong(bo), {m: round(v["can"], 6) for m, v in so_kho.items() if m in btp})
	mot = _soan([m for m in mon if m["ma"].startswith("BAWC9001")], btp, cai)
	la("chỉ chọn một bánh thì mọi thứ kẹp chung một bộ, không có bộ Dùng chung", _khoa(mot), [
		(P, "Bánh Hoa", ["12", "16"], [("BTPB90001", 80.0), ("BTPB90002", 250.0), ("BTPB90003", 110.0)]), (K, "Bánh Hoa", [], [("BTPB90004", 600.0)])])
	dat = _soan([dict(btp["BTPB90002"], can=500, dvt="Gram")], btp, cai)
	la("bán thành phẩm đặt thẳng trên phiếu cũng có bộ", _khoa(dat), [(P, "Cream thử, kem thử", [], [("BTPB90001", 50.0), ("BTPB90002", 500.0)])])
	btp["BTPB90001"]["dong"].append(_d("BTPB90002", "Cream thử, kem thử", 300))
	bo = _soan(mon, btp, cai)
	la("công thức gọi vòng vẫn dừng, không rơi mục nào", sorted(k["ma"] for x in bo for k in x["khoi"]), sorted(btp))
	dung("vẫn in được", b.html_bo(bo, "28/12/2026")[1] == 5)
	so_kho, _ = g.bung_ycsx({m["ma"]: m["can"] for m in mon}, _bang(mon, btp, cai))
	la("gọi vòng (300 gram kem trong gel) vẫn khớp Sổ kho (Codex #1077)", _luong(bo), {m: round(v["can"], 6) for m, v in so_kho.items() if m in btp})


@ca("v1095 ruột bánh mã NBTP được bung ra như BTP: Sổ kho và bộ theo bánh cùng đủ kem, cốt bên trong")
def _nbtp():
	mon, btp, cai = _du_lieu()
	ruot = dict(cai.pop("BTPB90207"), ma="NBTP90001")
	mon[0]["dong"][0]["ma"] = "NBTP90001"
	la("cốt 3 x 200, kem 3 x 50", [(m, round(v["can"], 3)) for m, v in sorted(g.bung_ycsx({mon[0]["ma"]: 3}, _bang(mon, btp, {"NBTP90001": ruot}))[0].items()) if m in ("BTPB90002", "BTPB90004")],
		[("BTPB90002", 150.0), ("BTPB90004", 600.0)])
	la("bộ theo bánh", _luong(_soan(mon[:1], btp, {"NBTP90001": ruot}))["BTPB90004"], 600.0)


@ca("v1095 giấy in: ô số nào cũng có đơn vị, đủ ô từng size, chỉ đúng chỗ lấy, lọc theo bếp")
def _giay():
	mon, btp, cai = _du_lieu()
	bo = _soan(mon, btp, cai)
	h, so = b.html_bo(bo, "28/12/2026")
	la("số tờ", (so, h.count('<div class="to">'), h.count("tờ 1/1 · nhận 28/12/2026")), (5, 5, 5))
	# Anh Việt 27/12/2026: số cái phải có ô từng size, đơn vị in sẵn đi kèm để bếp không ghi sai.
	for z in g.CAC_SIZE:
		la("ô size %s có chữ cái" % z, h.count('<td>Size %s<span class="dvr">cái</span></td>' % z), 4)
	la("size khác, không theo size cũng có chữ cái", (len(re.findall(r'Size khác: \.+<span class="dvr">cái</span>', h)), h.count('Không theo size<span class="dvr">cái</span>')), (4, 4))
	la("mẻ, bỏ đi, dùng được có đơn vị", (h.count('Làm mấy mẻ<span class="dvr">mẻ</span>'), h.count('Phần bỏ đi<span class="dvr">gram</span>'),
		len(re.findall(r'★ Phần dùng được, BỎ TRỐNG LÀ PHẢI CÂN LẠI <small>[^<]*</small><span class="dvr">gram</span>', h))), (4, 4, 4))
	dung("không còn ô ghi gộp số cái với size", "Ra mấy cái" not in h)
	dong = re.findall(r'<tr(?: class="cum")?><td class="stt">.*?</tr>', h)
	dung("mỗi dòng cân đều có đơn vị in sẵn", len(dong) > 15 and all('<span class="dvr">' in x for x in dong))
	dung("trứng ghi quả", "1,5 quả</td><td><span class=\"dvr\">quả</span>" in h)
	dung("chỉ chỗ lấy", all(c in h for c in ("<b>bộ Dùng chung, mục B</b>", "<b>mục A tờ này</b>", "<b>bộ Bánh Hoa, mục A, Bếp Baker làm</b>", "(bộ Dùng chung, mục A)")))
	dung("xấp Baker ghi làm cho bánh nào", "PHẦN BẾP BAKER LÀM CHO BÁNH" in h)
	dung("số rất nhỏ không in thành 0", "0,005 gram" in h)
	# Anh Việt 27/12/2026: "Không cần cột 2 cái. Vẫn giữ mẫu trước đó." Hoa size 16 cần 3 cái, lớp phủ 30 gram một cái.
	la("chỉ có cột cho 1 cái, không cột nhân sẵn", (sorted(set(re.findall(r"<th[^>]*>(Cho [^<]*)</th>", h))), "90 gram" in re.findall(r">([0-9.,]+ gram)<", h)), (["Cho 1 cái"], False))
	la("số bánh cần làm vẫn ở đầu mục, cột cân nhắc ghi tổng", (h.count("Phiếu yêu cầu: 3 cái"), h.count("Cân lấy ra thật<small>tổng cả số bánh làm</small>")), (1, 4))
	dung("bánh khuôn đã mở, có ô ghi số cái lấy sẵn", "Bánh Hoa Size 16, gồm:" in h and "CAP2" not in h)
	dung("thoát tên", "Bánh &lt;Lá&gt;" in h and "<Lá>" not in h and "BÁNH &lt;LÁ&gt;" in h)
	dung("nhắc số bánh vẫn ghi Sổ lệnh sản xuất", "Số bánh làm ra vẫn ghi ở Sổ lệnh sản xuất" in h)
	dung("không gạch dài", "\u2014" not in h and "\u2013" not in h)
	h2, so2 = b.html_bo(bo, "28/12/2026", K)
	la("lọc Bếp Baker", (so2, "BẾP PASTRY" in h2, "BTPB90004" in h2), (2, False, True))
	la("bếp không có phần nào", b.html_bo(bo, "28/12/2026", "Bếp Lab")[1], 0)
	con = _d("BTPB90099", "Kem chưa có công thức", 5)
	mon[2]["dong"].append(con)
	dung("bán thành phẩm chưa có công thức được ghi rõ", "chưa có công thức" in b.html_bo(_soan(mon, btp, cai), "x")[0])


@ca("v1095 chia tờ: không rơi, không lặp khối, thứ cần trước không nằm sau, khối quá cao vẫn in")
def _chia():
	khoi = [{"ma": "BTPB9%04d" % i, "ten": "Kem %d" % i, "me": 1, "can": 1, "cho": ["A"],
		"dong": [_d("NVLT9%04d" % j, "Thứ %d" % j, 1) for j in range(50 if i == 5 else 3 + i % 9)] + ([_d("BTPB9%04d" % (i - 1), "Kem", 1)] if i % 3 else [])} for i in range(40)]
	bo = {"bep": P, "ten": "Bánh", "chung": 0, "rap": [], "khoi": khoi}
	to = b.chia_to(bo)
	la("đủ 40 khối, không lặp", sorted(k["ma"] for t in to for _l, k in t), sorted(k["ma"] for k in khoi))
	thu = {k["ma"]: i for i, k in enumerate(k for t in to for _l, k in t)}
	la("thứ cần tới đứng trước", [k["ma"] for k in khoi for d in k["dong"] if d["ma"] in thu and thu[d["ma"]] > thu[k["ma"]]], [])
	la("mục không trùng", len({k["chu"] for k in khoi}), 40)
	dung("tờ nào nhiều khối cũng vừa khổ giấy", all(b.CAO_DAU + sum(b._cao_khoi(k) for _l, k in t) <= b.CAO_TO for t in to if len(t) > 1))


@ca("v1095 danh sách trên màn: mỗi bánh một dòng, đủ mã các size, đủ bếp có phần làm")
def _tom_tat():
	mon, btp, cai = _du_lieu()
	la("ba bánh", [(x["ten"], x["ma"], x["cac_ma"], x["size"], x["bep"]) for x in b.tom_tat_bo(mon, _soan(mon, btp, cai))], [
		("Bánh <Lá>", "BAWC90020", ["BAWC90020"], "1 cái", [P]),
		("Bánh Hoa", "BAWC90012", ["BAWC90012", "BAWC90016"], "Size 12: 2 cái, Size 16: 3 cái", [P, K]),
		("Tart thử", "BANU90001", ["BANU90001"], "4 cái", [K])])
	la("ngày trống", b.tom_tat_bo([], b.soan_bo([], {}, {}, {})), [])


@ca("v1118 ảnh món ở góc tờ bộ bánh và phiếu thành phẩm, thiếu ảnh thì tờ như cũ")
def _anh():
	mon, btp, cai = _du_lieu()
	mon[1]["anh"] = '/files/hoa "thu".jpg'
	mon[2]["anh"] = "/private/files/la.jpg"
	bo = _soan(mon, btp, cai)
	la("size nào có ảnh thì cả bộ dùng ảnh đó, Dùng chung không có ảnh", {(x["ten"], bool(x["chung"])): x["anh"] for x in bo if x["anh"]},
		{("Bánh Hoa", False): '/files/hoa "thu".jpg', ("Bánh <Lá>", False): "/private/files/la.jpg"})
	h, so = b.html_bo(bo, "01/01/2096")
	so_hoa = sum(len(b.chia_to(x)) for x in bo if x["ten"] == "Bánh Hoa" and not x["chung"])
	la("mỗi tờ của Bánh Hoa một ảnh, địa chỉ được thoát, ảnh riêng tư không in", re.findall(r'class="anhmon" src="([^"]*)"', h), ["/files/hoa &quot;thu&quot;.jpg"] * so_hoa)
	la("thêm ảnh không thêm tờ", so, b.html_bo([dict(x, anh="") for x in bo], "01/01/2096")[1])
	tp = {"ma": "BAWC90016", "ten": "Bánh Hoa", "tp": 1, "bom": "BOM-GIA", "me": 1, "dvt": "Cái", "dong": []}
	la("phiếu thành phẩm: có ảnh, thiếu ảnh, địa chỉ lạ", [g.html_can_me_in_san([dict(tp, anh=a)], 1).count("<img") for a in ("https://anh.example/a.jpg", None, "javascript:alert(1)")], [1, 0, 0])
	la("chữ đầu phiếu còn nguyên khi có ảnh", [g.html_can_me_in_san([dict(tp, anh=a)], 1).count("<h1>Bánh Hoa</h1>") for a in ("/files/a.jpg", "")], [1, 1])
