"""v817: gom 138 loại tin Zalo nội bộ thành 34 loại (anh Việt duyệt kế hoạch 14/12/2026).

Chốt: mọi mã nguồn có đúng một mã gom cùng bộ phận; nhóm tích mã gom nhận mọi mã nguồn
gộp vào đó và KHÔNG nhận tin cùng loại của bộ phận khác (tới lượt ai người đó nhận);
bản vá đổi tick giữ đúng tin nhóm đang nhận; bản JS trùng từng chữ và cùng luật."""

import json
import subprocess
import sys
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import tin_gop  # noqa: E402

GOI = Path(__file__).resolve().parents[2]
JS = str(GOI / "public/js/cai_dat_loi_chung.js")


def _node(ma, *thamso):
	r = subprocess.run(["node", "-e", "var V=require(process.argv[1]);" + ma, JS] + list(thamso),
		capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


@ca("v817 danh mục gom: mọi mã nguồn đều có mã gom cùng bộ phận, đúng 35 loại (v838 thêm C7), không trùng mã nguồn")
def _danh_muc():
	la("mọi mã nguồn có mã gom", sorted(set(kz.TIN) - set(kz.GOP)), [])
	la("không có mã gom cho mã không còn", sorted(set(tin_gop.LOAI_CUA_MA) - set(kz.TIN)), [])
	# v838: thêm C7 "Máy hỏng, quá hạn vệ sinh" (sổ Thiết bị và bảo trì, bao_tri.py).
	la("đúng 35 loại gom", len({g.split("_")[0] for g in kz.TIN_GOP}), 35)
	la("đủ 35 loại của kế hoạch", sorted({g.split("_")[0] for g in kz.TIN_GOP}), sorted(tin_gop.LOAI_MOI))
	# v930: thêm V14 cho Bếp, Bán hàng (hàng bộ phận đã xin, đặt rồi mà trễ hẹn): 62 dòng.
	dung("ít dòng tích hơn hẳn 138", len(kz.TIN_GOP) <= 62)
	la("mã gom không trùng mã nguồn", sorted(set(kz.TIN_GOP) & set(kz.TIN)), [])
	for g, v in kz.TIN_GOP.items():
		la("dòng %s cùng một bộ phận" % g, sorted({kz.TIN[m][0] for m in v[4]}), [v[0]])
		dung("dòng %s có tên và giải thích" % g, v[1] and v[2].startswith("Gồm: "))
		for m in v[4]:
			la("GOP %s ngược đúng" % m, kz.GOP[m], g)
	la("tên riêng chỉ cho dòng có thật", sorted(set(tin_gop.TEN_RIENG) - set(kz.TIN_GOP)), [])
	la("thứ tự theo bộ phận", [v[0] for v in kz.TIN_GOP.values()],
		sorted([v[0] for v in kz.TIN_GOP.values()], key=list(kz.BO_PHAN).index))


def _nhom(**k):
	r = {"ten_nhom": "N", "chat_id": "c1", "bat": 1, "loai_tin": "", "chu_de": "", "tin_nhan": ""}
	r.update(k)
	return r


MA_TRAN = [
	# (tên ca, Tin nhận, mã nguồn, nhận không)
	("tích phiếu chi kế toán, nhận tin đã duyệt chờ chuyển", "v1_kt", "kt_app_da_duyet", True),
	("tích phiếu chi kế toán, nhận tin bị trả lại", "v1_kt", "kt_app_tra_lai", True),
	("tích phiếu chi kế toán, KHÔNG nhận tin chờ giám đốc duyệt", "v1_kt", "bgd_app_cho_duyet", False),
	("tích đề xuất món của Bếp, KHÔNG nhận tin kế toán tạo mã", "v3_bep", "kt_mon_moi_cho", False),
	("tích đề xuất món của Bếp, nhận tin trả lại công thức", "v3_bep", "bep_cong_thuc_tra_lai", True),
	("tích nhật ký kho, nhận tin đã nhập (gom cuối ngày)", "b2_kho", "kho_da_nhap", True),
	("tích việc kho đầu ngày, nhận tồn âm", "v11_kho", "kho_ton_am", True),
	("tích cuối ngày chưa chốt sổ, nhận hoá đơn trùng", "c1_kt", "hd_trung", True),
	("nhóm chưa qua bản vá: mã nguồn cũ vẫn nhận", "hd_trung", "hd_trung", True),
	("trộn mã cũ và mã gom", "hd_trung, v15_kt", "kt_ds_bill_lech", True),
	("tin không mã không tới nhóm đã tích", "c1_kt", None, False),
	("mã gom lạ không nhận gì", "zz_kt", "hd_trung", False),
]


@ca("v817 chon_nhom: nhóm tích mã gom nhận mọi tin gộp vào đó, không nhận tin cùng loại của bộ phận khác")
def _chon_nhom():
	for ten, tn, ma, mong in MA_TRAN:
		la(ten, bool(kz.chon_nhom([_nhom(tin_nhan=tn)], "viec", "kho", ma)), mong)


@ca("v817 coNhomZalo (JS) cùng luật chon_nhom trên ma trận mã gom")
def _js_cung_luat():
	ds = [{"doc": {"zalo_nhom": [_nhom(tin_nhan=tn)]}, "ma": ma} for _, tn, ma, _ in MA_TRAN]
	js = _node("var ds=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify(ds.map(function(x){"
		"return V.coNhomZalo(x.doc,'viec','kho',x.ma);})))", json.dumps(ds))
	la("hai bản cùng luật", js, [mong for *_, mong in MA_TRAN])


@ca("v817 bản JS VGB_ZALO_TIN_GOP trùng từng chữ kenh_zalo.TIN_GOP, cùng thứ tự; hộp chọn chỉ liệt kê mã gom")
def _js_trung():
	j = _node("process.stdout.write(JSON.stringify({g:V.ZALO_TIN_GOP,k:Object.keys(V.ZALO_TIN_GOP),"
		"hop:V.tinTheoBoPhan().map(function(b){return b.tin.map(function(t){return t.ma;});})}))")
	la("cùng thứ tự", j["k"], list(kz.TIN_GOP))
	la("cùng nội dung", j["g"], {k: list(v[:4]) + [list(v[4])] for k, v in kz.TIN_GOP.items()})
	la("hộp chọn đúng các mã gom", [m for b in j["hop"] for m in b], list(kz.TIN_GOP))


# v930: v1_kt gom thêm hai tin Hồ sơ thanh toán (kt_hstt_cho_kiem, kt_hstt_da_duyet).
V1_DU = "kt_de_nghi_chi, kt_hstt_cho_kiem, kt_hstt_da_duyet, kt_app_da_duyet, kt_app_tra_lai, kt_app_da_chi, kt_de_nghi_chi_da_chi"
CA_DOI = [
	("trống giữ nguyên", "", None),
	("tích một phần loại thì giữ đúng mã nguồn, không mở rộng", "kt_app_da_duyet, kt_app_tra_lai", None),
	("tích đủ mọi mã nguồn của loại thì sang mã gom", V1_DU, "v1_kt"),
	("đủ một loại, một phần loại khác: chỉ loại đủ sang mã gom", "hd_trung, " + V1_DU, "v1_kt, hd_trung"),
	("nhiều loại một phần, xếp theo danh mục gom, không thêm mã", "hd_trung, kt_ds_bill_lech, kt_app_da_duyet",
		"kt_app_da_duyet, kt_ds_bill_lech, hd_trung"),
	("đã là mã gom, đúng thứ tự thì không đổi", "v1_kt, c1_kt", None),
	("đã là mã gom, sai thứ tự thì xếp lại", "c1_kt, v1_kt", "v1_kt, c1_kt"),
	("mã gom kèm mã nguồn của chính nó thì chỉ giữ mã gom", "v1_kt, kt_app_da_duyet", "v1_kt"),
	("mã lạ giữ lại cuối để kiem_bo_loc báo", "tin_la, hd_trung", "hd_trung, tin_la"),
	("đối chứng: nhóm chỉ nhận đăng ký sỉ giữ đúng một mã", "bh_si_dang_ky", None),
	("dấu chấm phẩy và khoảng trắng, một phần nhật ký kho giữ mã nguồn", " kho_da_nhap ; kho_da_huy ", None),
]


@ca("v817 doi_tin_nhan: bản vá KHÔNG mở rộng tin nhóm đang nhận; chỉ loại tích đủ mới sang mã gom; chạy lại không đổi")
def _doi():
	for ten, cu, mong in CA_DOI:
		moi = tin_gop.doi_tin_nhan(cu, kz.GOP, kz.TIN_GOP)
		la(ten, moi, mong)
		sau = moi if moi is not None else cu
		la(ten + ", chạy lại", tin_gop.doi_tin_nhan(sau, kz.GOP, kz.TIN_GOP), None)
		truoc = {m for m in kz.TIN if kz.chon_nhom([_nhom(tin_nhan=cu)], "viec", "kho", m)} if cu.strip() else set()
		sau_ds = {m for m in kz.TIN if kz.chon_nhom([_nhom(tin_nhan=sau)], "viec", "kho", m)} if cu.strip() else set()
		la(ten + ": đúng tập tin nhận như trước bản vá", sorted(sau_ds), sorted(truoc))
	# JS dùng cùng phép khi lưu từ hộp chọn (mã lạ bỏ, máy chủ chặn mã lạ).
	js = _node("var ds=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify(ds.map(function(s){"
		"return V.chuanTinNhan(V.tachMa(s)).join(', ');})))", json.dumps([c for _, c, _ in CA_DOI]))
	mong = []
	for _, c, _ in CA_DOI:
		sau = tin_gop.doi_tin_nhan(c, kz.GOP, kz.TIN_GOP) or c
		mong.append(", ".join(x.strip() for x in sau.replace(";", ",").split(",")
			if x.strip() in kz.TIN_GOP or x.strip() in kz.GOP))
	la("chuanTinNhan (JS) cùng kết quả", js, mong)


@ca("v817 đối chứng nhóm chỉ nhận đăng ký sỉ: không nhận đơn sỉ mới, đã thanh toán; xem trước liệt kê đúng tin thêm khi tích cả loại")
def _doi_chung_si():
	nhom = [_nhom(tin_nhan="bh_si_dang_ky")]
	dung("nhận đăng ký sỉ", bool(kz.chon_nhom(nhom, "viec", "kho", "bh_si_dang_ky")))
	for m in ("bh_si_don_moi", "bh_si_da_tt", "bep_si_don"):
		dung("không nhận " + m, not kz.chon_nhom(nhom, "viec", "kho", m))
	la("xem trước tin thêm", tin_gop.them_khi_tich_ca_loai("bh_si_dang_ky", kz.GOP, kz.TIN_GOP),
		{"v5_bh": ["bh_si_don_moi", "bh_si_da_tt", "bh_si_gia_hd", "bh_si_hd_het_han"]})
	la("đã tích cả loại thì không còn gì thêm", tin_gop.them_khi_tich_ca_loai("v5_bh", kz.GOP, kz.TIN_GOP), {})
	la("tích đủ nguồn thì không còn gì thêm", tin_gop.them_khi_tich_ca_loai(V1_DU, kz.GOP, kz.TIN_GOP), {})
	js = _node("var t=V.tachTinNhan(['bh_si_dang_ky']);process.stdout.write(JSON.stringify([t,"
		"V.coNhomZalo({zalo_nhom:[{bat:1,chat_id:'c1',tin_nhan:'bh_si_dang_ky'}]},'viec','kho','bh_si_don_moi'),"
		"V.chuMotPhan('v5_bh',t.motPhan.v5_bh)]))")
	la("JS: loại sỉ ở trạng thái một phần, chưa tích", js[0], {"dang": [], "motPhan": {"v5_bh": ["bh_si_dang_ky"]}})
	la("JS: không nhận đơn sỉ mới", js[1], False)
	# v890: v5_bh thêm hai tin giá hợp đồng sỉ.
	ten = {m: kz.TIN[m][1] for m in ("bh_si_dang_ky", "bh_si_don_moi", "bh_si_da_tt", "bh_si_gia_hd", "bh_si_hd_het_han")}
	la("JS: dòng giải thích nêu tin đang nhận và đúng các loại tin sẽ nhận thêm", js[2],
		"Đang nhận một phần: %s. Tích thì nhận thêm: %s; %s; %s; %s." % (ten["bh_si_dang_ky"], ten["bh_si_don_moi"],
			ten["bh_si_da_tt"], ten["bh_si_gia_hd"], ten["bh_si_hd_het_han"]))


@ca("v817 kiem_bo_loc nhận mã gom và mã nguồn cũ, vẫn chặn mã lạ")
def _bo_loc():
	la("mã gom hợp lệ", kz.kiem_bo_loc([_nhom(tin_nhan="v1_kt, b2_kho")]), "")
	la("mã nguồn cũ vẫn hợp lệ", kz.kiem_bo_loc([_nhom(tin_nhan="hd_trung")]), "")
	dung("mã lạ bị chặn", "zz_kt" in kz.kiem_bo_loc([_nhom(tin_nhan="v1_kt, zz_kt")]))


@ca("v817 tich_theo_moc: nhóm đã sang mã gom vẫn được tích tin mới theo mốc, không tích trùng")
def _moc():
	# Mốc bh_weborder_moi (v7_bh), tin mới bh_weborder_tx_huy cùng v7_bh: đã có thì không đổi.
	la("tin mới cùng mã gom với mốc thì thôi", kz.tin_them_theo_moc("v7_bh", "bh_weborder_tx_huy", "bh_weborder_moi"), None)
	# Mốc mkt_bai_cho_duyet (v21_mkt), tin mới khác loại: tích mã gom của tin mới.
	la("tin mới khác loại thì tích mã gom của nó", kz.tin_them_theo_moc("v21_mkt", "mkt_bao_cao_uu_dai", "mkt_bai_cho_duyet"),
		"v21_mkt, b5_mkt")
	la("nhóm chưa nhận mốc giữ nguyên", kz.tin_them_theo_moc("c1_kt", "mkt_bao_cao_uu_dai", "mkt_bai_cho_duyet"), None)
	la("nhóm còn mã cũ giữ luật cũ", kz.tin_them_theo_moc("bh_weborder_moi", "bh_weborder_tx_huy", "bh_weborder_moi"),
		"bh_weborder_moi, bh_weborder_tx_huy")
	la("nhóm trống giữ nguyên", kz.tin_them_theo_moc("", "bh_weborder_tx_huy", "bh_weborder_moi"), None)


# ------------------------------------------------------------ GOM THEO GIỜ

import datetime as _dt  # noqa: E402
import types  # noqa: E402
from unittest.mock import patch  # noqa: E402

from vagabond.khung.kiem_thu import thu_kenh_zalo_562 as t562  # noqa: E402

D = _dt.datetime


@ca("v817 han_gom: tin giữ đi ở giờ gom đầu tiên từ lúc tạo, qua nửa đêm, cuối tháng, cuối năm")
def _han_gom():
	h = tin_gop.han_gom
	la("05:40 vào lượt 06:00 hôm nay", h(D(2026, 12, 14, 5, 40), ("06:00",)), D(2026, 12, 14, 6, 0))
	la("đúng 06:00 vẫn đi lượt đó", h(D(2026, 12, 14, 6, 0), ("06:00",)), D(2026, 12, 14, 6, 0))
	la("06:00:30 sang lượt hôm sau", h(D(2026, 12, 14, 6, 0, 30), ("06:00",)), D(2026, 12, 15, 6, 0))
	la("10:00 thu mua đi lượt 15:00", h(D(2026, 12, 14, 10, 0), ("09:00", "15:00")), D(2026, 12, 14, 15, 0))
	la("16:00 thu mua sang 09:00 hôm sau", h(D(2026, 12, 14, 16, 0), ("15:00", "09:00")), D(2026, 12, 15, 9, 0))
	la("nhật ký 22:10 ngày 28/02 sang 22:00 ngày 01/03", h(D(2027, 2, 28, 22, 10), ("22:00",)), D(2027, 3, 1, 22, 0))
	la("31/12 23:55 sang năm mới", h(D(2026, 12, 31, 23, 55), ("23:50",)), D(2027, 1, 1, 23, 50))
	dung("chưa tới giờ thì chưa đi", not tin_gop.den_luot_gom("kho_ton_am", D(2026, 12, 14, 5, 40), D(2026, 12, 14, 5, 59)))
	dung("tới giờ thì đi", tin_gop.den_luot_gom("kho_ton_am", D(2026, 12, 14, 5, 40), D(2026, 12, 14, 6, 0)))
	dung("mã không gom thì không bao giờ vào lượt gom", not tin_gop.den_luot_gom("bgd_ket_lech", D(2026, 1, 1), D(2027, 1, 1)))
	for m, gio in tin_gop.GIO_GOM.items():
		dung("mã gom %s có trong danh mục" % m, m in kz.TIN)
		dung("mã gom %s không phải cảnh báo khẩn" % m, not kz.GOP[m].startswith("c"))
		for g in gio:
			dung("giờ %s hợp lệ" % g, kz.gio_hop_le(g) is not None)


@ca("v817 soan_lo_gom: mỗi dòng gom một tin, tiêu đề tên dòng gom và ngày, mỗi việc một dòng kèm đường mở; tin ảnh đi riêng")
def _soan_lo():
	def r(ma, tieu, i, anh=""):
		return {"ma_tin": ma, "noi_dung": kz.soan_tin("viec", tieu, ["chi tiết"], "https://erp/x/%s" % i), "anh": anh}
	con = [r("kho_da_nhap", "Đã nhập PN-1", 1), r("kho_ton_am", "Tồn âm 3 món", 2), r("kho_da_huy", "Đã huỷ PXH-1", 3),
		r("kho_lo_sap_het_han", "Lô sắp hết hạn", 4), r("kho_da_chuyen", "Đã chuyển PC-1", 5, anh="https://anh/1.png")]
	ra = kz.soan_lo_gom(con, "14/12")
	la("ba lần gửi: nhật ký, việc đầu ngày, tin ảnh", len(ra), 3)
	la("nhật ký gom ba phiếu chữ, đúng thứ tự", ra[0][1], [0, 2])
	dung("tiêu đề nhật ký", "Nhật ký kho cuối ngày (22:00) 14/12" in ra[0][0])
	dung("mỗi phiếu một dòng kèm đường mở", "Đã nhập PN-1: chi tiết | Mở: https://erp/x/1" in ra[0][0] and "https://erp/x/3" in ra[0][0])
	la("việc đầu ngày", ra[1][1], [1, 3])
	dung("tiêu đề việc đầu ngày là việc cần làm", ra[1][0].startswith(kz.soan_tin("viec", "x").split(":")[0]))
	dung("tin có ảnh đi riêng kèm ảnh", ra[2][1] == [4] and ra[2][2] == "https://anh/1.png")
	# B1: hai bản tin dài nối nguyên văn, quá 2.000 ký tự thì tách đúng ranh giới tin.
	b = [{"ma_tin": "bgd_bao_cao_ngay", "noi_dung": "BÁO CÁO " + "a" * 900}, {"ma_tin": "bgd_tien_cuoi_ngay", "noi_dung": "TIỀN " + "b" * 900}]
	ra = kz.soan_lo_gom(b, "14/12")
	la("vừa 2.000 ký tự thì một tin", [x[1] for x in ra], [[0, 1]])
	dung("giữ nguyên văn cả hai", ra[0][0].startswith("BÁO CÁO") and ra[0][0].endswith("b" * 900))
	b[1]["noi_dung"] = "TIỀN " + "b" * 1500
	ra = kz.soan_lo_gom(b, "14/12")
	la("quá 2.000 thì hai tin, không cắt giữa tin", [x[1] for x in ra], [[0], [1]])
	dung("tin sau nguyên văn", ra[1][0] == b[1]["noi_dung"])


def _dong(i, ma, tao, chat="c1", tt="Hoãn gom", kiem="", nguon=""):
	return {"name": "G%02d" % i, "chat_id": chat, "nhom": "Kho", "trang_thai": tt, "ma_tin": ma, "creation": tao,
		"noi_dung": kz.soan_tin("viec", "Việc %d %s" % (i, ma), ["chi tiết"], "https://erp/v/%d" % i), "kiem": kiem,
		"nguon": nguon, "anh": "", "ma_lo": None, "loai": "viec"}


_DEM_LO = [0]


def _xa_gom(so, bay_gio, nhom_ds=None, gui=None, con_can=None):
	f = kz.frappe
	da_gui = []
	gui = gui or (lambda c, t, anh=None: ("Đã gửi", ""))

	def hash_(length=10):
		# Mã lượt khác nhau giữa mọi lượt như generate_hash thật (dùng chung bộ đếm).
		_DEM_LO[0] += 1
		return "gom%04d" % _DEM_LO[0]
	db = types.SimpleNamespace(sql=so.sql, set_value=so.set_value, commit=so.commit, get_value=so.get_value)
	with patch.object(kz, "_bat", lambda: 1), patch.object(kz, "_cac_nhom", lambda: nhom_ds or [t562.nhom()]), \
			patch.object(kz, "_gui_zalo", lambda c, t, anh=None: (da_gui.append((c, t)), gui(c, t))[1]), \
			patch.object(kz, "now_datetime", lambda: bay_gio), \
			patch.object(kz, "_con_can", con_can or (lambda k, n: True)), \
			patch.object(f, "db", db, create=True), patch.object(f, "get_all", so.get_all, create=True), \
			patch.object(f, "generate_hash", hash_, create=True):
		kz.xa_tin_gom()
	return da_gui


@ca("v817 xa_tin_gom: tới 06:00 mỗi nhóm nhận MỘT tin việc kho đầu ngày; tin chưa tới giờ (nhật ký 22:00) còn giữ")
def _xa_gom_dung_gio():
	hom = D(2026, 12, 14)
	so = t562._SoGia([_dong(1, "kho_ton_am", hom.replace(hour=5, minute=40)),
		_dong(2, "kho_da_nhap", hom.replace(hour=5, minute=0)),
		_dong(3, "kho_lo_sap_het_han", hom.replace(hour=5, minute=41)),
		_dong(4, "kho_ton_duoi_muc", hom.replace(hour=5, minute=41), chat="c2")])
	la("05:55 chưa gửi gì", _xa_gom(so, hom.replace(hour=5, minute=55), [t562.nhom(), t562.nhom(chat_id="c2", ten_nhom="Kho 2")]), [])
	gui = _xa_gom(so, hom.replace(hour=6, minute=0), [t562.nhom(), t562.nhom(chat_id="c2", ten_nhom="Kho 2")])
	la("mỗi nhóm một tin", sorted(c for c, _ in gui), ["c1", "c2"])
	t1 = dict(gui)["c1"]
	dung("tin nhóm 1 có cả hai việc", "Việc 1 kho_ton_am" in t1 and "Việc 3 kho_lo_sap_het_han" in t1)
	dung("tiêu đề việc kho đầu ngày", "Việc kho đầu ngày (06:00) 14/12" in t1)
	la("trạng thái", {d["name"]: d["trang_thai"] for d in so.dong},
		{"G01": "Đã gửi gộp", "G02": "Hoãn gom", "G03": "Đã gửi gộp", "G04": "Đã gửi gộp"})
	la("chạy lại không gửi trùng", _xa_gom(so, hom.replace(hour=6, minute=5), [t562.nhom(), t562.nhom(chat_id="c2")]), [])
	gui = _xa_gom(so, hom.replace(hour=22, minute=0))
	dung("22:00 nhật ký kho đi", len(gui) == 1 and "Nhật ký kho cuối ngày (22:00)" in gui[0][1])


@ca("v817 Codex #779 P2: hơn một lô (200) dòng nhật ký chưa tới giờ đứng trước không chắn việc kho 06:00 phía sau")
def _xa_gom_nhieu_dong_chua_toi():
	hom = D(2026, 12, 14)
	n = kz.LO_GOP + 5
	ds = [_dong(i, "kho_da_nhap", hom.replace(hour=5, minute=0)) for i in range(n)]
	ds.append(_dong(n, "kho_ton_am", hom.replace(hour=5, minute=40)))
	for i, d in enumerate(ds):
		d["name"] = "G%04d" % i
	so = t562._SoGia(ds)
	gui = _xa_gom(so, hom.replace(hour=6, minute=0))
	la("06:00 gửi đúng một tin việc kho đầu ngày", len(gui), 1)
	dung("tin có việc tồn âm", "kho_ton_am" in gui[0][1] and "kho_da_nhap" not in gui[0][1])
	la("dòng nhật ký vẫn giữ tới 22:00", sum(1 for d in so.dong if d["trang_thai"] == "Hoãn gom"), n)


@ca("v817 Codex #779 P2: dòng tin gộp giữ tên kho, món, số tồn, mã phiếu, số tiền của tin gốc; tin quá dài gửi nguyên văn")
def _dong_gom_giu_chi_tiet():
	goc = kz.soan_tin("canh_bao", "Tồn kho dưới mức tối thiểu", ["Kho Giả A: Bột mì giả 2 kg (mức 10 kg)", "Kho Giả B: Bơ giả 1 kg (mức 5 kg)"],
		"https://erp/yc")
	d = kz.dong_gom(goc)
	dung("giữ tiêu đề, bỏ biểu tượng loại tin", d.startswith("Tồn kho dưới mức tối thiểu: "))
	dung("giữ từng kho, món, số", "Kho Giả A: Bột mì giả 2 kg (mức 10 kg)" in d and "Kho Giả B: Bơ giả 1 kg" in d)
	dung("giữ đường mở", d.endswith("| Mở: https://erp/yc"))
	gv = kz.soan_tin("ban_tin", "Xuất huỷ đã ghi giá vốn", ["Phiếu PXH-GIA-0001", "Giá vốn 1.234.000đ"], "https://erp/se")
	dung("nhật ký kế toán giữ mã phiếu và số tiền", "PXH-GIA-0001" in kz.dong_gom(gv) and "1.234.000đ" in kz.dong_gom(gv))
	con = [{"ma_tin": "kho_ton_duoi_muc", "noi_dung": goc}, {"ma_tin": "kho_ton_am", "noi_dung": kz.soan_tin("viec", "Tồn âm", ["m" * 900])}]
	ra = kz.soan_lo_gom(con, "14/12")
	la("tin ngắn vào dòng gom, tin dài đi nguyên văn", [x[1] for x in ra], [[0], [1]])
	dung("tin gom có chi tiết kho", "Kho Giả A: Bột mì giả 2 kg" in ra[0][0])
	la("tin dài nguyên văn, không cắt", ra[1][0], con[1]["noi_dung"])


@ca("v817 Codex #779 P1: bản vá đổi Tin nhận sang mã gom rồi bước dọn sau migrate (don_tin_da_bo) vẫn giữ nguyên, chạy lại cũng giữ")
def _ban_va_roi_don_sau_migrate():
	f = kz.frappe
	dong = [{"name": "Z1", "ten_nhom": "Kế toán", "tin_nhan": "hd_trung, " + V1_DU},
		{"name": "Z2", "ten_nhom": "Kho", "tin_nhan": "kho_da_nhap, kho_ton_am, ma_go_sai"},
		{"name": "Z3", "ten_nhom": "Trống", "tin_nhan": ""}]

	class _D(dict):
		def __getattr__(self, k):
			return self.get(k)

	def get_all(dt, filters=None, fields=None, **k):
		return [_D(d) for d in dong]

	def set_value(dt, ten, truong, gia, **k):
		next(d for d in dong if d["name"] == ten)[truong] = gia
	db = types.SimpleNamespace(has_column=lambda *a: True, set_value=set_value)
	with patch.object(f, "db", db, create=True), patch.object(f, "get_all", get_all, create=True), \
			patch.object(f, "clear_cache", lambda **k: None, create=True), \
			patch.object(f, "logger", lambda *a, **k: types.SimpleNamespace(info=lambda *a: None), create=True), \
			patch.object(f, "log_error", lambda *a, **k: (_ for _ in ()).throw(AssertionError(a)), create=True), \
			patch.object(kz, "tich_theo_moc", lambda ma: 0):
		la("bản vá đổi hai nhóm", kz.doi_sang_tin_gop(), 2)
		sau_va = [d["tin_nhan"] for d in dong]
		la("loại tích đủ sang mã gom, loại một phần giữ mã nguồn", sau_va[:2],
			["v1_kt, hd_trung", "kho_ton_am, kho_da_nhap, ma_go_sai"])
		bo = kz.don_tin_da_bo()
		la("bước dọn chỉ gỡ mã gõ sai, không gỡ mã gom hay mã nguồn", [x["bo"] for x in bo], [["ma_go_sai"]])
		la("Tin nhận giữ mã gom và mã nguồn", [d["tin_nhan"] for d in dong], ["v1_kt, hd_trung", "kho_ton_am, kho_da_nhap", ""])
		la("migrate lần sau không gỡ gì", kz.don_tin_da_bo(), [])
	la("mọi mã gom là mã hợp lệ của bước dọn", kz.go_ma_da_bo(", ".join(kz.TIN_GOP))[1], [])


@ca("v817 xa_tin_gom: nhóm đang giờ im thì chờ hết im; việc đã xong thì bỏ; mạng hỏng thì giữ lại gửi lượt sau")
def _xa_gom_bien():
	hom = D(2026, 12, 14)
	so = t562._SoGia([_dong(1, "kt_tien_chua_gan", hom.replace(hour=8, minute=0), kiem="k", nguon="xong"),
		_dong(2, "kt_ds_bill_lech", hom.replace(hour=8, minute=30))])
	im = [t562.nhom(im_tu="22:00", im_den="09:30")]
	la("09:00 nhóm còn im: chưa gửi", _xa_gom(so, hom.replace(hour=9), im), [])
	la("vẫn giữ", [d["trang_thai"] for d in so.dong], ["Hoãn gom", "Hoãn gom"])
	gui = _xa_gom(so, hom.replace(hour=9, minute=30), im, gui=lambda c, t, anh=None: (kz.MANG_LOI, "mạng"),
		con_can=lambda k, n: n != "xong")
	la("gọi một lần rồi hỏng", len(gui), 1)
	la("việc đã xong bỏ qua, việc còn lại giữ để gửi lại", [d["trang_thai"] for d in so.dong], [kz.BO_QUA, "Hoãn gom"])
	gui = _xa_gom(so, hom.replace(hour=9, minute=35), im)
	dung("lượt sau gửi việc còn lại", len(gui) == 1 and "kt_ds_bill_lech" in gui[0][1] and "kt_tien_chua_gan" not in gui[0][1])
	la("v1393: việc kế toán đi nguyên văn một tin riêng", gui[0][1], so.dong[1]["noi_dung"] + "\n" + tin_gop.KE_TOAN_AI)


@ca("v817 _gui_mot: tin thuộc lượt gom không gửi ngay mà giữ Hoãn gom; tin khác gửi ngay như cũ")
def _giu():
	so = t562._So([])
	goi = []
	with t562._gia(so, [t562.nhom()], "10:00", lambda c, t, anh=None: (goi.append(t), ("Đã gửi", ""))[1], lambda k, n: True):
		for i, ma in enumerate(("kho_da_nhap", "bgd_ket_lech")):
			so.chen({"name": "N%d" % i, "chat_id": "c1", "trang_thai": kz.CHO_GUI, "loai": "viec", "noi_dung": "Tin %s" % ma,
				"kiem": "", "nguon": "", "anh": "", "ma_tin": ma})
		kz.gui_hang_doi(["N0", "N1"])
	la("chỉ tin két lệch đi ngay", goi, ["Tin bgd_ket_lech"])
	la("trạng thái", [d["trang_thai"] for d in so.dong], ["Hoãn gom", "Đã gửi"])


@ca("v817: nhóm tắt thì tin giữ của nhóm đó bỏ qua; dòng gom kẹt quá 10 phút về Hoãn gom chứ không thành tin giờ im")
def _bien_khac():
	so = t562._SoGia([_dong(1, "kho_da_nhap", D(2026, 12, 14, 9), chat="c9"), _dong(2, "kho_da_nhap", D(2026, 12, 14, 9))])
	t562._xa(so, nhom_ds=[t562.nhom()])
	la("nhóm c9 không còn bật: bỏ qua; nhóm c1 giữ", [d["trang_thai"] for d in so.dong], [kz.BO_QUA, "Hoãn gom"])
	so = t562._SoGia([dict(_dong(1, "kho_da_nhap", D(2026, 12, 14, 9)), trang_thai="Đang gửi gộp", ma_lo="x", modified=-100),
		dict(_dong(2, "hd_trung", D(2026, 12, 14, 9)), trang_thai="Đang gửi gộp", ma_lo="y", modified=-100)])
	f = kz.frappe
	db = types.SimpleNamespace(sql=so.sql, set_value=so.set_value, commit=so.commit, get_value=so.get_value)
	with patch.object(kz, "_bat", lambda: 1), patch.object(f, "db", db, create=True), \
			patch.object(f, "get_all", lambda *a, **k: [], create=True), \
			patch.object(kz, "now_datetime", lambda: 0), \
			patch.object(sys.modules["frappe"].utils, "add_to_date", lambda d, minutes=0, **k: d + minutes, create=True):
		kz.quet_cho_gui()
	la("dòng gom kẹt về Hoãn gom, dòng thường về Hoãn giờ im", [d["trang_thai"] for d in so.dong], ["Hoãn gom", "Hoãn giờ im"])
	la("hooks có nhịp gom 5 phút", "vagabond.kenh_zalo.xa_tin_gom" in (GOI / "hooks.py").read_text(encoding="utf-8"), True)


# ------------------------------------------------------------ BẬC NHẮC (đợt 2)

def _chay_ung_vien(uv, bay_gio):
	"""Chạy tuyen_dung.nhac_qua_han trên site giả (dữ liệu giả), trả các lần gọi kenh_zalo.bao."""
	import unittest.mock as um
	from vagabond import tuyen_dung as td
	from vagabond.khung.kiem_thu import thu_tuyen_dung_622 as t622

	goi = []
	zalo = types.SimpleNamespace(bao=lambda loai, chu_de, tieu_de, dong=None, **kw: goi.append(
		dict(kw, loai=loai, chu_de=chu_de, tieu_de=tieu_de, dong=dong)))
	site = t622._Site(uv=uv)
	with um.patch.dict(sys.modules, {"vagabond.kenh_zalo": zalo}), um.patch.object(td.frappe.utils, "now_datetime", lambda: bay_gio):
		import vagabond
		with um.patch.object(vagabond, "kenh_zalo", zalo, create=True):
			t622._chay(site, td.nhac_qua_han)
	return goi


@ca("v817 bậc nhắc ứng viên: quá 24 giờ nhắc Nhân sự; quá 3 ngày báo thêm Ban giám đốc, khoá riêng một lần, cùng điều kiện hỏi lại")
def _bac_ung_vien():
	from vagabond import tuyen_dung as td
	from vagabond.khung.kiem_thu import thu_tuyen_dung_622 as t622

	mot_ngay = dict(t622._hs(), name="UV-1", sdt="0909000001", ten_vi_tri="Thu ngân", trang_thai=td.MOI, da_an_danh=0,
		creation=t622.BAY_GIO - _dt.timedelta(hours=30))
	ba_ngay = dict(mot_ngay, name="UV-2", creation=t622.BAY_GIO - _dt.timedelta(hours=73))
	da_goi = dict(ba_ngay, name="UV-3", lien_he_luc=t622.BAY_GIO - _dt.timedelta(hours=1))
	goi = _chay_ung_vien([mot_ngay, ba_ngay, da_goi], t622.BAY_GIO)
	la("UV-1 chỉ bậc Nhân sự; UV-2 hai bậc; đã gọi thì không", sorted((g["nguon"], g["ma_tin"]) for g in goi),
		[("UV-1", "ns_ung_vien_qua_han"), ("UV-2", "bgd_ung_vien_qua_han"), ("UV-2", "ns_ung_vien_qua_han")])
	g = next(x for x in goi if x["ma_tin"] == "bgd_ung_vien_qua_han")
	la("khoá riêng bậc giám đốc, kiểm lại hồ sơ còn Mới nhận", (g["khoa"], g["kiem"]), ("ung-vien-qua-han-gd:UV-2", "ung_vien_moi"))
	dung("tiêu đề nói 3 ngày", g["tieu_de"] == "Hồ sơ quá 3 ngày chưa ai gọi")
	la("bậc giám đốc vào dòng gom ứng viên của Ban giám đốc", kz.GOP["bgd_ung_vien_qua_han"], "v18_bgd")
	dung("tin bậc giám đốc nằm trong danh sách xoá bản chép khi hết hạn lưu", "bgd_ung_vien_qua_han" in td.MA_TIN_TUYEN_DUNG)


@ca("v817 rà #779 nghiệm thu tin ứng viên 3 ngày: chỉ nhóm đã chọn rõ nhận; nhóm kho, nhóm để trống, không có đích thì không ghi tin nào")
def _ung_vien_chi_nhom_chon():
	from vagabond import tuyen_dung as td
	from vagabond.khung.kiem_thu import thu_tuyen_dung_622 as t622

	# Hồ sơ giả: còn Mới nhận 71 giờ (chưa tới bậc giám đốc), 73 giờ (tới), 73 giờ đã gọi (không nhắc).
	gio = t622.BAY_GIO
	hs = dict(t622._hs(), ho_ten="Ứng Viên Giả", sdt="0900000073", email="gia@vagabond.test", ten_vi_tri="Thu ngân",
		trang_thai=td.MOI, da_an_danh=0)
	chua_toi = dict(hs, name="UV-71", creation=gio - _dt.timedelta(hours=71))
	toi = dict(hs, name="UV-73", creation=gio - _dt.timedelta(hours=73))
	da_xu_ly = dict(hs, name="UV-73-goi", creation=gio - _dt.timedelta(hours=73), lien_he_luc=gio - _dt.timedelta(hours=2))
	goi = _chay_ung_vien([chua_toi, toi, da_xu_ly], gio)
	gd = [x for x in goi if x["ma_tin"] == "bgd_ung_vien_qua_han"]
	la("tới 72 giờ mới lên giám đốc, đã xử lý thì không", [x["nguon"] for x in gd], ["UV-73"])
	g = gd[0]
	chu = " ".join([g["tieu_de"]] + list(g["dong"] or []))
	for ten, gia in (("họ tên", "Ứng Viên Giả"), ("số điện thoại", "0900000073"), ("email", "gia@vagabond.test")):
		dung("tin không mang " + ten, gia not in chu)
	dung("tin có vị trí và thời gian chờ", "Vị trí: Thu ngân" in chu and "đã chờ 73 giờ" in chu)
	dung("tin có đường mở hồ sơ", bool(g.get("link")))
	# Lượt sau cùng hồ sơ: cùng khoá, sổ tin chống trùng nên chỉ gửi một lần.
	goi2 = _chay_ung_vien([toi], gio + _dt.timedelta(hours=5))
	la("lượt sau cùng khoá (một lần)", [x["khoa"] for x in goi2 if x["ma_tin"] == "bgd_ung_vien_qua_han"], [g["khoa"]])

	tin = {"loai": g["loai"], "chu_de": g["chu_de"], "tieu_de": g["tieu_de"], "dong": g["dong"], "link": g["link"],
		"khoa": g["khoa"], "kiem": g["kiem"], "nguon": g["nguon"], "ma_tin": g["ma_tin"]}
	n = t562.nhom
	ma_tran = [
		("nhóm kho (chỉ tích việc kho)", [n(ten_nhom="Kho", tin_nhan="v11_kho")], []),
		("nhóm kiểm kê cũ của giám đốc (chỉ tích bậc hai kiểm kê)", [n(ten_nhom="GĐ", tin_nhan="bgd_kiem_ke_qua_han")], []),
		("nhóm để trống Tin nhận, bộ lọc trống", [n(ten_nhom="Cũ")], []),
		("nhóm để trống Tin nhận, lọc đúng loại việc và chủ đề tuyển dụng", [n(ten_nhom="Cũ", loai_tin="viec", chu_de="tuyen_dung")], []),
		("không có nhóm nào", [], []),
		("nhóm tuyển dụng đã tích rõ dòng gom", [n(ten_nhom="TD", chat_id="c9", tin_nhan="v18_bgd")], ["c9"]),
		("nhóm đã tích rõ mã tin", [n(ten_nhom="TD", chat_id="c9", tin_nhan="bgd_ung_vien_qua_han")], ["c9"]),
		("đủ loại nhóm, chỉ nhóm chọn rõ nhận", [n(ten_nhom="Kho", tin_nhan="v11_kho"), n(ten_nhom="Cũ"),
			n(ten_nhom="TD", chat_id="c9", tin_nhan="v18_bgd")], ["c9"]),
	]
	for ten, ds, mong in ma_tran:
		goi_z, chen, _ = t562._chay(ds, tin)
		la(ten + ": nhóm nhận", [c for c, _ in goi_z], mong)
		la(ten + ": số dòng ghi sổ", len(chen), len(mong))
		dung(ten + ": cùng luật kenh_zalo.co_nhom_nhan", bool(kz.chon_nhom(ds, tin["loai"], tin["chu_de"], tin["ma_tin"])) == bool(mong))
	# Cùng luật bên JS (thẻ nhóm, ô chọn) và cùng danh sách tin chỉ khi tích.
	js = _node("var m=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify([m.map(function(c){"
		"return V.coNhomZalo({zalo_nhom:c[1]},'viec','tuyen_dung','bgd_ung_vien_qua_han');}),Object.keys(V.ZALO_CHI_KHI_TICH)]))",
		json.dumps([[t, d] for t, d, _ in ma_tran]))
	la("coNhomZalo (JS) cùng kết quả", js[0], [bool(m) for _, _, m in ma_tran])
	la("ZALO_CHI_KHI_TICH (JS) trùng CHI_KHI_TICH", sorted(js[1]), sorted(kz.CHI_KHI_TICH))
	la("bản vá không còn tự tích tin này theo mốc", "bgd_ung_vien_qua_han" in kz.TIN_MOC, False)
	# Tin Nhân sự 24 giờ giữ luật cũ (nhóm để trống bộ lọc vẫn nhận).
	ns = next(x for x in goi if x["ma_tin"] == "ns_ung_vien_qua_han" and x["nguon"] == "UV-73")
	dung("tin Nhân sự 24 giờ giữ luật cũ", bool(kz.chon_nhom([n(ten_nhom="Cũ")], ns["loai"], ns["chu_de"], ns["ma_tin"])))


@ca("v817 bậc nhắc kiểm kê: bậc hai mặc định 72 giờ (3 ngày); dòng còn 48 cũ nâng lên 72, dòng người dùng đặt khác giữ nguyên")
def _bac_kiem_ke():
	from vagabond import viec_tu_dong as vtd

	mac = next(v for v in vtd.VIEC if v["ma"] == "duyet_kiem_ke")
	la("mặc định bậc một 24, bậc hai 72", (mac["han"], mac["han2"]), ("24", "72"))
	la("cấu hình chưa sửa dùng 72", next(c for c in vtd.gop_cau_hinh([]) if c["ma"] == "duyet_kiem_ke")["han2"], "72")
	la("dòng đặt 60 giữ 60", next(c for c in vtd.gop_cau_hinh([{"ma": "duyet_kiem_ke", "han": "24", "han2": "60"}])
		if c["ma"] == "duyet_kiem_ke")["han2"], "60")
	doi = []
	ds = [{"name": "A", "ma": "duyet_kiem_ke", "han2": "48"}, {"name": "B", "ma": "duyet_kiem_ke", "han2": "60"}]

	def ga(dt, filters=None, pluck=None, **k):
		return [r[pluck] for r in ds if all(r.get(x) == y for x, y in (filters or {}).items() if x in ("ma", "han2"))]
	f = vtd.frappe
	db = types.SimpleNamespace(set_value=lambda dt, ten, o, v, update_modified=True: doi.append((ten, o, v)))
	with patch.object(f, "get_all", ga, create=True), patch.object(f, "db", db, create=True):
		la("một dòng đổi", vtd.nang_bac_hai_kiem_ke(), 1)
	la("chỉ dòng còn 48", doi, [("A", "han2", "72")])


# ------------------------------------------------------------ CHUỖI BƯỚC (đợt 4)

@ca("v817 phiếu chi: bước tới lượt (chờ duyệt, chờ chuyển, trả lại) đi ngay đúng bộ phận; bước cuối đã chi vào tin gộp 22:00 riêng")
def _chuoi_phieu_chi():
	for m in ("bgd_app_cho_duyet", "kt_app_da_duyet", "kt_app_tra_lai", "kt_de_nghi_chi"):
		dung("%s đi ngay" % m, m not in tin_gop.GIO_GOM)
	la("chờ giám đốc duyệt chỉ tới dòng của Ban giám đốc", kz.GOP["bgd_app_cho_duyet"], "v1_bgd")
	for m in ("kt_app_da_chi", "kt_de_nghi_chi_da_chi"):
		la("%s gom 22:00" % m, tin_gop.GIO_GOM[m], ("22:00",))
	con = [{"ma_tin": "kt_app_da_chi", "noi_dung": kz.soan_tin("ban_tin", "Đã chi APP-1", [], "https://erp/a/1")},
		{"ma_tin": "kt_xuat_huy_gia_von", "noi_dung": kz.soan_tin("ban_tin", "Xuất huỷ PXH-1", [], "https://erp/a/2")},
		{"ma_tin": "kt_de_nghi_chi_da_chi", "noi_dung": kz.soan_tin("ban_tin", "Đã chi DNC-1", [], "https://erp/a/3")}]
	ra = kz.soan_lo_gom(con, "14/12")
	la("hai tin gộp: đã chi, nhật ký kho của kế toán", [x[1] for x in ra], [[0, 2], [1]])
	dung("tiêu đề riêng cho đã chi", "Phiếu chi, đề nghị chi đã chi trong ngày (22:00) 14/12" in ra[0][0])
	dung("không gắn tiêu đề việc cần làm cho tin đã xong", "tới lượt bạn" not in ra[0][0])
