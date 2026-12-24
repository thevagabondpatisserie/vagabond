"""v989 Tờ giấy Hướng dẫn chế biến: in sẵn, nhân theo mẻ lớn, đọc lại tờ và chặn tờ thiếu ô.

Chốt điều Codex chỉ ở #969: ô trống khác Không áp dụng; hạn dùng đọc từ ảnh không tự lên tem;
nhân mẻ phải quy đơn vị và chia cho lượng đầu ra công thức; chỉ so tỷ lệ dòng tương đương thật.
Dữ liệu giả.
"""
import copy
import json
import os
import subprocess
import tempfile

from vagabond import an_toan_mon as A
from vagabond import giay_huong_dan as G
from vagabond import me_lon as M
from vagabond import nhap_to_giay as N
from vagabond.khung.kiem_thu.nen import ca, dung, la

CT = {"bom": "BOM-BTPB90001-001", "ma": "BTPB90001", "ten": "BTP Mousse thử", "me": 1000, "dvt": "Gram", "dong": [
	{"ma": "NVLT90001", "ten": "Purée thử, Thùng 10 kg", "sl": 420, "dvt": "Gram", "note": ""},
	{"ma": "NVLT90002", "ten": "Đường thử, Bao 50 kg", "sl": 80, "dvt": "Gram", "note": "rây <mịn>"},
	{"ma": "NVLT90003", "ten": "Gelatin thử", "sl": 12, "dvt": "Gram", "note": ""}]}
TO = {"bom": CT["bom"], "nguoi_ghi": "Bếp A", "bep_truong": "Bếp trưởng B",
	"me": {"lay_ra": "2560", "bo_di": 0, "dung_duoc": 2500, "ra_chu": "10 khuôn size 16"},
	"nguyen_lieu": [{"so": 1, "can": 2100}, {"so": 2, "can": 400}, {"so": 3, "can": 60}],
	"moc": "hoan_thien", "bao_quan": "mat",
	"chang": {"chinh": {"gio": 48, "ngay": 2, "le": 0}, "trung_bay": -1, "dong": 0, "sau_ra_dong": 0, "ngoai_tu": 2, "ngon_nhat": 0, "mo_hop": 0},
	"dung": ["hop_nap"], "khach": "khong", "vet": "khong", "an_kieng": ["gelatin"], "ra_dong": "khong", "cap_dong_lai": False,
	"buoc": [{"cho_vao": [1, 2], "lam": "Nấu", "phut": 8, "do": "60", "xong": "đường tan"},
		{"cho_vao": [3], "lam": "Khuấy", "phut": 2, "do": "-", "xong": "-"}],
	"tg": {"chuan_bi": 10, "lam": 20, "nghi": 0}, "dung_cu": "nồi", "do": {"brix": [22, "24,5"]}, "nhin": [], "xu_ly": ["Làm lại"]}


def _to(**sua):
	t = copy.deepcopy(TO)
	t.update(sua)
	return t


@ca("v989 tờ in: đủ nguyên liệu, đánh số liền, mọi mặt mang mã món và số công thức, số mặt luôn chẵn")
def _in():
	for n, mat in ((0, 2), (3, 2), (10, 2), (11, 4), (38, 4), (39, 6), (60, 6)):
		m = dict(CT, dong=[{"ma": "NVLT9%04d" % i, "ten": "Nguyên liệu thử %d" % i, "sl": i, "dvt": "Gram"} for i in range(1, n + 1)])
		ds = G.cac_mat(m)
		la("%d nguyên liệu: số mặt" % n, len(ds), mat)
		h = "".join(ds)
		la("%d nguyên liệu: in đủ, mỗi dòng một lần" % n, [h.count(">Nguyên liệu thử %d<" % i) for i in range(1, n + 1)], [1] * n)
		# Chuỗi dòng nguyên liệu qua các mặt phải đánh số 1, 2, 3... không trùng, không hụt.
		bang = "".join(x.split('<table class="nl">', 1)[1].split("</table>", 1)[0] for x in ds if '<table class="nl">' in x)
		so = [int(x.split("<", 1)[0]) for x in bang.split('<td class="stt">')[1:]]
		la("%d nguyên liệu: số thứ tự liền" % n, so, list(range(1, len(so) + 1)))
		dung("%d nguyên liệu: còn ít nhất 2 dòng ghi thêm" % n, len(so) >= n + 2)
		dung("mọi mặt có mã và công thức", all(">BTPB90001<" in x and CT["bom"] in x for x in ds))
	# Tên song ngữ (v994) dài thì thu chữ, tên ngắn giữ cỡ; bán thành phẩm in cả tên Việt kèm mã.
	h = "".join(G.cac_mat(dict(CT, dong=[{"ma": "BTPB90002", "ten": "Raspberry thử mousse, mousse phô mai mâm xôi thử", "sl": 5, "dvt": "Gram"},
		{"ma": "BTPB90003", "ten": "Gel thử, gel mâm xôi", "sl": 5, "dvt": "Gram"}])))
	dung("tên dài thu chữ", '<td class="dai">Raspberry thử mousse, mousse phô mai mâm xôi thử <small>(BTPB90002)</small>' in h)
	dung("tên ngắn giữ cỡ, có tên Việt", '<td>Gel thử, gel mâm xôi <small>(BTPB90003)</small>' in h)
	h = G.html_huong_dan([CT, {}])
	la("gọi in một lần", h.count("window.print()"), 1)
	dung("chữ được thoát, ghi chú công thức in sẵn", "rây &lt;mịn&gt;" in h and "<mịn>" not in h)
	dung("cỡ mẻ công thức ghi ở đầu cột", "cho 1.000 gram" in h)
	dung("không gạch dài, in đen trắng", "\u2014" not in h and "\u2013" not in h and G._CSS_DEN_TRANG in h)


@ca("v989 tờ in: mọi lựa chọn của app có trên tờ; chặng nào cũng có ô Không áp dụng trừ hạn chính")
def _lua_chon():
	dm = A.danh_muc()
	h = "".join(G.cac_mat(CT))
	for k in ("moc", "bao_quan", "dung", "khach", "ra_dong_o", "an_kieng"):
		la("nhóm %s đủ ô" % k, [x["ten"] for x in dm[k] if "<i></i>%s</span>" % x["ten"] not in h], [])
	la("số đo đủ dòng", [x["ten"] for x in dm["so_do"] if x["ten"] not in h], [])
	la("dị ứng đủ ô lẫn vết", [x["ten"] for x in dm["di_ung"] if "<i></i>%s</span>" % x["ten"].split(" (")[0] not in h], [])
	la("ô Không áp dụng", h.count("<i></i>Không áp dụng</span>"), len(dm["chang"]) - 1)
	la("ba chặng ghi hai lần", h.count("bằng <span"), len(G.CHANG_HAI_LAN))


@ca("v989 mẻ lớn: hệ số quy Kg với Gram, chia cho lượng đầu ra công thức; gram với cái thì không đoán")
def _he_so():
	la("5000 Gram trên công thức 1 Kg là 5 lần, không phải 5000", M.he_so_me(5000, "Gram", 1, "Kg"), 5.0)
	la("cùng đơn vị chia lượng đầu ra", M.he_so_me("6000", "gram", 1000, "Gram"), 6.0)
	la("cái với cái", M.he_so_me(24, "Cái", 2, "cái"), 12.0)
	for ten, a in (("gram với cái", (6000, "Gram", 1, "Cái")), ("thiếu đơn vị", (6000, "", 1000, "Gram")),
			("mẻ 0", (0, "Gram", 1000, "Gram")), ("công thức 0", (10, "Gram", 0, "Gram")), ("mẻ chữ", ("abc", "Gram", 1000, "Gram"))):
		try:
			M.he_so_me(*a)
			dung(ten + " phải báo", False)
		except ValueError as e:
			dung(ten + " báo việc cần làm", str(e).endswith("."))
	d = M.nhan_dong([{"ma": "A", "ten": "Trứng", "sl": 0.5, "dvt": "Quả", "note": "lòng trắng"}], 6)[0]
	la("giữ đơn vị từng dòng", (d["so_luong"], d["dvt"], d["ghi_chu"]), (3.0, "Quả", "lòng trắng"))


@ca("v989 so tỷ lệ: chỉ dòng tương đương; dưới 5% hoặc trong 1 gram bỏ qua; dòng tách từ, trùng mã, khác họ đơn vị không báo")
def _lech():
	ct = [{"ma": "A", "sl": 80, "dvt": "Gram"}, {"ma": "B", "sl": 2, "dvt": "Gram"}, {"ma": "C", "sl": 3, "dvt": "Quả"},
		{"ma": "D", "sl": 1, "dvt": "Kg"}, {"ma": "E", "sl": 10, "dvt": "Gram"}, {"ma": "E", "sl": 20, "dvt": "Gram"}]
	def so(ma, sl, dvt="Gram", tach=""):
		return [(x["dung"], x["phan_tram"]) for x in M.lech_ty_le([{"ma_hang": ma, "ten": ma, "so_luong": sl, "dvt": dvt, "tach_tu": tach}], ct, 6)]
	la("540 so với 480", so("A", 540), [(480.0, 12)])
	la("ít hơn cũng báo", so("A", 400), [(480.0, -17)])
	la("đúng 5% không báo", so("A", 504), [])
	la("ghi 0 là lệch hẳn", so("A", 0), [(480.0, -100)])
	la("lệch 1 gram là sai số cân", so("B", 13), [])
	la("lệch 2 gram thì báo", so("B", 14), [(12.0, 17)])
	la("Kg với Gram so được", so("D", 6000), [])
	la("quả với gram không so", so("C", 500), [])
	la("dòng tách từ không so", so("C", 9, "Quả", "từ 3 quả"), [])
	la("mã có hai dòng trên công thức không so", so("E", 999), [])
	la("dòng không mã không so", M.lech_ty_le([{"ten": "x", "so_luong": 5}], ct, 6), [])


@ca("v989 đọc tờ: tờ đủ ô thì hết thiếu, ra bản Nháp theo mẻ lớn, lệch tỷ lệ báo riêng")
def _doc_du():
	kq = N.soat_to(TO, CT)
	la("không thiếu", kq["thieu"], [])
	hd = kq["huong_dan"]
	la("mẻ lớn", (hd["me_chuan"], hd["dvt_me"], hd["trang_thai"], hd["bom_soan_theo"]), (2500.0, "Gram", "Nháp", CT["bom"]))
	la("định lượng là số bếp cân", [(d["ma_hang"], d["so_luong"]) for d in hd["dinh_luong"]], [("NVLT90001", 2100.0), ("NVLT90002", 400.0), ("NVLT90003", 60.0)])
	la("ba dòng gấp đôi tỷ lệ công thức đều báo", [x["phan_tram"] for x in kq["lech"]], [100, 100, 100])
	la("gạch ngang thành trống", (hd["buoc"][1]["nhiet_do"], hd["buoc"][1]["ghi_chu"]), ("", ""))
	la("bước mang số và tên nguyên liệu, rồi cách làm", hd["buoc"][0]["mo_ta"], "Cho vào: 1. Purée thử, Thùng 10 kg; 2. Đường thử, Bao 50 kg.\nNấu")
	la("tiêu chí đo", (hd["tieu_chi"][0]["do_den"], hd["tieu_chi"][0]["xu_ly"], bool(hd["tieu_chi"][0]["dat_khi"])), (24.5, "Làm lại", True))
	at = kq["an_toan"]
	la("0 giữ là Không áp dụng, -1 giữ là chữ riêng", (at["chang"]["dong"], at["chang"]["trung_bay"], at["chang"]["chinh"]), (0, -1, 48))
	la("Không có thành danh sách rỗng", at["vet"], [])


@ca("v1002 đọc tờ (Codex #969): nguyên liệu công thức ghi 0 thì báo lệch -100%, giữ trên bản Nháp, không đòi có trong bước")
def _ghi_khong():
	ct = dict(CT, dong=[{"ma": "NVLT90001", "ten": "Bột thử", "sl": 990, "dvt": "Gram"}, {"ma": "NVLT90002", "ten": "Men thử", "sl": 10, "dvt": "Gram"},
		{"ma": "NVLT90003", "ten": "Phụ gia thử", "sl": 0.5, "dvt": "Gram"}])
	to = _to(me={"lay_ra": 990, "bo_di": 0, "dung_duoc": 990}, nguyen_lieu=[{"so": 1, "can": 990}, {"so": 2, "can": 0}, {"so": 3, "can": 0},
		{"so": 4, "can": 0, "ten": "Dòng ghi thêm không dùng"}],
		buoc=[{"cho_vao": [1], "lam": "Trộn", "phut": 5, "do": "-", "xong": "mịn"}])
	kq = N.soat_to(to, ct)
	la("không thiếu ô", kq["thieu"], [])
	la("báo cả men lẫn phụ gia dưới 1 gram", [(x["ten"], x["co"], x["phan_tram"]) for x in kq["lech"]], [("Men thử", 0, -100), ("Phụ gia thử", 0, -100)])
	dl = kq["huong_dan"]["dinh_luong"]
	la("bản Nháp giữ dòng 0 có ghi chú", [(d["ma_hang"], d["so_luong"], d["ghi_chu"]) for d in dl],
		[("NVLT90001", 990.0, ""), ("NVLT90002", 0, "Không dùng"), ("NVLT90003", 0, "Không dùng")])
	la("mở lại bản Nháp vẫn báo", len(M.lech_ty_le(dl, ct["dong"], M.he_so_me(990, "Gram", 1000, "Gram"))), 2)
	het = N.soat_to(dict(to, nguyen_lieu=[{"so": i, "can": 0} for i in (1, 2, 3)]), ct)
	dung("mọi dòng đều 0 thì trả tờ", any("chưa có nguyên liệu nào" in x for x in het["thieu"]))


@ca("v989 đọc tờ: bỏ trống BẤT KỲ ô nào cũng bị trả lại, không ô nào tự suy ra Không áp dụng")
def _thieu_o():
	for k in TO:
		if k in ("do", "nhin"):
			continue
		t = copy.deepcopy(TO); t[k] = None
		dung("bỏ trống %s thì trả lại" % k, bool(N.soat_to(t, CT)["thieu"]))
	for cha in ("chang", "me", "tg"):
		for k in TO[cha]:
			if k == "ra_chu":
				continue
			t = copy.deepcopy(TO); del t[cha][k]
			dung("bỏ trống %s.%s thì trả lại" % (cha, k), bool(N.soat_to(t, CT)["thieu"]))
	for k in TO["buoc"][0]:
		t = copy.deepcopy(TO); t["buoc"][0][k] = ""
		dung("bước bỏ trống %s thì trả lại" % k, bool(N.soat_to(t, CT)["thieu"]))
	dung("không có tiêu chí nào", bool(N.soat_to(_to(do={}, nhin=[]), CT)["thieu"]))
	dung("tờ trống không nổ", len(N.soat_to({}, CT)["thieu"]) > 15)


@ca("v989 đọc tờ: đọc nhầm số bị bắt (480 giờ với 2 ngày, tổng cân lệch, nguyên liệu quên trong bước, tờ in theo công thức cũ)")
def _doc_nham():
	def co(chu, **sua):
		t = N.soat_to(_to(**sua), CT)["thieu"]
		dung("%s: %s" % (chu, t), len(t) == 1 and chu in t[0])
	ch = dict(TO["chang"])
	co("480 giờ nhưng bên cạnh ghi 2 ngày", chang=dict(ch, chinh={"gio": 480, "ngay": 2, "le": 0}))
	co("chưa ghi lại bằng ngày", chang=dict(ch, chinh=48))
	co("trữ đông thì phải ghi", chang=dict(ch, dong={"gio": 720, "ngay": 30, "le": 0}))
	co("phải có số giờ", chang=dict(ch, chinh=0))
	co("cộng các dòng", nguyen_lieu=[{"so": 1, "can": 2700}, {"so": 2, "can": 400}, {"so": 3, "can": 60}])
	co("nặng hơn tổng lấy ra", me=dict(TO["me"], dung_duoc=2700))
	co("số 3 (Gelatin thử) chưa nằm", buoc=TO["buoc"][:1])
	co("In tờ mới", bom="BOM-BTPB90001-000")
	co("không có lựa chọn", bao_quan="tu_la")
	co("số thấp lớn hơn", do={"brix": [30, 20]})
	co("Rã đông phải có", ra_dong={"o": "tu_mat"})
	t = N.soat_to(_to(me=dict(TO["me"], ra=24)), dict(CT, dvt="Cái", me=1))
	la("công thức theo cái thì mẻ theo số cái", (t["thieu"], t["huong_dan"]["me_chuan"], t["huong_dan"]["dvt_me"]), ([], 24.0, "Cái"))
	dung("công thức theo cái mà thiếu số cái", any("Ra bao nhiêu" in x for x in N.soat_to(TO, dict(CT, dvt="Cái", me=1))["thieu"]))


@ca("v989 đọc tờ (Codex #969 vòng 2): bước nhiều nguyên liệu tên dài không mất nguyên liệu nào; ô quá dài hay sai dạng thì trả lại, không cắt, không nổ")
def _khong_cat():
	ten = ["Nguyên liệu thử tên rất dài số %02d, thùng lớn, hãng mẫu" % i for i in range(1, 21)]
	ct = dict(CT, me=2000, dong=[{"ma": "NVLT9%04d" % i, "ten": t, "sl": 100, "dvt": "Gram"} for i, t in enumerate(ten)])
	t = _to(me={"lay_ra": 2000, "bo_di": 0, "dung_duoc": 2000}, nguyen_lieu=[{"so": i, "can": 100} for i in range(1, 21)],
		buoc=[dict(TO["buoc"][0], cho_vao=list(range(1, 21)))])
	kq = N.soat_to(t, ct)
	la("không thiếu", kq["thieu"], [])
	la("đủ 20 nguyên liệu trong bước", [x for i, x in enumerate(ten, 1) if "%d. %s" % (i, x) not in kq["huong_dan"]["buoc"][0]["mo_ta"]], [])
	dai = "x" * 141
	for nhan, sua in (("Nhiệt độ", {"buoc": [dict(TO["buoc"][0], cho_vao=[1, 2, 3], do=dai)]}), ("Ra bao nhiêu", {"me": dict(TO["me"], ra_chu=dai)}),
			("Xem gì", {"nhin": [{"xem": dai, "dat": "mịn"}]})):
		kq = N.soat_to(_to(**sua), CT)["thieu"]
		dung("%s dài quá thì nói: %s" % (nhan, kq), len(kq) == 1 and nhan in kq[0] and "140" in kq[0])
	for k in ("nguyen_lieu", "buoc", "nhin"):
		dung("%s sai dạng thì trả lại, không nổ" % k, bool(N.soat_to(_to(**{k: ["chữ"]}), CT)["thieu"]))


@ca("v989 màn Hướng dẫn chế biến chạy thật trong node: nạp theo mẻ, dòng lệch, hạn dùng từ tờ giấy phải soát mới lưu")
def _man():
	with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
		json.dump(A.danh_muc(), f, ensure_ascii=False)
	try:
		js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "to_huong_dan_989.js")
		r = subprocess.run(["node", js, f.name], capture_output=True, text=True, timeout=60)
		dung("node: %s" % (r.stderr or r.stdout)[-600:], r.returncode == 0 and "PASS" in r.stdout)
	finally:
		os.unlink(f.name)
