"""Ca kiểm v1022: chấm công hỏi một câu khi bấm lệch, nối tiếp ca khi vào lại, giờ khai bù, 4G cho nhân viên giao hàng.

Phần thuần ở đây; màn chạy trong hanh_vi/cham_cong_703.js; ghi, gửi, duyệt trên ERPNext thật ở kiem_that/thu_cham_hoi_1022.py.
Dữ liệu giả."""

from vagabond import cham_cong as cc
from vagabond import cham_hoi as ch
from vagabond import tang_ca as tc
from vagabond import tu_duyet_cham as td
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = cc.frappe._dict


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(dict({"tang_ca": 1}, **k))
	return cd


def _r(vao=None, ra=None, **k):
	"""Ca mẫu 08:00 tới 17:00 ngày 15."""
	return D(dict({"name": "L1", "ngay": "2026-12-15", "ten_ca": "Ca Sáng", "gio_vao": "08:00", "gio_ra": "17:00", "nghi_giua": 0, "cho_muon": 0, "cho_som": 0, "can_ra": 1,
		"he_so": 1, "phat_sinh": 0, "trang_thai": cc.DA_GUI, "nhan_vien": "E1", "vao_luc": _t(vao), "ra_luc": _t(ra)}, **k))


def _t(x):
	return "2026-12-%s:00" % (x if " " in x else "15 " + x) if x else None


def _v(*ds):
	return cc._chuoi_vang([(cc.luc(_t(a)), cc.luc(_t(b))) for a, b in ds])


def _viec(ds, x, **k):
	v, r, p = cc.chon_ca_cham(ds, _t(x), _cd(**k))
	return v, r and r["name"], p and p["name"]


@ca("v1022 ở lại làm thêm: ra được tới 10 giờ sau ca nhưng không quá 4 giờ sáng, ca kết thúc khuya vẫn có ít nhất 4 giờ; tắt Tăng ca hay Ca phát sinh thì như cũ")
def _tran():
	la("ca 17:00, 22:00, 02:00", [cc.ra_muon_nhat(_r(gio_ra=g, gio_vao=v), _cd()) for v, g in (("08:00", "17:00"), ("14:00", "22:00"), ("18:00", "02:00"))], [600, 360, 240])
	la("tắt, phát sinh", (cc.ra_muon_nhat(_r(), _cd(tang_ca=0)), cc.ra_muon_nhat(_r(phat_sinh=1), _cd())), (60, 60))
	r = _r("07:58")
	la("làm thêm 6 giờ vẫn ra đúng ca", _viec([r], "23:00"), ("ra", "L1", None))
	la("quá 10 giờ, sáng hôm sau: không ghi vào ca cũ", [_viec([r], x)[0] for x in ("16 03:01", "16 07:30")], ["phat_sinh"] * 2)


@ca("v1022 vào lại thì nối tiếp ca cũ: trong giờ ca, hoặc trong 2 giờ sau khi về; giờ đã sửa hay tăng ca đã gửi thì không mở lại; tới giờ ca kế thì vào ca kế")
def _vao_lai():
	la("ra ăn trưa rồi quay lại", _viec([_r("07:58", "12:00")], "12:40"), ("vao_lai", "L1", None))
	la("ra ca rồi vào lại làm thêm", _viec([_r("07:58", "17:02")], "17:10"), ("vao_lai", "L1", None))
	la("đúng 2 giờ, rồi quá", [_viec([_r("07:58", "17:02")], x)[0] for x in ("19:02", "19:03")], ["vao_lai", "phat_sinh"])
	la("giờ đã sửa, tăng ca đã gửi", [_viec([_r("07:58", "17:02", **k)], "17:10")[0] for k in ({"sua_ra": _t("17:00")}, {"co_tc": 1})], ["phat_sinh"] * 2)
	la("ca kế đang mở", _viec([_r("07:58", "17:02"), _r(name="L2", gio_vao="18:00", gio_ra="22:00")], "17:30"), ("vao", "L2", None))
	la("đang nghỉ thì nút là Vào lại", cc.nut_cham([_r("07:58", nghi_tu=_t("12:00"))], _t("12:30"), _cd())["chu"], "Vào lại")
	la("nghỉ mà hết ca mới bấm thì là Ra ca", _viec([_r("07:58", nghi_tu=_t("12:00"))], "17:05"), ("ra", "L1", None))


@ca("v1022 phút vắng: trong giờ ca chỉ trừ phần quá 30 phút (hay quá phút nghỉ khai ở ca); sau giờ hết ca thì trừ vào giờ làm thêm, không trừ vào giờ công")
def _phut_vang():
	def sau(r, bg):
		return D(dict(r, **cc.mo_lai(r, _t(bg))))

	def gio(r):
		return cc.tinh_ca(r, _cd(), _t("16 09:00"))["gio"]
	def vang(r):
		return cc.phut_vang(r, cc.luc(_t("08:00")), cc.luc(_t("17:00"))), cc.phut_vang(r, cc.luc(_t("17:00")), cc.luc(_t("23:00")))
	a = sau(_r("08:00", "12:00"), "12:30")
	la("mở lại", (a.ra_luc, vang(a), str(a.ra_truoc)), (None, (30, 0), _t("12:00")))
	la("nghỉ 30 phút không trừ, 50 phút trừ 20", [round(gio(D(x, ra_luc=_t("17:00"))), 2) for x in (a, sau(_r("08:00", "12:00"), "12:50"))], [9.0, 8.67])
	la("ca khai nghỉ 60 phút: vắng 60 không trừ thêm", gio(D(sau(_r("08:00", "12:00", nghi_giua=60), "13:00"), ra_luc=_t("17:00"))), 8.0)
	b = sau(_r("08:00", "17:00"), "17:20")
	la("vắng sau ca", vang(b), (0, 20))
	b = D(b, ra_luc=_t("19:20"))
	la("làm thêm trừ 20 phút, giờ công đủ", (tc.phut_o_lai(b, _cd()), gio(b)), (120, 9.0))
	c = sau(_r("08:00", nghi_tu=_t("16:50")), "17:15")
	la("nghỉ vắt qua giờ hết ca", (c.nghi_tu, vang(c)), (None, (10, 15)))


@ca("v1022 không để 0 công im lặng: vào lại rồi quên ra thì tính tới lần ra trước; nghỉ mà không quay lại thì tính tới lúc nghỉ; chưa từng ra thì vẫn Quên chấm ra")
def _du_phong():
	def t(r):
		x = cc.tinh_ca(r, _cd(), _t("16 09:00"))
		return x["k"], x["gio"]
	la("lần ra trước", t(_r("08:00", ra_truoc=_t("17:02"))), ("dung_gio", 9.0))
	la("nghỉ không quay lại", t(_r("08:00", nghi_tu=_t("12:00"))), ("ve_som", 4.0))
	la("chưa từng ra", t(_r("08:00"))[0], "quen_ra")
	# Codex 996: khoảng vắng TRƯỚC giờ ra dự phòng vẫn trừ, khoảng vắng SAU giờ ra thì không bao giờ trừ.
	hai = _r("08:00", nghi_tu=_t("16:00"), vang=_v(("10:00", "11:00")))
	la("nghỉ 60 phút rồi nghỉ tiếp không quay lại: 8 giờ trừ 30 phút", t(hai)[1], 7.5)
	quen = _r("08:00", ra_truoc=_t("12:00"), vang=_v(("12:00", "13:00")))
	la("vào lại rồi quên ra: khoảng vắng nằm sau giờ ra", t(quen)[1], 4.0)
	la("chọn đúng giờ lần bấm trước cũng vậy", t(D(quen, sua_ra=_t("12:00")))[1], 4.0)
	tre = _r("08:00", ra_truoc=_t("18:00"), vang=_v(("18:00", "19:00")))
	la("giờ làm thêm cũng không trừ phần vắng sau giờ ra", [tc.phut_o_lai(D(tre, sua_ra=_t(x)), _cd()) for x in ("18:00", "18:30", "20:00")], [60, 60, 120])


@ca("v1022 quản lý từ chối lượt nào thì ca tính lại như chưa bấm lượt đó, mọi lượt khác giữ nguyên (Codex 996)")
def _tu_choi_luot():
	from unittest.mock import patch
	from vagabond import yeu_cau_ns as yc
	TEN = {"V": "Vào ca", "R": "Ra ca", "L": cc.VAO_LAI, "N": cc.NGHI_GIUA}

	def sau(chuoi, bo, da=(), con=0, **o):
		"""chuoi: các lượt theo giờ, "V08:00 N12:00". bo: lượt vừa bị từ chối; da: lượt đã bị từ chối trước đó."""
		ds = [D(name=x, loai=TEN[x[0]], luc=_t(x[1:])) for x in chuoi.split()]
		r = _r("08:00", **o)
		ghi = {}
		db = D(get_value=lambda bang, _ma, o=None, **_k: D({x: r.get(x) for x in o}) if bang == cc.DT_LICH else [x for x in ds if x.name == bo][0],
			set_value=lambda *a, **k: None, count=lambda *a, **k: con)
		with patch.object(yc.frappe, "db", db, create=True), patch.object(cc, "_ghi_dong", lambda ma, gt: ghi.update(gt)), \
				patch.object(yc.frappe, "get_all", lambda bang, **k: ds if bang == cc.DT_LUOT else list(da), create=True):
			yc._khi_tu_choi(D(loai="xac_nhan", luot_cham=bo, lich_ca="L1"))
		s = D(dict(r, **ghi))
		k = cc.tinh_ca(s, _cd(), _t("16 09:00"))
		return cc.gio_phut(s.ra_luc) if s.ra_luc else None, [(cc.gio_phut(a), cc.gio_phut(b)) for a, b in cc.ds_vang(s)], round(k["gio"], 2)
	la("Nghỉ rồi Vào lại, từ chối lượt Nghỉ: đủ 9 giờ", sau("V08:00 N12:00 L13:00 R17:00", "N12:00", ra="17:00"), ("17:00", [], 9.0))
	la("Nghỉ chưa quay lại, từ chối lượt Nghỉ: không lấy giờ nghỉ làm giờ ra", sau("V08:00 N12:00", "N12:00", nghi_tu=_t("12:00")), (None, [], 0))
	ba = "V08:00 N10:00 L10:50 N12:00 L13:00 R15:00 L15:30 R17:00"
	la("từ chối Vào lại lần cuối: ca hết lúc 15:00", sau(ba, "L15:30", ra="17:00"), ("15:00", [("10:00", "10:50"), ("12:00", "13:00")], 5.67))
	la("từ chối Vào lại lần giữa: vắng liền tới lần vào lại kế", sau(ba, "L13:00", ra="17:00"), ("17:00", [("10:00", "10:50"), ("12:00", "15:30")], 5.17))
	la("từ chối Vào lại lần đầu", sau(ba, "L10:50", ra="17:00"), ("17:00", [("10:00", "13:00"), ("15:00", "15:30")], 6.0))
	la("từ chối cả Nghỉ lẫn Vào lại của lần giữa: lần 15:00 vẫn còn", sau(ba, "N12:00", da=["L13:00"], ra="17:00"), ("17:00", [("10:00", "10:50"), ("15:00", "15:30")], 8.17))
	them = "V08:00 R17:00 L17:10 R19:00"
	la("từ chối Ra ca cũ: giữ giờ ra 19:00", sau(them, "R17:00", ra="19:00"), ("19:00", [], 9.0))
	la("từ chối Ra ca cuối: tính tới lần ra trước", sau(them, "R19:00", ra="19:00"), (None, [("17:00", "17:10")], 9.0))
	la("đang làm tiếp, từ chối Ra ca cũ: ca vẫn mở, không lấy lượt bị từ chối làm giờ ra", sau("V08:00 R17:00 L17:10", "R17:00"), (None, [], 0))
	la("nghỉ không bấm Vào lại, từ chối Ra ca: tính tới lúc nghỉ", sau("V08:00 N12:00 R17:05", "R17:05", ra="17:05", ra_truoc=_t("12:00"))[2], 4.0)
	la("chỉ có một lượt Ra ca như ca cũ", sau("V08:00 R17:00", "R17:00", ra="17:00"), (None, [], 0))
	la("ca được đóng khi vào ca nối tiếp: giờ ra đó không thuộc lượt nào nên giữ", sau("V08:00 N12:00 L13:00", "N12:00", ra="17:00"), ("17:00", [], 9.0))
	la("nghỉ rồi Ra ca luôn: nhớ lúc bắt đầu nghỉ để dùng khi Ra ca bị bỏ", cc.dung_lai(_r("08:00", "17:05"), [(cc.NGHI_GIUA, _t("12:00"), 0), ("Ra ca", _t("17:05"), 0)])["ra_truoc"], cc.luc(_t("12:00")))
	la("về hai lần bấm, thiếu giờ vào: lần sau thay lần trước", cc.dung_lai(_r(None, "16:57"), [("Ra ca", _t("16:55"), 0), ("Ra ca", _t("16:57"), 0)])["ra_luc"], cc.luc(_t("16:57")))


@ca("v1022 từ chối lượt Vào ca chỉ gỡ giờ vào; còn lượt khác chờ xác nhận thì ca vẫn chờ")
def _tu_choi_vao():
	from unittest.mock import patch
	from vagabond import yeu_cau_ns as yc
	kq = []
	for con in (0, 1):
		db = D(get_value=lambda bang, _ma, o=None, **_k: _r("08:00", "17:00") if bang == cc.DT_LICH else D(name="A", loai="Vào ca", luc=_t("08:00")),
			set_value=lambda *a, **k: None, count=lambda *a, con=con, **k: con)
		with patch.object(yc.frappe, "db", db, create=True), patch.object(cc, "_ghi_dong", lambda ma, gt: kq.append(gt)):
			yc._khi_tu_choi(D(loai="xac_nhan", luot_cham="A", lich_ca="L1"))
	la("ghi", kq, [{"vao_luc": None, "cho_xac_nhan": 0}, {"vao_luc": None, "cho_xac_nhan": 1}])


@ca("v1022 đến quá sớm: Ca phát sinh đóng lại ở giờ vào ca, không còn giờ ảo tới 23:59; quên bấm lúc vào ca thì lượt về đóng cả hai")
def _gio_ao():
	ps = _r("05:30", name="P1", phat_sinh=1, gio_vao="05:30", gio_ra="23:59", ten_ca="Ca phát sinh")
	ds = [ps, _r()]
	la("chưa tới giờ ca: vẫn đang phát sinh", _viec(ds, "06:30"), ("ra", "P1", None))
	la("tới giờ ca: vào ca chính", _viec(ds, "07:55"), ("vao", "L1", "P1"))
	la("lúc về: ca chính là ca được ra", _viec(ds, "17:05"), ("ra", "P1", "L1"))


@ca("v1022 đã ghi Ra ca mà còn thiếu giờ vào: bấm lần nữa là ra ca lúc muộn hơn, không bao giờ thành Vào ca sau giờ ra; ca kế tiếp vẫn vào được; trả lời Đang về mà không có ca nào để ghi thì chặn (Codex 996)")
def _ve_hai_lan():
	r = _r(None, "16:55")
	la("trong ca, sau ca, quá 2 giờ", [_viec([r], x) for x in ("16:57", "17:20", "19:01")], [("ra", "L1", None), ("ra", "L1", None), ("phat_sinh", None, None)])
	sang, chieu = _r(None, "11:55", gio_ra="12:00"), _r(name="L2", gio_vao="13:00", gio_ra="18:00")
	la("tới giờ ca chiều thì vào ca chiều", _viec([sang, chieu], "12:30"), ("vao", "L2", None))
	cd = _cd()
	la("không hỏi lại đang đến hay đang về", ch.cau_hoi(cc.nut_cham([r], _t("16:57"), cd), [r], _t("16:57"), cd), None)
	da_bu = _r(None, None, sua_vao=_t("08:00"))
	la("quản lý đã điền giờ vào: lượt về vẫn ghi Ra ca", (cc.ca_quen_vao([da_bu], _t("17:00"), cd) or {}).get("name"), "L1")

	def ve(ds, x):
		try:
			v, c, _n = cc.theo_y("quen_vao", *cc.chon_ca_cham(ds, _t(x), cd), ds, _t(x), cd)
			return v, c["name"]
		except cc.frappe.ValidationError as e:
			return "tải lại màn" in str(e)
	la("trả lời Đang về", [ve([_r()], "16:55"), ve([r], "16:57"), ve([], "16:57"), ve([_r()], "08:10")], [("ra", "L1"), ("ra", "L1"), True, True])


@ca("v1022 câu hỏi trước khi ghi: số phút còn lại của ca, nửa ca đã qua mà chưa có giờ vào; ca phát sinh và người đang nghỉ thì không hỏi")
def _cau_hoi():
	def hoi(ds, x, **k):
		cd = _cd(**k)
		h = ch.cau_hoi(cc.nut_cham(ds, _t(x), cd), ds, _t(x), cd)
		return h and (h["k"], h.get("con", h.get("sau")), h.get("tc"))
	la("đang làm", [hoi([_r("07:58")], x) for x in ("12:00", "17:00", "20:05")], [("ra", 300, 1), ("ra", 0, 1), ("ra", -185, 1)])
	la("tăng ca tắt", hoi([_r("07:58")], "17:30", tang_ca=0), ("ra", -30, 0))
	la("đầu ca, quá nửa ca", [hoi([_r()], x) for x in ("08:10", "16:55")], [("vao", 260, None), ("vao", -265, None)])
	la("hết ca mới bấm lần đầu", hoi([_r()], "17:10"), ("vao", 0, None))
	la("đang nghỉ, không có ca", [hoi([_r("07:58", nghi_tu=_t("12:00"))], "12:10"), hoi([], "09:00")], [None, None])
	la("nghỉ được: trong ca; hết ca hay phát sinh thì không", [ch.nghi_duoc(r, _t(x)) for r, x in ((_r("08:00"), "12:00"), (_r("08:00"), "17:00"), (_r("08:00", phat_sinh=1), "12:00"))], [True, False, False])


@ca("v1022 quên bấm: thẻ báo đúng đầu thiếu sau khi hết cửa sổ; v1057 không còn đường nào để nhân viên tự chọn giờ")
def _quen():
	r = _r("08:00")
	la("đang trong cửa sổ, hết cửa sổ", [ch.thieu_dau(r, _cd(), _t(x)) for x in ("23:00", "16 03:01")], ["", "ra"])
	la("thiếu giờ vào", ch.thieu_dau(_r(None, "17:00"), _cd(), _t("17:30")), "vao")
	la("đã sửa đủ, ca nháp", [ch.thieu_dau(x, _cd(), _t("16 09:00")) for x in (_r("08:00", sua_ra=_t("17:00")), _r("08:00", trang_thai=cc.NHAP))], ["", ""])
	la("bu_gio chỉ báo", _bi_chan(ch.bu_gio, "L1", "ra", "17:00"), True)
	la("không còn hàm gợi ý, tự duyệt giờ", [hasattr(ch, x) for x in ("goi_y", "loi_bu", "giao_cuoi", "het_bang_chung")], [False] * 4)


def _bi_chan(ham, *a):
	try:
		ham(*a)
	except cc.frappe.ValidationError as e:
		return "Không chọn lại giờ" in str(e)
	return False


@ca("v1022 bổ sung công chỉ ghi ngày: ngày đó có đúng một ca đang thiếu giờ này thì điền vào ca ấy; ca đã đủ giờ hay hai ca cùng thiếu thì không đoán")
def _khop_ngay():
	def k(ds, **du):
		r = ch.khop_ngay(ds, du)
		return r and r.name
	la("thiếu ra", k([_r("08:00")], gio_ra="17:00"), "L1")
	la("trống cả hai, giờ khai chồng khung ca", k([_r()], gio_vao="08:05", gio_ra="17:00"), "L1")
	la("ca có giờ vào 08:00: việc riêng buổi tối không ghép, khai lại cả ca thì ghép (Codex 996)", [k([_r("08:00")], gio_vao=v, gio_ra=x) for v, x in (("18:00", "21:00"), ("08:05", "17:30"))], [None, "L1"])
	la("ca thiếu giờ vào cũng vậy", [k([_r(None, "17:00")], gio_vao=v, gio_ra=x) for v, x in (("18:00", "21:00"), ("08:00", "17:10"))], [None, "L1"])
	la("giờ khai ngoài khung ca", k([_r()], gio_vao="18:00", gio_ra="21:00"), None)
	la("đủ giờ, hai ca cùng thiếu, khai thiếu đầu", [k([_r("08:00", "17:00")], gio_ra="18:00"), k([_r("08:00"), _r("18:00", name="L2")], gio_ra="17:00"), k([_r()], gio_ra="17:00")], [None] * 3)


DIEM = [{"ma": "D1", "ten": "Điểm Mẫu", "ip": ["203.0.113.5"], "vi_do": 10.0, "kinh_do": 106.0, "ban_kinh": 100, "hoat_dong": 1, "phu_trach": ""}]
DY = {"anh": 1, "vi_tri": 1, "thiet_bi": 1}


@ca("v1022 QT-33: chỉ bộ phận bật 4G mới chấm bằng 4G được; Vào ca phải định vị ở điểm làm, Ra ca ở đâu cũng được kể cả không có định vị (v1345); bộ phận khác vẫn chỉ Wifi")
def _bon_g():
	cd = _cd(kiem="wifi", ngoai_vi_tri_cho_duyet=1, bo_phan={"GH": {"cham_4g": 1}, "BEP": {}})

	def xet(bp, viec, vd=None, kd=None, ip="198.51.100.9", dy=DY, tb="dung", cd=cd):
		k = cc.kiem_dieu_kien(cd, DIEM, ip, vd, kd, tb, dy, cc.kieu_4g(cd, bp, viec))
		return k["cho_duyet"], k["dk"][0]["chu"], k["diem"]
	la("giao hàng ra ca ở xa", xet("GH", "ra", 10.5, 106.5), (0, "4G có định vị", ""))
	la("giao hàng vào ca: ở điểm, ở xa", [xet("GH", "vao", *x)[0] for x in ((10.0002, 106.0), (10.5, 106.5))], [0, 1])
	la("vào ca phát sinh cũng phải ở điểm", xet("GH", "phat_sinh", 10.5, 106.5)[0], 1)
	la("không có định vị: ra ca ghi ngay, vào ca, vào lại chờ duyệt", [xet("GH", v)[0] for v in ("ra", "vao", "vao_lai")], [0, 1, 1])
	la("tắt đồng ý ghi vị trí", xet("GH", "ra", None, None, dy=dict(DY, vi_tri=0))[0], 1)
	la("Wifi tiệm vẫn như cũ", xet("GH", "vao", ip="203.0.113.5"), (0, "Wifi công ty", "D1"))
	la("bộ phận khác, bộ phận chưa khai", [xet(b, "ra", 10.0, 106.0)[:2] for b in ("BEP", "LA")], [(1, "Wifi công ty")] * 2)
	dung("điện thoại lạ vẫn chặn", cc.kiem_dieu_kien(cd, DIEM, "x", 10.0, 106.0, "moi", DY, "khac")["chan"])
	hai = dict(cd, kiem="wifi_dinh_vi")
	la("Wifi + Định vị: Vào ca giữ luật cũ, câu cũ", cc.kiem_dieu_kien(hai, DIEM, "x", 10.5, 106.5, "dung", DY, "vao")["dk"][0], {"k": "wifi", "ok": 0, "chu": "Wifi công ty", "cach": cc.CAU_MANG_LECH})
	dk = cc.dk_luc_mo_man(cc.kiem_dieu_kien(cd, DIEM, "x", None, None, "dung", DY, "khac")["dk"])
	la("mở màn chưa đo thì xám, không đỏ", (dk[0]["ok"], dk[0]["cach"]), (None, ""))
	chat = cc.kiem_dieu_kien(dict(cd, ngoai_vi_tri_cho_duyet=0), DIEM, "x", None, None, "dung", DY, "khac")["chan"]
	la("tắt chờ duyệt: lúc bấm vẫn chặn, lúc mở màn thì chưa", (chat, cc.chan_luc_mo_man(chat, "dung")["chan"]), (cc.CAU_4G_VT, ""))


@ca("v1345 (anh Việt 01/01/2027) Giao hàng Ra ca là xong: mọi cách kiểm, mọi mạng, có hay không định vị đều ghi ngay; Vào ca ở xa, điện thoại lạ, bộ phận khác vẫn chờ duyệt hoặc chặn")
def _giao_ra_ngay():
	for kiem in ("wifi", "wifi_dinh_vi", "dinh_vi"):
		for cho in (1, 0):
			cd = _cd(kiem=kiem, ngoai_vi_tri_cho_duyet=cho, bo_phan={"GH": {"cham_4g": 1}, "BEP": {}})

			def xet(bp, viec, vt, tb="dung"):
				k = cc.kiem_dieu_kien(cd, DIEM, "198.51.100.9", vt[0], vt[1], tb, DY, cc.kieu_4g(cd, bp, viec))
				return k["cho_duyet"], bool(k["chan"]), [x["ok"] for x in k["dk"] if x["ok"] == 0]
			xa, mat = (10.5, 106.5), (None, None)
			for vt in (xa, mat):
				la("giao hàng ra ca %s %s %s" % (kiem, cho, vt), xet("GH", "ra", vt), (0, False, []))
				la("giao hàng vào ca %s %s %s" % (kiem, cho, vt), xet("GH", "vao", vt)[:2], (1, False) if cho else (0, True))
				la("bộ phận khác ra ca %s %s %s" % (kiem, cho, vt), xet("BEP", "ra", vt)[:2], (1, False) if cho else (0, True))
			la("vào lại có định vị", xet("GH", "vao_lai", xa)[:2], (0, False))
			la("điện thoại chờ duyệt", xet("GH", "ra", xa, "cho")[0], 1)
			dung("điện thoại bị từ chối", xet("GH", "ra", xa, "tu_choi")[1])


@ca("v1345 Chỉ tính giờ trong ca: bộ phận bật ô này không bị hỏi, không hứa nhắc lại, ra trễ vẫn đóng được ca chính; bộ phận khác giữ tăng ca")
def _khong_tang_ca():
	cd = _cd(bo_phan={"GH": {"khong_tang_ca": 1}, "BEP": {}})
	la("một nguồn", [cc.co_tang_ca(c, b) for c, b in ((cd, "GH"), (cd, "BEP"), (cd, None), (_cd(tang_ca=0), "BEP"))], [False, True, True, False])
	nut = {"viec": "ra", "ca": _r("07:58")}
	la("câu hỏi lúc ra trễ", [ch.cau_hoi(nut, [nut["ca"]], "2026-12-15 17:30:00", cd, b)["tc"] for b in ("GH", "BEP")], [0, 1])
	la("thông báo hết ca", ["nhắc lại" in cc.soan_nhac_rieng(dict(_r("07:58"), bo_phan=b), 1, cd)[1] for b in ("GH", "BEP")], [False, True])
	la("ra trễ vẫn đóng ca chính", cc.ra_muon_nhat(_r("07:58", bo_phan="GH"), cd), cc.ra_muon_nhat(_r("07:58"), _cd()))
	la("màn không có thẻ tăng ca", tc.cho_man(D(nhan_vien="E1", bo_phan="GH"), [], cd), None)
	cu = cc.lay_cai_dat({"bo_phan": {"GH": {"phu_trach": [], "toi_da": 1, "khong_tang_ca": 1}}})
	luu = lambda **o: cc.kiem_cai_dat({"bo_phan": {"GH": dict({"phu_trach": [], "toi_da": 1}, **o), "MOI": {"phu_trach": [], "toi_da": 1}}}, cu)[1]["bo_phan"]
	la("màn cũ không gửi thì giữ, mới thì tắt, tắt được", (luu()["GH"]["khong_tang_ca"], luu()["MOI"]["khong_tang_ca"], luu(khong_tang_ca=0)["GH"]["khong_tang_ca"]), (1, 0, 0))


@ca("v1022 Cài đặt bộ phận: ô Chấm công bằng 4G lưu được, lưu màn khác không gửi ô này thì giữ nguyên, bộ phận mới mặc định tắt")
def _cai_dat():
	cu = cc.lay_cai_dat({"bo_phan": {"GH": {"phu_trach": [], "toi_da": 1, "cham_4g": 1}}})
	loi, moi = cc.kiem_cai_dat({"bo_phan": {"GH": {"phu_trach": [], "toi_da": 1}, "BEP": {"phu_trach": [], "toi_da": 1}}}, cu)
	la("không lỗi", loi or "", "")
	la("giữ và mặc định", [moi["bo_phan"][x]["cham_4g"] for x in ("GH", "BEP")], [1, 0])
	loi, moi = cc.kiem_cai_dat({"bo_phan": {"GH": {"phu_trach": [], "toi_da": 1, "cham_4g": 0}}}, cu)
	la("tắt được", moi["bo_phan"]["GH"]["cham_4g"], 0)


@ca("v1022 cổng chặn: mạng 4G của nhân viên giao hàng không bao giờ thành gợi ý Thêm mạng này; lượt chưa bấm Vào lại không được tự duyệt dù đúng Wifi")
def _cong():
	ds = [{"nhan_vien": "E%d" % i, "ip": "198.51.100.9", "vi_do": 10.0, "kinh_do": 106.0, "luc": _t("08:0%d" % i), "dieu_kien": '[{"k": "wifi", "chu": "%s"}]' % chu}
		for i in range(6) for chu in (cc.CHU_4G if i % 2 else cc.CHU_RA_NGOAI,)]
	la("bỏ mạng, giữ định vị", {(x["ip"], x["vi_do"]) for x in cc.bo_mang_4g(ds)}, {("", 10.0)})
	khac = [dict(x, dieu_kien='[{"k": "wifi", "chu": "Wifi công ty"}]') for x in ds]
	la("lượt thường thì vẫn gợi ý, lượt 4G thì không", [len([g for g in cc.soat_diem(DIEM, cc.bo_mang_4g(x)) if g["loai"] == "mang_moi"]) for x in (khac, ds)], [1, 0])
	cd = _cd(kiem="wifi", chup_anh=0, chi_thiet_bi=1, ngoai_vi_tri_cho_duyet=1)
	lt = {"ip": "203.0.113.5", "vi_do": 0, "kinh_do": 0, "ly_do_xac_nhan": "không đúng Wifi công ty"}
	dung("đơn mạng thì tự duyệt", td.xet(cd, DIEM, lt, "dung", False))
	la("chưa bấm Vào lại thì người duyệt", td.xet(cd, DIEM, dict(lt, ly_do_xac_nhan="nghỉ giữa ca từ 12:00, " + cc.CHUA_VAO_LAI), "dung", False), "")
	gh = dict(lt, ip="198.51.100.9", ly_do_xac_nhan="không đúng Wifi công ty, điện thoại không lấy được định vị")
	la("v1345 đơn Ra ca cũ của giao hàng: tự duyệt; Vào ca và bộ phận khác thì không", [bool(td.xet(cd, DIEM, gh, "dung", False, x)) for x in ("ra", "vao", "")], [True, False, False])
	la("v1345 vẫn để người duyệt: máy dùng chung, máy chưa duyệt, thiếu ảnh, không đồng ý", [td.xet(dict(cd, chup_anh=a), DIEM, dict(gh, **l), tb, c, "ra")
		for a, l, tb, c in ((0, {}, "dung", True), (0, {}, "cho", False), (1, {}, "dung", False), (0, {"ly_do_xac_nhan": "không đồng ý ghi mạng"}, "dung", False))], [""] * 4)
