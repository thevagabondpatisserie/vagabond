# -*- coding: utf-8 -*-
"""v930 (anh Việt chốt 21/12/2026, issue #890): tin việc gửi Zalo riêng ĐÚNG người giữ việc,
và tin Hồ sơ thanh toán ở mọi bước (tin_ho_so_tt.py).

Ca chạy hàm THẬT (nguoi_giu.*, tin_ho_so_tt.ke_hoach, kenh_zalo._ghi_hop_thu, rieng_con_nhan,
zalo_rieng.dong_noi_nhan), chỉ thay tầng Frappe bằng bản giả. Tên, mã chat, mã hồ sơ là dữ
liệu giả cùng dạng.

Bẫy chốt:
- có người giữ hợp lệ thì CHỈ người đó nhận Zalo riêng, đồng nghiệp cùng phòng không nhận;
- người giữ chưa nối Zalo thì nhận chuông app và tin xuống bậc sau, hết bậc thì cả phòng (không mất tin);
- người giữ khác bộ phận của tin (người lập bên Thu mua nhận tin kế toán) vẫn nhận, và lúc gửi
  máy kiểm theo người chứ không theo bộ phận (không bị bỏ vì "không còn nhận");
- người đã tắt loại tin thì không bị gửi đích danh;
- nhóm Zalo đã tích loại tin vẫn nhận như cũ;
- tin hồ sơ: đúng mã, đúng bậc, link mở đúng hồ sơ kèm bước, tin Thu mua không mang số tiền.
"""
import json
import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import sys  # noqa: E402

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import nguoi_giu as ng  # noqa: E402
from vagabond import tin_gop  # noqa: E402
from vagabond import tin_ho_so_tt as th  # noqa: E402
from vagabond import zalo_rieng as zr  # noqa: E402

TG = kz.TIN_GOP
GOI = Path(__file__).resolve().parents[2]


def _nguoi(user, pb, chat, tat=""):
	return zr.dong_noi_nhan({"user": user, "ten": "Người " + user[:3], "phong_ban": pb, "chat_id": chat,
		"tat_ma": tat, "bot": "1"}, TG)


KT1 = _nguoi("kt1@vi-du.vn", "Kế toán - TV", "u-kt1")
KT2 = _nguoi("kt2@vi-du.vn", "Kế toán - TV", "u-kt2")
TM1 = _nguoi("tm1@vi-du.vn", "Thu mua - TV", "u-tm1")
NHOM_KT = {"ten_nhom": "Nhóm kế toán", "chat_id": "g-kt", "bat": 1, "tin_nhan": "v1_kt"}


def _nhan(ma):
	return kz.chon_nhom([NHOM_KT, KT1, KT2, TM1], None, None, ma)


@ca("v930 chuẩn hoá bậc người giữ: một người, một bậc nhiều người, nhiều bậc; bỏ rỗng và trùng")
def _bac():
	la("một người", ng.cac_bac("a@x"), [["a@x"]])
	la("một bậc", ng.cac_bac(["a@x", "b@x", "a@x", ""]), [["a@x", "b@x"]])
	la("nhiều bậc, bỏ bậc rỗng", ng.cac_bac([["a@x"], [], [""], ["b@x"]]), [["a@x"], ["b@x"]])
	la("trống", ng.cac_bac(None), [])
	la("chuỗi trắng", ng.cac_bac("  "), [])


@ca("v930 có người giữ có Zalo: chỉ người đó nhận, đồng nghiệp cùng phòng không nhận, nhóm Zalo vẫn nhận")
def _dung_nguoi():
	ma = "kt_hstt_cho_kiem"
	la("đối chứng: không người giữ thì cả phòng và nhóm", sorted(n["chat_id"] for n in _nhan(ma)), ["g-kt", "u-kt1", "u-kt2"])
	ra, chuong, i = ng.chon(_nhan(ma), [KT1, KT2, TM1], [["kt2@vi-du.vn"]], ma, kz.GOP)
	la("chỉ kt2 và nhóm", sorted(n["chat_id"] for n in ra), ["g-kt", "u-kt2"])
	la("dòng riêng mang người giữ", [n.get("nguoi_giu") for n in ra if n.get("rieng")], ["kt2@vi-du.vn"])
	la("không chuông", chuong, [])
	la("bậc đầu", i, 0)


@ca("v930 người giữ chưa nối Zalo: chuông app cho người đó, Zalo xuống bậc sau; hết bậc thì cả phòng")
def _xuong_bac():
	ma = "kt_hstt_da_duyet"
	ra, chuong, i = ng.chon(_nhan(ma), [KT1, KT2], [["chua-noi@vi-du.vn"], ["kt1@vi-du.vn"]], ma, kz.GOP)
	la("bậc hai nhận Zalo", [n["chat_id"] for n in ra if n.get("rieng")], ["u-kt1"])
	la("bậc hai không còn ai thiếu Zalo", chuong, [])
	la("bậc đã dùng", i, 1)
	ra, chuong, i = ng.chon(_nhan(ma), [KT1, KT2], [["chua-noi@vi-du.vn"]], ma, kz.GOP)
	la("hết bậc thì cả phòng như cũ", sorted(n["chat_id"] for n in ra), ["g-kt", "u-kt1", "u-kt2"])
	la("người giữ bậc đầu vẫn nhận chuông", chuong, ["chua-noi@vi-du.vn"])
	la("không bậc nào dùng", i, None)
	ra, chuong, i = ng.chon(_nhan(ma), [KT1, KT2], [], ma, kz.GOP)
	la("bậc rỗng (đã lọc hết vì nghỉ việc, mất vai) thì cả phòng", len(ra), 3)
	la("không chuông", chuong, [])


@ca("v930 người giữ khác bộ phận của tin vẫn nhận; người đã tắt loại tin không bị gửi đích danh")
def _khac_bo_phan():
	ma = "kt_hstt_cho_kiem"
	la("đối chứng: Thu mua không nhận tin kế toán theo bộ phận", [n["chat_id"] for n in _nhan(ma) if n["chat_id"] == "u-tm1"], [])
	ra, _, _ = ng.chon(_nhan(ma), [KT1, KT2, TM1], [["tm1@vi-du.vn"]], ma, kz.GOP)
	la("đích danh người Thu mua", [n["chat_id"] for n in ra if n.get("rieng")], ["u-tm1"])
	tat = _nguoi("kt1@vi-du.vn", "Kế toán - TV", "u-kt1", tat=kz.GOP[ma])
	ra, chuong, _ = ng.chon(kz.chon_nhom([tat, KT2], None, None, ma), [tat, KT2], [["kt1@vi-du.vn"]], ma, kz.GOP)
	la("đã tắt thì không nhận đích danh, rơi về cả phòng còn lại", [n["chat_id"] for n in ra], ["u-kt2"])
	la("người tắt nhận chuông thay", chuong, ["kt1@vi-du.vn"])


@ca("v930 lúc gửi: dòng đích danh kiểm theo người, không theo bộ phận; đổi chủ Zalo hay tắt loại thì bỏ")
def _luc_gui():
	ma = "kt_hstt_cho_kiem"
	dung("đối chứng: không đích danh thì Thu mua bị bỏ", not kz.rieng_con_nhan(TM1, ma))
	dung("đích danh đúng người thì gửi", kz.rieng_con_nhan(TM1, ma, "tm1@vi-du.vn"))
	dung("Zalo nay của người khác thì bỏ", not kz.rieng_con_nhan(TM1, ma, "kt1@vi-du.vn"))
	tat = _nguoi("tm1@vi-du.vn", "Thu mua - TV", "u-tm1", tat=kz.GOP[ma])
	dung("đã tắt loại thì bỏ", not kz.rieng_con_nhan(tat, ma, "tm1@vi-du.vn"))
	dung("dòng nhóm giữ luật cũ", kz.rieng_con_nhan(NHOM_KT, ma, "tm1@vi-du.vn"))


@ca("v930 người nối chưa gắn bộ phận: có dòng để nhận tin đích danh, nhưng không bao giờ nhận tin theo bộ phận")
def _chua_gan():
	r = _nguoi("moi@vi-du.vn", "", "u-moi")
	dung("có dòng", bool(r))
	la("ô Tin nhận không trống (trống là nhận tất)", r["tin_nhan"], zr.KHONG_NHAN_BO_PHAN)
	la("không nhận tin nào theo bộ phận", [m for m in kz.TIN if kz.chon_nhom([r], None, None, m)], [])
	dung("nhận đích danh", ng.nhan_ca_nhan(r, "kt_hstt_cho_kiem", kz.GOP))
	dung("mã đặc biệt không trùng mã tin hay mã gom", zr.KHONG_NHAN_BO_PHAN not in kz.TIN and zr.KHONG_NHAN_BO_PHAN not in TG)
	la("thiếu mã chat thì không có dòng", _nguoi("moi@vi-du.vn", "", " "), None)


@ca("v930 bảng người giữ mảng: đọc chuỗi hỏng không ném lỗi, mảng lạ bỏ; lưu chặn tài khoản tắt và quá 10 người")
def _bang():
	la("chuỗi hỏng", ng.doc_bang("{x"), {})
	la("không phải dict", ng.doc_bang("[1]"), {})
	la("mảng lạ bỏ, trùng bỏ", ng.doc_bang(json.dumps({"kt_cong_no": ["a@x", "a@x"], "la": ["b@x"]})), {"kt_cong_no": ["a@x"]})
	la("mảng trống bỏ", ng.doc_bang(json.dumps({"kt_tien": []})), {})
	la("lưu hợp lệ", ng.sach_bang("kt_tien", ["a@x"], {"a@x"}), ("kt_tien", ["a@x"]))
	la("lưu rỗng là gửi cả phòng", ng.sach_bang("kt_tien", [], set()), ("kt_tien", []))
	for nhan, a in (("mảng lạ", ("la", [], set())), ("tài khoản tắt", ("kt_tien", ["tat@x"], {"a@x"})),
			("quá 10 người", ("kt_tien", ["u%d@x" % i for i in range(11)], {"u%d@x" % i for i in range(11)}))):
		try:
			ng.sach_bang(*a)
			dung("chặn " + nhan, False)
		except ValueError:
			pass
	la("bậc từ mảng", ng.bac_tu_mang({"kt_cong_no": ["a@x"]}, "kt_cong_no"), ["a@x"])
	la("bậc từ mảng trống", ng.bac_tu_mang({}, "kt_cong_no"), [])
	for m, v in ng.MANG.items():
		dung("bộ phận mảng %s có trong BO_PHAN" % m, v[0] in kz.BO_PHAN)


HS = {"name": "APP-261221-000007", "ncc_ten": "Nhà cung cấp Giả", "loai": "NCC", "tong_tien": 1250000, "con_lai": 0,
	"nguoi_tao": "tm1@vi-du.vn", "fin_boi": "kt1@vi-du.vn", "fin_ten": "Kế toán Một", "gd_ds": ["gd@vi-du.vn"],
	"ly_do_tu_choi": "Thiếu hoá đơn", "lan": "2026-12-21 10:00:00"}


@ca("v930 tin Hồ sơ thanh toán: mỗi bước đúng mã, đúng người giữ, link mở đúng hồ sơ kèm bước; nháp, huỷ, đứng yên không báo")
def _ho_so():
	k = th.ke_hoach("Nhap", "Cho ke toan", HS)
	la("A1 mã", k["ma_tin"], "kt_hstt_cho_kiem")
	la("A1 người giữ mảng Công nợ", k["mang"], "kt_cong_no")
	la("A1 trừ người lập", k["tru_giu"], ["tm1@vi-du.vn"])
	la("A1 link", k["link"], "/ho-so-thanh-toan?mo=APP-261221-000007&buoc=Cho+ke+toan")
	la("A2 không nhắn từng hồ sơ, gộp vào tin 17:00 (v1035)", th.ke_hoach("Cho ke toan", "Cho giam doc", HS), None)
	k = th.ke_hoach("Da duyet", "Cho giam doc", dict(HS, ky_lai=1))
	la("A2 đổi tài khoản nhận: mã", k["ma_tin"], "bgd_hstt_cho_duyet")
	la("A2 người có vai giám đốc", k["nguoi_giu"], [["gd@vi-du.vn"]])
	la("A2 trừ người lập và người ký kế toán", k["tru_giu"], ["tm1@vi-du.vn", "kt1@vi-du.vn"])
	k = th.ke_hoach("Cho giam doc", "Da duyet", HS)
	la("A3 về đúng kế toán đã kiểm", (k["ma_tin"], k["nguoi_giu"], k["mang"]), ("kt_hstt_da_duyet", [["kt1@vi-du.vn"]], "kt_cong_no"))
	k = th.ke_hoach("Cho giam doc", "Tu choi", HS)
	la("A4 về người lập", (k["ma_tin"], k["nguoi_giu"]), ("tm_hstt_tra_lai", [["tm1@vi-du.vn"]]))
	dung("A4 có lý do", any("Thiếu hoá đơn" in d for d in k["dong"]))
	k = th.ke_hoach("Da duyet", "Da thanh toan", HS)
	la("A5 bản tin về người lập", (k["ma_tin"], k["loai"], k["nguoi_giu"]), ("tm_hstt_da_chi", "thong_bao", [["tm1@vi-du.vn"]]))
	dung("A5 vào nhật ký 22:00", tin_gop.GIO_GOM.get("tm_hstt_da_chi") == ("22:00",))
	for cu, moi in (("Cho ke toan", "Huy"), ("Tu choi", "Nhap"), ("Cho ke toan", "Cho ke toan"), (None, "Nhap")):
		la("không báo %s -> %s" % (cu, moi), th.ke_hoach(cu, moi, HS), None)
	t = th.ke_hoach_thu_loi(HS, "Nhà cung cấp chưa có email")
	la("thư lỗi về người lập", (t["ma_tin"], t["nguoi_giu"], t["kiem"]), ("tm_hstt_thu_loi", [["tm1@vi-du.vn"]], "hstt_thu_chua_gui"))


@ca("v930 Một bước, một tin: khoá khác nhau giữa các bước và giữa hai lần gửi lại sau từ chối")
def _khoa():
	k1 = th.ke_hoach("Nhap", "Cho ke toan", HS)["khoa"]
	k2 = th.ke_hoach("Tu choi", "Cho ke toan", dict(HS, lan="2026-12-22 08:00:00"))["khoa"]
	k3 = th.ke_hoach("Da duyet", "Cho giam doc", dict(HS, ky_lai=1))["khoa"]
	la("ba khoá khác nhau", len({k1, k2, k3}), 3)


@ca("v930 tin Thu mua không mang số tiền; tin kế toán, giám đốc có số tiền; mọi mã có kiểm lại, có trong danh mục và mã gom")
def _tien_va_danh_muc():
	for cu, moi in (("Cho giam doc", "Tu choi"), ("Da duyet", "Da thanh toan")):
		k = th.ke_hoach(cu, moi, HS)
		nd = kz.soan_tin(k["loai"], k["tieu_de"], k["dong"], k["link"])
		la("%s không lọt số tiền" % k["ma_tin"], kz.bo_dong_tien(nd)[1], 0)
		dung("%s là tin Thu mua" % k["ma_tin"], kz.TIN[k["ma_tin"]][0] == "Thu mua")
	dung("kế toán có số tiền", any("1.250.000" in d for d in th.ke_hoach("Nhap", "Cho ke toan", HS)["dong"]))
	for ma in ("kt_hstt_cho_kiem", "bgd_hstt_cho_duyet", "kt_hstt_da_duyet", "tm_hstt_tra_lai", "tm_hstt_thu_loi", "tm_hstt_da_chi"):
		dung("%s có trong TIN" % ma, ma in kz.TIN)
		dung("%s có mã gom" % ma, ma in kz.GOP)
	for kiem in ("hstt_cho_ke_toan", "hstt_cho_giam_doc", "hstt_con_cho_gd", "hstt_da_duyet", "hstt_tu_choi", "hstt_thu_chua_gui"):
		dung("kiểm %s có hàm" % kiem, kiem in kz.DIEU_KIEN and hasattr(th, kz.DIEU_KIEN[kiem].rsplit(".", 1)[1]))


class _Doc:
	def __init__(self, d):
		self.d = d

	def insert(self, **k):
		GHI.append(self.d)
		return self


GHI = []


@ca("v930 _ghi_hop_thu: có người giữ thì ghi đúng một dòng riêng mang nguoi_giu cùng nhóm; người chưa nối có dòng chuông riêng và chuông sau commit")
def _ghi():
	f = kz.frappe
	GHI.clear()
	sau = []
	tin = {"loai": "viec", "chu_de": "cong_no", "tieu_de": "Hồ sơ chờ kế toán kiểm", "dong": [], "link": "/ho-so-thanh-toan?mo=APP-1",
		"khoa": "hstt:APP-1:Cho ke toan:1", "ma_tin": "kt_hstt_cho_kiem", "bac": [["chua-noi@vi-du.vn", "kt2@vi-du.vn"]]}
	db = f.db
	with patch.object(kz, "_cac_nhom", lambda: [dict(NHOM_KT), dict(KT1), dict(KT2), dict(TM1)]), \
			patch.object(f, "get_doc", lambda d: _Doc(d), create=True), \
			patch.object(f, "generate_hash", lambda length=8: "h" * length, create=True), \
			patch.object(db, "savepoint", lambda sp: None, create=True), \
			patch.object(db, "after_commit", type("AC", (), {"add": staticmethod(lambda fn: sau.append(fn))})(), create=True), \
			patch("vagabond.lien_ket_app.doi_mot_link", lambda x: "https://app.vi-du.vn" + x), \
			patch("vagabond.lien_ket_app.doi_tin", lambda x: x):
		kz._ghi_hop_thu(dict(tin))
	gui = [g for g in GHI if g["trang_thai"] == kz.CHO_GUI]
	la("gửi Zalo cho nhóm và đúng kt2", sorted(g["chat_id"] for g in gui), ["g-kt", "u-kt2"])
	la("dòng riêng mang người giữ, dòng nhóm trống", sorted((g["chat_id"], g["nguoi_giu"]) for g in gui),
		[("g-kt", ""), ("u-kt2", "kt2@vi-du.vn")])
	# v1183: người giữ chưa nối Zalo có đúng một dòng chuông của riêng họ, dòng này không gửi đi đâu.
	la("người chưa nối: một dòng chuông trong app", [(g["chat_id"], g["nguoi_giu"], g["trang_thai"]) for g in GHI if g not in gui],
		[("", "chua-noi@vi-du.vn", kz.TRONG_APP)])
	goi = []
	with patch.object(ng, "bao_chuong", lambda u, td, lk, kh: goi.append((u, lk))):
		for fn in sau:
			fn()
	la("chuông sau commit cho người chưa nối, đường đã đổi sang app", goi, [(["chua-noi@vi-du.vn"], "https://app.vi-du.vn/ho-so-thanh-toan?mo=APP-1")])

	# v1420 (Codex #1475): nhịp nền gọi lại cùng khoá mỗi giờ, dòng chuông đã có thì điện thoại không rung lần hai.
	class _Trung(_Doc):
		def insert(self, **k):
			raise f.DuplicateEntryError("trùng khoá")
	sau.clear()
	with patch.object(kz, "_cac_nhom", lambda: []), patch.object(f, "get_doc", lambda d: _Trung(d), create=True), \
			patch.object(f, "DuplicateEntryError", type("Dup", (Exception,), {}), create=True), \
			patch.object(f, "generate_hash", lambda length=8: "h" * length, create=True), \
			patch.object(db, "savepoint", lambda sp: None, create=True), patch.object(db, "rollback", lambda **k: None, create=True), \
			patch.object(db, "after_commit", type("AC", (), {"add": staticmethod(lambda fn: sau.append(fn))})(), create=True), \
			patch("vagabond.lien_ket_app.doi_mot_link", lambda x: x), patch("vagabond.lien_ket_app.doi_tin", lambda x: x):
		kz._ghi_hop_thu(dict(tin, chi_app=1))
	la("gọi lại cùng khoá: không rung", len(sau), 0)
	GHI.clear()
	with patch.object(kz, "_cac_nhom", lambda: [dict(NHOM_KT), dict(KT1), dict(KT2)]), \
			patch.object(f, "get_doc", lambda d: _Doc(d), create=True), \
			patch.object(f, "generate_hash", lambda length=8: "h" * length, create=True), \
			patch.object(db, "savepoint", lambda sp: None, create=True), \
			patch("vagabond.lien_ket_app.doi_mot_link", lambda x: x), patch("vagabond.lien_ket_app.doi_tin", lambda x: x):
		kz._ghi_hop_thu({k: v for k, v in tin.items() if k != "bac"})
	la("đối chứng: không có bậc thì cả phòng như cũ", sorted(g["chat_id"] for g in GHI), ["g-kt", "u-kt1", "u-kt2"])


def _node(ma):
	r = subprocess.run(["node", "-e", ma, str(GOI / "public/js/bep/19-ho-so-tt.js")], capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


LAY = (
	"var src=require('fs').readFileSync(process.argv[1],'utf8');"
	"function lay(t){var d=src.search(new RegExp('function '+t+'\\\\('));var i=src.indexOf('{',d),s=0;"
	"for(var j=i;j<src.length;j++){if(src[j]==='{')s++;else if(src[j]==='}'){s--;if(!s)return src.slice(d,j+1);}}}"
	"var v=src.slice(src.indexOf('var HS_TT_TEN'),src.indexOf('\\n',src.indexOf('var HS_TT_TEN')));"
	"eval(v+lay('hsMoTuDiaChi')+lay('hsDaQuaBuoc'));"
)


@ca("v930 màn Hồ sơ thanh toán đọc ?mo=&buoc= từ tin Zalo; mở lúc hồ sơ đã sang bước khác thì ghi ai đã xử lý")
def _js_mo():
	r = _node(LAY + "process.stdout.write(JSON.stringify(["
		"hsMoTuDiaChi('?mo=APP-261221-000007&buoc=Cho+ke+toan','/ho-so-thanh-toan'),"
		"hsMoTuDiaChi('?mo=APP-1&buoc=la','/ho-so-thanh-toan/'),"
		"hsMoTuDiaChi('?mo=APP-1','/tuyen-dung'),"
		"hsMoTuDiaChi('?mo=<script>','/ho-so-thanh-toan'),"
		"hsDaQuaBuoc({trang_thai:'Cho giam doc',nhan:'Chờ giám đốc duyệt',fin_ten:'Kế toán Một',fin_luc:'2026-12-21 10:05:00'},'Cho ke toan'),"
		"hsDaQuaBuoc({trang_thai:'Cho ke toan'},'Cho ke toan'),"
		"hsDaQuaBuoc({trang_thai:'Tu choi',nhan:'Từ chối'},'')]))")
	la("đọc mã và bước", r[0], {"mo": "APP-261221-000007", "buoc": "Cho ke toan"})
	la("bước lạ bỏ, dấu / cuối vẫn nhận", r[1], {"mo": "APP-1", "buoc": ""})
	la("đường màn khác không nhận", r[2], None)
	la("mã lạ không nhận", r[3], None)
	la("đã sang bước khác", r[4], "Hồ sơ này đã sang bước Chờ giám đốc duyệt, do Kế toán Một xử lý lúc 10:05. Không cần làm lại bước cũ.")
	la("vẫn đúng bước thì không báo", r[5], "")
	la("không có bước thì không báo", r[6], "")
	nguon = (GOI / "public/js/bep/19-ho-so-tt.js").read_text(encoding="utf-8")
	dung("scrHoSoTT mở thẳng hồ sơ khi có HS_MO", "if (HS_MO) {" in nguon and "return go(function () { return scrHoSoTTView(moNgay.mo, hsCuaDoc); });" in nguon)
	dung("đường màn có trong VGB_DUONG", "'ho-so-thanh-toan': 'APPTT'" in (GOI / "public/js/bep/02-trang-chu.js").read_text(encoding="utf-8"))
	dung("hồ sơ gọi báo ở on_update", "bao_doi_buoc(self)" in (GOI / "vagabond/doctype/vagabond_ho_so_tt/vagabond_ho_so_tt.py").read_text(encoding="utf-8"))


@ca("v930 (Codex #915) số còn phải chuyển 0 là 0: tin đã duyệt không bảo chuyển tổng tiền; ô còn lại trống mới lấy tổng")
def _so_du_khong():
	k = th.ke_hoach("Cho giam doc", "Da duyet", HS)
	nd = " | ".join(k["dong"])
	dung("còn 0: không ghi cần chuyển tổng", "Số tiền cần chuyển: 1.250.000" not in nd)
	dung("còn 0: báo hoàn tất quyết toán, không chuyển khoản", "Không còn tiền phải chuyển" in nd and "không chuyển khoản" in nd)
	dung("còn 0: không có câu chuyển khoản hoặc lô chi", "chuyển khoản hoặc thêm vào lô chi" not in nd)
	k = th.ke_hoach("Cho giam doc", "Da duyet", dict(HS, con_lai=None))
	dung("ô trống: lấy tổng", "Số tiền cần chuyển: 1.250.000 đ" in k["dong"])
	k = th.ke_hoach("Cho giam doc", "Da duyet", dict(HS, con_lai=400000))
	dung("trừ một phần: số còn lại", "Số tiền cần chuyển: 400.000 đ" in k["dong"])
	k = th.ke_hoach("Nhap", "Cho ke toan", dict(HS, con_lai=400000))
	la("kế toán thấy cả tổng và số còn phải chuyển", [d for d in k["dong"] if d.endswith(" đ")],
		["Tổng đề nghị: 1.250.000 đ", "Còn phải chuyển sau trừ tạm ứng: 400.000 đ"])
	k = th.ke_hoach("Nhap", "Cho ke toan", dict(HS, con_lai=1250000))
	la("không trừ tạm ứng: một dòng số tiền", [d for d in k["dong"] if d.endswith(" đ")], ["Số tiền: 1.250.000 đ"])
	la("phai_chuyen 0 giữ 0", th.phai_chuyen({"tong_tien": 5, "con_lai": 0}), 0.0)


class _HsGia:
	def __init__(self):
		self.trang_thai = "Da duyet"
		self.name = "APP-261221-000007"
		self.ten_nhan = self.stk_nhan = self.ngan_hang_nhan = "-"
		self.ghi = []

	def get(self, k, d=None):
		return getattr(self, k, d)

	def db_set(self, k, v, update_modified=True):
		setattr(self, k, v)
		self.ghi.append(k)


@ca("v930 (Codex #915) đổi tài khoản nhận sau khi đã duyệt: hồ sơ về Chờ giám đốc VÀ có tin duyệt lại, khoá mới không trùng tin cũ")
def _ky_lai():
	from vagabond import ho_so_tt as hst

	phat = []
	doc = _HsGia()
	with patch.object(th, "_hs", lambda d: dict(HS)), patch.object(th, "_phat", lambda kh: phat.append(kh)), \
			patch.object(th.frappe.utils, "now", lambda: "2026-12-22 09:00:00.123456", create=True):
		hst._doi_tk_thi_ky_lai(doc)
	la("hạ về chờ giám đốc", doc.trang_thai, "Cho giam doc")
	la("đúng một tin", len(phat), 1)
	k = phat[0]
	la("mã tin giám đốc", k["ma_tin"], "bgd_hstt_cho_duyet")
	dung("tiêu đề ghi duyệt lại", "duyệt lại" in k["tieu_de"])
	dung("có dòng đổi tài khoản", any("Tài khoản nhận tiền vừa đổi" in d for d in k["dong"]))
	dung("khoá khác tin duyệt lại của lần đổi trước",
		k["khoa"] != th.ke_hoach("Da duyet", "Cho giam doc", dict(HS, ky_lai=1))["khoa"])
	phat.clear()
	doc2 = _HsGia()
	doc2.trang_thai = "Cho ke toan"
	with patch.object(th, "_hs", lambda d: dict(HS)), patch.object(th, "_phat", lambda kh: phat.append(kh)):
		hst._doi_tk_thi_ky_lai(doc2)
	la("đối chứng: chưa duyệt thì không hạ bước, không tin", (doc2.trang_thai, phat), ("Cho ke toan", []))
	nguon = (GOI / "ho_so_tt.py").read_text(encoding="utf-8")
	la("hai cửa đổi tài khoản đều qua _doi_tk_thi_ky_lai", nguon.count("cu_tk = _doi_tk_thi_ky_lai(doc)"), 2)


@ca("v930 (Codex #915) lưu người giữ: khoá, đọc bằng for update, ghi, COMMIT rồi mới nhả khoá")
def _luu_thu_tu():
	f = ng.frappe
	vet = []

	def sql(q, a=None):
		q1 = " ".join(q.split())
		if "get_lock" in q1:
			vet.append("khoa")
			return [[1]]
		if "release_lock" in q1:
			vet.append("nha")
			return [[1]]
		vet.append("doc_for_update" if q1.endswith("for update") else "doc")
		return [['{"kt_tien": ["kt2@vi-du.vn"]}']]
	luu = {}
	with patch.object(ng, "_sua_duoc", lambda: True), patch.object(ng, "danh_sach_mang", lambda: "ok"), \
			patch.object(f, "get_all", lambda *a, **k: ["kt1@vi-du.vn", "kt2@vi-du.vn"], create=True), \
			patch.object(f.db, "sql", sql, create=True), \
			patch.object(f.db, "commit", lambda: vet.append("commit"), create=True), \
			patch.object(f, "defaults", type("D", (), {"set_global_default": staticmethod(
				lambda k, v: (vet.append("ghi"), luu.update({k: v})))}), create=True):
		ng.luu_mang("kt_cong_no", json.dumps(["kt1@vi-du.vn"]))
	la("thứ tự", vet, ["khoa", "doc_for_update", "ghi", "commit", "nha"])
	la("giữ mảng người khác vừa lưu", json.loads(luu[ng.KHOA]), {"kt_tien": ["kt2@vi-du.vn"], "kt_cong_no": ["kt1@vi-du.vn"]})
