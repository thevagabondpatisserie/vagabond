# -*- coding: utf-8 -*-
"""v1183 (lỗi nhân viên báo 29/12/2026): mạng Wifi điểm làm vừa đổi thì báo trong vài phút; tin không nhóm Zalo nào
nhận thì vào chuông của đúng người. Mạng, tài khoản, tên trong ca đều bịa."""
import datetime
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import bao_cham_cong, cham_cong as cc, chuong as ch, kenh_zalo as kz, tin_gop  # noqa: E402
from vagabond.khung.kiem_thu.thu_cham_cong_876 import A, B, MANG_MOI, _gan  # noqa: E402

NAY = datetime.datetime(2026, 12, 29, 5, 20)
CU = A["ip"][0]


def _l(nv, ip, gio, o=A, ngay=29, dinh_vi=True):
	vd, kd = _gan(o) if dinh_vi else (0, 0)
	return {"nhan_vien": nv, "ip": ip, "vi_do": vd, "kinh_do": kd, "luc": "2026-12-%02d %s:00" % (ngay, gio), "dieu_kien": ""}


BA = [_l("NV1", MANG_MOI, "04:50"), _l("NV2", MANG_MOI, "04:55"), _l("NV3", MANG_MOI, "05:10")]


@ca("v1183 mạng vừa đổi: ba người trong bán kính, trong 3 giờ, sau đó không ai còn ở mạng cũ thì gợi ý ngay; hôm trước còn mạng cũ không cản")
def _nhanh():
	hq = [_l("NV%d" % i, CU, "05:00", ngay=28) for i in range(8)]
	la("báo", [(g["ma"], g["loai"], g["ip"], g["so_nguoi"]) for g in cc.soat_nhanh([A, B], hq + BA, NAY)], [("a", "mang_moi", MANG_MOI, 3)])


@ca("v1183 mạng vừa đổi, KHÔNG báo: hai người, một người chấm ba lần, không có định vị, quá 3 giờ, mạng cũ vẫn dùng sau đó, mạng từng gặp ở xa trong tuần (4G), mạng của điểm khác, điểm tắt")
def _nhanh_khong():
	xa = dict(_l("NV9", MANG_MOI, "20:00", ngay=25), vi_do=10.9, kinh_do=106.9)
	for ten, ds, diem in (("hai người", BA[:2], [A, B]), ("một người ba lần", [dict(x, nhan_vien="NV1") for x in BA], [A, B]),
			("không định vị", [_l("NV%d" % i, MANG_MOI, "05:00", dinh_vi=False) for i in range(5)], [A, B]),
			("quá ba giờ", [dict(x, luc="2026-12-29 01:00:00") for x in BA], [A, B]),
			("mạng cũ còn dùng", BA + [_l("NV4", CU, "05:15")], [A, B]), ("4G gặp ở xa", BA + [xa], [A, B]),
			("mạng của điểm khác", [dict(x, ip=B["ip"][0]) for x in BA], [A, B]), ("điểm tắt", BA, [dict(A, hoat_dong=0), B])):
		la(ten, cc.soat_nhanh(diem, ds, NAY), [])


@ca("v1183 câu cho người chấm: có hai đồng nghiệp KHÁC cùng mạng lạ mới nói Wifi tiệm có thể vừa đổi")
def _cau():
	cung = lambda ds, nv="NV8", ip=MANG_MOI: cc.dong_nghiep_cung_mang([A, B], ds, ip, nv)
	la("hai đồng nghiệp", cung(BA[:2]), True)
	la("chính mình không tính", cung(BA[:2], "NV1"), False)
	la("mạng đã khai, trống", (cung(BA, ip=CU), cung(BA, ip="")), (False, False))
	la("đồng nghiệp không có định vị", cung([_l("NV1", MANG_MOI, "05:00", dinh_vi=False), BA[1]]), False)


@ca("v1183 việc nền: không có mạng lạ thì không đọc cả tuần; có thì báo một tin, cùng khoá với tin 08:15, kèm người nhận chuông")
def _nen():
	goi, doc = [], []

	def luot(vua):
		return lambda bg=None, chi=None, gio=168, **k: doc.append(gio) or (vua if gio < 1 else BA)
	with um.patch.object(cc, "_cd", lambda: {"diem": [A, B]}), um.patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: goi.append((a, k)) or ["T"]), \
			um.patch.object(cc, "nguoi_giu_cai_dat", lambda: ["kt@x.test"]), um.patch.object(frappe.db, "commit", lambda: None, create=True):
		with um.patch.object(cc, "_luot_gan_day", luot([_l("NV1", CU, "05:15")])):
			la("mạng quen", (cc.bao_mang_doi(NAY), len(doc), goi), ({"bao": 0}, 1, []))
		with um.patch.object(cc, "_luot_gan_day", luot(BA[2:])):
			la("mạng lạ", cc.bao_mang_doi(NAY)["bao"], 1)
		k = goi[0][1]
		la("người nhận chuông", k["chuong_rieng"](), {"kt@x.test": {}})
	la("mã, khoá", (k["ma_tin"], k["khoa"]), ("ns_diem_lech", cc.khoa_soat_diem({"loai": "mang_moi", "ma": "a", "ip": MANG_MOI})))


@ca("v1183 mọi mã tin đều có người đọc ở chuông: theo phòng ban, theo quyền, chỉ đích danh, hoặc giám đốc và quản trị")
def _du_tuyen():
	phong = {bp for v in ch.BO_PHAN_TIN.values() if v != ch.TAT_CA for bp in v}
	mo_coi = [m for m, v in kz.TIN.items() if v[0] not in phong and v[0] not in ("Ban giám đốc", "Hệ thống")
		and m not in ch.NS_THEO_QUYEN and m not in ch.NS_TUNG_NGUOI]
	la("không mã nào mồ côi", mo_coi, [])
	ns = {m for m, v in kz.TIN.items() if v[0] == "Nhân sự"}
	la("mã Nhân sự khai đủ, không thừa, không khai hai nơi", (ns ^ (set(ch.NS_THEO_QUYEN) | set(ch.NS_TUNG_NGUOI)), set(ch.NS_THEO_QUYEN) & set(ch.NS_TUNG_NGUOI)), (set(), set()))
	kt, sales = ch.ma_theo_quyen({"ke_toan"}), ch.ma_theo_quyen(set())
	dung("kế toán thấy tin lương, không thấy ứng viên", "ns_gui_luong" in kt and "ns_ung_vien_moi" not in kt)
	la("không quyền thì không thấy tin nhân sự nào", sales, [])
	dung("tin của từng người không vào chuông chung của ai", not set(ch.NS_TUNG_NGUOI) & set(kt + ch.ma_theo_quyen({"tuyen_dung"})))
	for bp in ("Bếp Baker", "Sales", "Kho", "Marketing", "Kế toán"):
		xem = ch.ma_tin_duoc_xem(ch.bo_phan_cua(bp), kz.TIN)
		dung(bp + ": không mã Nhân sự, Ban giám đốc nào theo phòng ban", not [m for m in xem if m[:3] in ("ns_", "bgd")])


@ca("v1183 chuông riêng: đúng người mới thấy; người khác, kể cả giám đốc, không thấy bản của họ")
def _rieng():
	from vagabond.khung.kiem_thu import thu_chuong_619 as c
	so = [c._tin("r1", "ns_quen_cham", "✅ VIỆC CẦN LÀM: Bạn chưa chấm ra", "2026-10-28 08:10:00.000001", "Trong app", nhom=tin_gop.CHUONG_RIENG, nguoi_giu="nv@vagabond.vn"),
		c._tin("r2", "ns_quen_cham", "✅ VIỆC CẦN LÀM: của người khác", "2026-10-28 08:11:00.000001", "Trong app", nhom=tin_gop.CHUONG_RIENG, nguoi_giu="khac@vagabond.vn"),
		c._tin("c1", "ns_gui_luong", "✅ VIỆC CẦN LÀM: Gửi tệp lương", "2026-10-28 08:12:00.000001", "Trong app")]
	xem = lambda pb, **k: [x["ten"] for x in c._chay("thong_bao", pb, so=so, **k)[0]["ds"]]
	la("nhân viên bếp", xem("Bếp Baker - TV"), ["r1"])
	la("giám đốc", xem("", vai=("AP Giám đốc",)), ["c1", "r1"])
	la("người có quyền kế toán", xem("", quyen=("ke_toan",)), ["c1", "r1"])
	la("chưa có phòng ban vẫn thấy tin của mình", c._chay("thong_bao", "", so=so)[0]["co_phong_ban"], 1)
	la("số đỏ đếm cả tin riêng", c._chay("dem", "Bếp Baker - TV", so=so, viec=0)[0]["tin"], 1)


def _ghi(nhom, noi_dung=None, **them):
	"""Chạy _ghi_hop_thu thật với danh sách nhóm giả. Trả (kết quả, các dòng sổ, số lần hỏi chuong_rieng, tin).
	noi_dung: danh sách để nhận nguyên văn từng dòng sổ."""
	dong, hoi = [], []

	def rieng():
		hoi.append(1)
		return {"nv@x.test": {"tieu_de": "Bạn chưa chấm ra"}, "ql@x.test": {}}
	tin = dict({"loai": "viec", "chu_de": "tuyen_dung", "tieu_de": "2 người chưa chấm ra", "dong": ["Trần Mẫu An"], "khoa": "k", "ma_tin": "ns_quen_cham",
		"link": "https://vagabond.test/bep/cham-cong", "chuong_rieng": rieng}, **them)
	db = types.SimpleNamespace(after_commit=types.SimpleNamespace(add=lambda f: None))
	with um.patch.object(kz, "_cac_nhom", lambda: nhom), um.patch.object(kz.frappe, "db", db, create=True), \
			um.patch.object(kz, "_them_dong", lambda t, nd, n, ten, tt, an=False: dong.append((n["ten_nhom"], n.get("nguoi_giu"), tt, nd.split("\n")[0])) or noi_dung is not None and noi_dung.append(nd) or ten):
		ra = kz._ghi_hop_thu(tin)
	return ra, dong, len(hoi), tin


@ca("v1183 tin không ai nhận: có người chỉ đích danh thì mỗi người một dòng chuông riêng, không thì vào chuông bộ phận; có nhóm nhận thì như cũ; kết quả trả về vẫn chỉ là dòng gửi Zalo")
def _khong_nhom():
	ra, dong, hoi, tin = _ghi([])
	la("hai dòng riêng", [(a, b, c) for a, b, c, _ in dong], [(tin_gop.CHUONG_RIENG, "nv@x.test", kz.TRONG_APP), (tin_gop.CHUONG_RIENG, "ql@x.test", kz.TRONG_APP)])
	dung("người quên đọc câu của mình, quản lý đọc câu chung", "Bạn chưa chấm ra" in dong[0][3] and "2 người" in dong[1][3])
	la("không coi là đã gửi Zalo, có dấu chuông", (ra, tin.get("co_chuong")), ([], 1))
	ra, dong, _, tin = _ghi([], ma_tin="kho_nhap_cho_kiem", chuong_rieng=None)
	la("tin thường vào chuông bộ phận", ([d[:3] for d in dong], ra, tin.get("co_chuong")), ([("Chuông trong app", None, kz.TRONG_APP)], [], 1))
	nhom = [{"ten_nhom": "Nhóm Thử", "chat_id": "c1", "bat": 1, "tin_nhan": "ns_quen_cham", "loai_tin": "", "chu_de": ""}]
	ra, dong, hoi, tin = _ghi(nhom)
	la("có nhóm: gửi Zalo, không hỏi người riêng", (len(ra), [d[0] for d in dong], hoi, tin.get("co_chuong")), (1, ["Nhóm Thử"], 0, None))
	ra, dong, _, tin = _ghi([], ma_tin="ma_la", chuong_rieng=None)
	la("mã không khai: không dòng nào, nơi gọi ghi Error Log", (ra, dong, tin.get("co_chuong")), ([], [], None))


@ca("v1183 Codex #1183: người giữ việc chưa nối Zalo luôn có dòng chuông của riêng họ, không chỉ thông báo điện thoại; gửi lại đúng một nhóm thì không ghi thêm")
def _giu_chua_noi():
	chung = {"ma_tin": "bh_tang_can_khai", "chuong_rieng": None, "bac": [["nv@x.test"]]}
	ra, dong, _, tin = _ghi([], vao_nhom=0, chi_giu=1, **chung)
	la("tin chỉ cho người giữ", ([d[:3] for d in dong], ra, tin.get("co_chuong")), ([(tin_gop.CHUONG_RIENG, "nv@x.test", kz.TRONG_APP)], [], 1))
	noi = [{"ten_nhom": "Zalo An", "chat_id": "r1", "bat": 1, "rieng": 1, "user": "an@x.test", "tin_ca_nhan": ("bh_tang_can_khai",)}]
	ra, dong, _, _ = _ghi(noi, vao_nhom=0, chi_giu=1, **dict(chung, bac=[["an@x.test", "nv@x.test"]]))
	la("người đã nối nhận Zalo, người chưa nối có dòng chuông", (len(ra), [d[:2] for d in dong]),
		(1, [(tin_gop.CHUONG_RIENG, "nv@x.test"), ("Zalo An", "an@x.test")]))
	la("nơi phát đã giao việc riêng: không thêm dòng", _ghi([], vao_nhom=0, chi_giu=1, khong_chuong=1, **chung)[1], [])
	la("gửi lại một nhóm", _ghi([], chi_chat="c9", **chung)[1], [])


@ca("v1183 Codex #1183: bản riêng không đổi chữ nào thì giữ đủ dòng chi tiết chung; có tiêu đề riêng hoặc chủ động bỏ dòng thì KHÔNG lộ dòng chung")
def _giu_noi_dung():
	chung = ["Mạng 203.0.113.9 ở Điểm Mẫu", "Bấm Thêm mạng này"]

	def nd(x):
		ra = []
		_ghi([], ra, dong=chung, chuong_rieng=lambda: {"a@x.test": x})
		return [d in ra[0] for d in chung]
	la("rỗng: đọc nguyên nội dung chung", nd({}), [True, True])
	la("chỉ đổi link", nd({"link": "https://vagabond.test/bep/x"}), [True, True])
	la("chủ động bỏ chi tiết", nd({"dong": []}), [False, False])
	la("dòng riêng", nd({"dong": ["Riêng"]}), [False, False])
	la("tiêu đề riêng không kéo dòng chung có tên người khác", nd({"tieu_de": "Bạn chưa chấm ra"}), [False, False])


@ca("v1183 không ghi Error Log khi tin đã vào chuông; không có chuông thì vẫn ghi")
def _log():
	for co, mong in ((1, 0), (0, 1)):
		log = []

		def bao(*a, vet=None, **k):
			if co:
				vet["chuong"] = 1
			return []
		with um.patch.object(kz, "bao", bao), um.patch.object(kz, "co_nhom_nhan", lambda *a: False), \
				um.patch.object(kz.frappe, "log_error", lambda *a, **k: log.append(1), create=True), um.patch.object(kz.frappe, "flags", Doi(), create=True):
			kz.bao_hoac_ghi_loi("viec", "tuyen_dung", "t", [], ma_tin="ns_diem_lech")
		la("có chuông %d" % co, len(log), mong)


@ca("v1183 chia tin cho từng người: nhân viên đọc phần mình, quản lý đọc phần bộ phận mình, không có quản lý thì giám đốc; tài khoản tắt thì bỏ; việc không làm được không gửi nhân viên")
def _chia():
	cd = {"bo_phan": {"BEP": {"phu_trach": ["ql@x.test"]}, "KHO": {"phu_trach": []}}, "diem": [], "quyen": {"xep@x.test": {"xep_lich": 1, "bo_phan": ["BEP"]}}}
	dong = [Doi(name="1", nhan_vien="NV1", bo_phan="BEP"), Doi(name="2", nhan_vien="NV2", bo_phan="KHO"), Doi(name="3", nhan_vien="NV3", bo_phan="BEP")]
	tk = {"NV1": "nv1@x.test", "NV2": "nv2@x.test", "NV3": "tat@x.test"}

	def get_all(dt, filters=None, fields=None, pluck=None, order_by=None, limit_page_length=None):
		# Như trên app: Nhân viên để trống user_id, tài khoản nằm ở hồ sơ nhân sự (v1317).
		if dt == "Employee":
			return []
		if dt == "Vagabond Ho So Nhan Su":
			return [Doi(nhan_vien=k, nguoi_dung=v) for k, v in tk.items() if k in filters["nhan_vien"][1]]
		return [u for u in filters["name"][1] if u and u != "tat@x.test"]
	with um.patch.object(bao_cham_cong.frappe, "get_all", get_all, create=True), um.patch.object(bao_cham_cong, "_giam_doc", lambda: {"gd@x.test"}):
		ten = lambda ai: (lambda rs: (ai, [r.name for r in rs]))
		la("chia", bao_cham_cong.chuong_theo_nguoi(cd, dong, ten("minh"), ten("ql")),
			{"nv1@x.test": ("minh", ["1"]), "nv2@x.test": ("minh", ["2"]), "ql@x.test": ("ql", ["1", "3"]), "xep@x.test": ("ql", ["1", "3"]), "gd@x.test": ("ql", ["2"])})
		la("chỉ quản lý", sorted(bao_cham_cong.chuong_theo_nguoi(cd, dong[:1], None, ten("ql"))), ["ql@x.test", "xep@x.test"])
		tk["NV1"] = "ql@x.test"
		la("quản lý cũng quên: một tin", bao_cham_cong.chuong_theo_nguoi(cd, dong[:1], ten("minh"), ten("ql"))["ql@x.test"], ("ql", ["1"]))


@ca("v1183 tin nhắc chính người quên chấm: xưng Bạn, không kê tên người khác")
def _soan():
	ds = [{"ho_ten": "Trần Mẫu An", "ten_bo_phan": "Bếp Mẫu", "ten_ca": "Ca Sáng", "gio_vao": "05:00", "gio_ra": "14:00"}]
	td, dong = cc.soan_nhac("ra", ds, True)
	la("tiêu đề", td, "Bạn chưa chấm ra Ca Sáng (hết ca 14:00)")
	dung("không tên", "Trần Mẫu An" not in " ".join(dong))
	dung("bản cho quản lý như cũ", cc.soan_nhac("ra", ds)[0].startswith("1 người chưa chấm ra") and "Trần Mẫu An" in cc.soan_nhac("ra", ds)[1][0])
