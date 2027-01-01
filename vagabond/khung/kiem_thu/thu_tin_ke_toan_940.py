# -*- coding: utf-8 -*-
"""v940 (bộ tin Kế toán trưởng, docs/nghiep-vu/bo-tin-theo-vi-tri/02, anh Việt duyệt 21/12/2026):
tin kế toán đi theo người giữ mảng, đề nghị chi tới đúng người giữ bước, link mở thẳng phiếu.

Ca chạy hàm THẬT (kenh_zalo.bao, kenh_zalo._ghi_hop_thu, de_nghi_chi._bao_zalo, _bao_da_chi,
hoan_tien._bao_ke_toan, vgbMoTuDiaChi trong node), chỉ thay tầng Frappe bằng bản giả. Tên người,
mã phiếu là dữ liệu giả cùng dạng.

Bẫy chốt:
- tin kế toán không tự chỉ người giữ thì đi người giữ mảng, đúng mảng theo một nguồn MANG_CUA_MA;
  nơi phát đã chỉ người (hồ sơ thanh toán, đề nghị chi) hay gửi một chat (chi_chat) thì không bị
  thêm mảng;
- đề nghị chi: chờ mua hàng, chờ giám đốc tới đúng người có vai bước đó (bỏ quản trị hệ thống),
  chờ kế toán tới người giữ mảng Tiền, bị trả lại và đã chi tới người lập; người lập không tự nhận
  việc duyệt phiếu của mình;
- đề nghị chi đã giao việc kèm chuông nên tin không rung chuông lần hai;
- link mở thẳng phiếu (?mo=) trên Thanh toán nội bộ và Phiếu hoàn tiền.
"""
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import de_nghi_chi as dnc  # noqa: E402
from vagabond import hoan_tien as ht  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import nguoi_giu as ng  # noqa: E402

GOI = Path(__file__).resolve().parents[2]


@ca("v940 một nguồn mảng của mã tin: mã có thật, đúng bộ phận kế toán, đúng mảng; tin đã chỉ người không nằm trong bảng")
def _bang_mang():
	for ma, m in ng.MANG_CUA_MA.items():
		dung("%s có trong TIN" % ma, ma in kz.TIN)
		dung("%s là tin kế toán" % ma, kz.TIN.get(ma, ("",))[0] == "Hoá đơn, kế toán")
		dung("%s mảng có thật" % ma, m in ng.MANG)
	la("đối soát vào mảng Tiền", ng.mang_cua("kt_ds_lech_tien"), "kt_tien")
	la("hoàn tiền vào mảng Tiền", ng.mang_cua("kt_hoan_tien"), "kt_tien")
	la("kẹt ghi sổ vào mảng Hoá đơn", ng.mang_cua("hd_ket_ghi_so"), "kt_hoa_don")
	la("giá sỉ vào mảng Hoá đơn và giá sỉ", ng.mang_cua("kt_gia_hd_si_cho"), "kt_hoa_don")
	la("trả trước vào mảng Công nợ", ng.mang_cua("kt_tra_truoc_kiem"), "kt_cong_no")
	for ma in ("kt_hstt_cho_kiem", "kt_hstt_da_duyet", "kt_de_nghi_chi", "kt_de_nghi_chi_da_chi", "bgd_bao_cao_ngay"):
		la("%s không đi bảng mảng" % ma, ng.mang_cua(ma), None)
	la("mã rỗng", ng.mang_cua(None), None)


def _bao_bat(**kw):
	"""Gọi kenh_zalo.bao thật, bắt tin đã dựng và đối số tính bậc."""
	bat, bac = [], []
	f = kz.frappe
	with patch.object(kz, "_bat", lambda: True), patch.object(kz, "_ghi_hop_thu", lambda t: bat.append(t) or ["T1"]), \
			patch.object(ng, "bac_hop_le", lambda *a: bac.append(a) or [["kt2@vi-du.vn"]]), \
			patch.object(f.db, "after_commit", type("AC", (), {"add": staticmethod(lambda fn: None)})(), create=True):
		kz.bao(kw.pop("loai", "viec"), "cong_no", "Tin thử", [], **kw)
	return bat, bac


@ca("v940 bao(): tin kế toán không chỉ người thì tính bậc theo mảng; đã chỉ người, gửi một chat hay tin ngoài bảng thì không thêm mảng")
def _bao_mang():
	bat, bac = _bao_bat(ma_tin="kt_ds_lech_tien", khoa="k1")
	la("mảng Tiền thành bậc", bac, [(None, "kt_tien", None, None)])
	la("tin mang bậc", bat[0].get("bac"), [["kt2@vi-du.vn"]])
	bat, bac = _bao_bat(ma_tin="kt_hoan_tien", khoa="k2", nguoi_giu=[["a@vi-du.vn"]])
	la("đã chỉ người: không thêm mảng", bac, [([["a@vi-du.vn"]], None, None, None)])
	bat, bac = _bao_bat(ma_tin="kt_ds_lech_tien", khoa="k3", chi_chat="g-1")
	la("gửi một chat: không tính bậc", (bac, "bac" in bat[0]), ([], False))
	bat, bac = _bao_bat(ma_tin="bgd_bao_cao_ngay", khoa="k4")
	la("tin ngoài bảng: như cũ", (bac, "bac" in bat[0]), ([], False))
	bat, bac = _bao_bat(ma_tin="kt_de_nghi_chi", khoa="k5", nguoi_giu=[["a@vi-du.vn"]], chuong_giu=0)
	la("chuong_giu=0 đánh dấu không rung", bat[0].get("khong_chuong"), 1)
	bat, bac = _bao_bat(ma_tin="kt_ds_lech_tien", khoa="k6")
	la("mặc định vẫn rung", bat[0].get("khong_chuong"), None)


class _Doc:
	def __init__(self, d):
		self.d = d

	def insert(self, **k):
		GHI.append(self.d)
		return self


GHI = []


@ca("v940 _ghi_hop_thu: tin đánh dấu không rung thì người giữ chưa nối Zalo không nhận chuông; đối chứng có chuông")
def _khong_chuong():
	f = kz.frappe
	db = f.db
	for khong, mong in ((1, 0), (0, 1)):
		GHI.clear()
		sau = []
		tin = {"loai": "viec", "chu_de": "cong_no", "tieu_de": "Đề nghị chi TTNB-1 chờ giám đốc duyệt", "dong": [],
			"link": "/danh-sach-thanh-toan-noi-bo?mo=TTNB-1", "khoa": "dnc:%d" % khong, "ma_tin": "kt_de_nghi_chi",
			"bac": [["chua-noi@vi-du.vn"]]}
		if khong:
			tin["khong_chuong"] = 1
		with patch.object(kz, "_cac_nhom", lambda: [{"ten_nhom": "Nhóm kế toán", "chat_id": "g-kt", "bat": 1,
				"tin_nhan": "v1_kt"}]), \
				patch.object(f, "get_doc", lambda d: _Doc(d), create=True), \
				patch.object(f, "generate_hash", lambda length=8: "h" * length, create=True), \
				patch.object(db, "savepoint", lambda sp: None, create=True), \
				patch.object(db, "after_commit", type("AC", (), {"add": staticmethod(lambda fn: sau.append(fn))})(), create=True), \
				patch("vagabond.lien_ket_app.doi_mot_link", lambda x: x), patch("vagabond.lien_ket_app.doi_tin", lambda x: x):
			kz._ghi_hop_thu(dict(tin))
		goi = []
		with patch.object(ng, "bao_chuong", lambda u, td, lk, kh: goi.append(u)):
			for fn in sau:
				fn()
		la("không rung=%d: số lần chuông" % khong, len(goi), mong)
		la("không rung=%d: nhóm vẫn nhận" % khong, [g["chat_id"] for g in GHI if g["chat_id"]], ["g-kt"])
		la("v1183 không rung=%d: dòng chuông của riêng người giữ" % khong,
			[(g["nguoi_giu"], g["trang_thai"]) for g in GHI if not g["chat_id"]], [("chua-noi@vi-du.vn", kz.TRONG_APP)] * mong)


@ca("v940 đề nghị chi: người giữ từng bước (mua hàng, giám đốc theo vai; kế toán theo mảng Tiền; trả lại về người lập), luôn trừ người lập")
def _giu_buoc():
	lap = "lap@vi-du.vn"
	g = dnc.giu_cua_buoc(dnc.TT_CHO_DUYET, lap)
	dung("chờ mua hàng: vai duyệt, bỏ quản trị hệ thống", "System Manager" not in g["vai_buoc"] and "Purchase Manager" in g["vai_buoc"])
	la("chờ mua hàng: trừ người lập", g["tru_giu"], [lap])
	g = dnc.giu_cua_buoc(dnc.TT_CHO_GIAM_DOC, lap)
	la("chờ giám đốc: đúng vai giám đốc", g["vai_buoc"], ["AP Giám đốc"])
	g = dnc.giu_cua_buoc(dnc.TT_CHO_KE_TOAN, lap)
	la("chờ kế toán: mảng Tiền, còn vai kế toán, trừ người lập", (g["mang"], g["tru_giu"], "AP Kiểm soát (FIN)" in g["vai_giu"]),
		("kt_tien", [lap], True))
	la("bị trả lại: người lập", dnc.giu_cua_buoc(dnc.TT_TRA_LAI, lap), {"nguoi_giu": [[lap]]})
	for tt in (dnc.TT_NHAP, dnc.TT_HOAN_TAT, dnc.TT_DA_CHI, dnc.TT_HUY):
		la("%s: không báo riêng" % tt, dnc.giu_cua_buoc(tt, lap), {})
	la("trả lại thiếu người lập", dnc.giu_cua_buoc(dnc.TT_TRA_LAI, ""), {})
	la("link mở thẳng phiếu", dnc.duong_mo("TTNB-26-12-00045"), "/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045")


class _Phieu(dict):
	def __getattr__(self, k):
		return self.get(k)

	def as_dict(self):
		return dict(self)


def _phieu(tt):
	return _Phieu(name="TTNB-26-12-00045", trang_thai=tt, nguoi_tao="lap@vi-du.vn", ten_khoan_chi="Dụng cụ vệ sinh",
		modified="2026-12-22 09:40:00")


@ca("v940 đề nghị chi chạy thật: tin chờ giám đốc tới người có vai giám đốc, link ?mo=, không rung lần hai; đã chi tới người lập")
def _dnc_that():
	goi = []
	f = dnc.frappe
	vai_hoi = []

	def get_all(dt, filters=None, pluck=None, **k):
		vai_hoi.append(filters)
		return ["gd@vi-du.vn", "gd@vi-du.vn"]
	with patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: goi.append((a, k)) or ["T"]), \
			patch.object(dnc, "tien_phieu", lambda d: 1850000), \
			patch.object(f, "get_all", get_all, create=True), \
			patch.object(f.utils, "get_url", lambda x="": "https://app.vi-du.vn" + x, create=True), \
			patch.object(f.utils, "get_fullname", lambda u: "Người Lập", create=True):
		dnc._bao_zalo(_phieu(dnc.TT_CHO_GIAM_DOC), "Đề nghị chi TTNB-26-12-00045 chờ giám đốc duyệt")
		a, k = goi[-1]
		la("mã tin", k["ma_tin"], "kt_de_nghi_chi")
		la("link mở thẳng phiếu", k["link"], "https://app.vi-du.vn/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045")
		la("người giữ là người có vai giám đốc, một lần", k["nguoi_giu"], [["gd@vi-du.vn"]])
		la("tìm theo vai giám đốc", vai_hoi[-1]["role"], ["in", ["AP Giám đốc"]])
		la("trừ người lập, không rung lần hai", (k["tru_giu"], k["chuong_giu"]), (["lap@vi-du.vn"], 0))
		dnc._bao_zalo(_phieu(dnc.TT_CHO_KE_TOAN), "Đề nghị chi chờ kế toán")
		a, k = goi[-1]
		la("chờ kế toán: mảng Tiền, không chỉ người", (k.get("mang"), k.get("nguoi_giu")), ("kt_tien", None))
		dnc._bao_zalo(_phieu(dnc.TT_TRA_LAI), "Đề nghị chi bị trả lại", ["Lý do: thiếu ảnh hoá đơn"])
		a, k = goi[-1]
		la("bị trả lại: người lập", k["nguoi_giu"], [["lap@vi-du.vn"]])
		with patch.object(f.db, "commit", lambda: None, create=True):
			dnc._bao_da_chi(_phieu(dnc.TT_DA_CHI), "FT-GIA-1")
		a, k = goi[-1]
		la("đã chi: người lập, link mở phiếu", (k["ma_tin"], k["nguoi_giu"], k["link"]),
			("kt_de_nghi_chi_da_chi", [["lap@vi-du.vn"]], "https://app.vi-du.vn/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045"))


@ca("v940 hoàn tiền chạy thật: tin chờ chi mở thẳng phiếu hoàn tiền, mã tin vào mảng Tiền")
def _hoan_tien():
	goi = []
	f = ht.frappe
	hs = SimpleNamespace(name="HT-2026-00112", so_tien=650000, ly_do="Khách huỷ", dien_giai="", nguoi_duyet="Sales Mẫu",
		noi_dung_ck="HOAN HT-2026-00112")
	si = SimpleNamespace(name="ACC-SINV-GIA-1", grand_total=650000)
	with patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: goi.append(k) or ["T"]), \
			patch.object(f.utils, "get_url", lambda x="": "https://app.vi-du.vn" + x, create=True):
		ht._bao_ke_toan(hs, si)
	la("link mở thẳng phiếu", goi[0]["link"], "https://app.vi-du.vn/hoan-tien?mo=HT-2026-00112")
	la("mảng Tiền", ng.mang_cua(goi[0]["ma_tin"]), "kt_tien")


BEP = GOI / "public/js/bep"

# Chạy ĐÚNG mã hai màn trong node: dòng đọc ?mo= lúc nạp trang (TTNB_MO, HT_MO), hàm màn danh sách,
# hàm màn chi tiết; chỉ giả frame, api, go (ngăn xếp có nút lùi). Màn chi tiết chạy thật tới lời gọi
# API chi tiết; API giả trả lỗi nên màn vẽ câu lỗi, không cần dựng cả bố cục.
CHAY_MAN = r"""
var fs=require('fs');
function doc(t){return fs.readFileSync(process.argv[1]+'/'+t,'utf8');}
function lay(src,t){var d=src.search(new RegExp('(?:async )?function '+t+'\\('));if(d<0)throw new Error('thieu '+t);
  var i=src.indexOf('{',d),s=0;for(var j=i;j<src.length;j++){if(src[j]==='{')s++;else if(src[j]==='}'){s--;if(!s)return src.slice(d,j+1);}}}
function dong(src,dau){var i=src.indexOf(dau);if(i<0)throw new Error('thieu '+dau);var j=src.indexOf('\n',i);j=src.indexOf('\n',j+1);return src.slice(i,j);}
var QUYEN=doc('02-trang-chu.js');
var KHUNG=doc('01-khung-app.js'),MH=doc('16-mua-hang.js'),KH=doc('11-khach-ca-hop-dong.js');
async function chay(duong, tim){
  var location={pathname:duong,search:tim};
  var S={user:'thu@example.invalid'}, TC_QUYEN={user:null};
  eval(['qvHieuLuc','qvCo','qvChan','qvBaoChan','tcCo','tcCuaQuyen'].map(function(t){return lay(QUYEN,t);}).join('\n'));
  var goi=[],ve=[],ngan=[];
  function api(m,a){goi.push([m,a]);return Promise.reject(new Error('API giả'));}
  function frame(t){ve.push(t);return {querySelectorAll:function(){return [];}};}
  function h(x){return String(x==null?'':x);}
  function go(fn){ngan.push(fn);return fn();}
  async function lui(){ngan.pop();return ngan[ngan.length-1]();}
  function ttnbGanNutVe(){} function ttnbVe(){ve.push('DS_TTNB');} function htDsVe(){ve.push('DS_HT');} function htCtVe(){}
  var ttnbLoc={chip:'tat_ca',so_ngay:30,tim:''};
  var htDsData=null,htDsLoc='tat_ca',htDsTim='',htCtData=null;
  eval(lay(QUYEN,'vgbBoBep')+lay(KHUNG,'vgbMoTuDiaChi')+dong(MH,'var TTNB_MO = null;')+dong(KH,'var HT_MO = null;')+
    lay(MH,'scrTTNB')+lay(MH,'ttnbCt')+lay(KH,'scrHoanTien')+lay(KH,'htChiTiet'));
  var man=duong.indexOf('hoan-tien')>=0?scrHoanTien:scrTTNB;
  await go(man);
  var mo=goi.slice();
  if(ngan.length>1) await lui();
  var sauLui=goi.slice(mo.length);
  return {mo:mo, sau_lui:sauLui, ve:ve, tang:ngan.length};
}
(async function(){
  var r=[];
  r.push(await chay('/danh-sach-thanh-toan-noi-bo','?mo=TTNB-26-12-00045'));
  r.push(await chay('/hoan-tien','?mo=HT-2026-00112'));
  r.push(await chay('/danh-sach-thanh-toan-noi-bo',''));
  r.push(await chay('/hoan-tien','?mo=TTNB-1&x=1'.replace('mo','khac')));
  process.stdout.write(JSON.stringify(r));
})().catch(function(e){console.error(e.stack);process.exit(1);});
"""


@ca("v940 (Codex #920) mở link ?mo= chạy thật: màn danh sách vào thẳng phiếu, API chi tiết nhận đúng mã, lùi về danh sách và không mở lại phiếu")
def _mo_chay_that():
	r = subprocess.run(["node", "-e", CHAY_MAN, str(BEP)], capture_output=True, text=True, timeout=60)
	if r.returncode:
		raise AssertionError(r.stderr[-1200:])
	tt, hti, khong, sai = json.loads(r.stdout)
	la("TTNB: gọi đúng API chi tiết với đúng mã", tt["mo"], [["vagabond.de_nghi_chi.chi_tiet_dsttnb", {"ma_phieu": "TTNB-26-12-00045"}]])
	la("TTNB: lùi về danh sách, không mở lại phiếu", [m for m, a in tt["sau_lui"]], ["vagabond.de_nghi_chi.ds_man_dsttnb"])
	la("hoàn tiền: gọi đúng API chi tiết với đúng mã", hti["mo"], [["vagabond.hoan_tien.chi_tiet_ht", {"ho_so": "HT-2026-00112"}]])
	la("hoàn tiền: lùi về danh sách", [m for m, a in hti["sau_lui"]], ["vagabond.hoan_tien.ds"])
	la("đối chứng: không có ?mo= thì mở danh sách", [m for m, a in khong["mo"]], ["vagabond.de_nghi_chi.ds_man_dsttnb"])
	la("đối chứng: tham số khác không mở phiếu", [m for m, a in sai["mo"]], ["vagabond.hoan_tien.ds"])


def _node(ma):
	r = subprocess.run(["node", "-e", ma, str(GOI / "public/js/bep/01-khung-app.js")], capture_output=True, text=True,
		timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


LAY = (
	"var src=require('fs').readFileSync(process.argv[1],'utf8');"
	"function lay(t){var d=src.search(new RegExp('function '+t+'\\\\('));var i=src.indexOf('{',d),s=0;"
	"for(var j=i;j<src.length;j++){if(src[j]==='{')s++;else if(src[j]==='}'){s--;if(!s)return src.slice(d,j+1);}}}"
	"src+='\\n'+require('fs').readFileSync(process.argv[1].replace('01-khung-app','02-trang-chu'),'utf8');"
	"eval(lay('vgbBoBep')+lay('vgbMoTuDiaChi'));"
)


@ca("v940 link ?mo= đọc đúng mã của đúng màn, mã lạ và màn khác không nhận; hai đường màn có trong bảng đường")
def _js_mo():
	r = _node(LAY + "process.stdout.write(JSON.stringify(["
		"vgbMoTuDiaChi('?mo=TTNB-26-12-00045','/danh-sach-thanh-toan-noi-bo','/danh-sach-thanh-toan-noi-bo'),"
		"vgbMoTuDiaChi('?mo=HT-2026-00112','/hoan-tien/','/hoan-tien'),"
		"vgbMoTuDiaChi('?mo=HT-1','/ho-so-thanh-toan','/hoan-tien'),"
		"vgbMoTuDiaChi('?mo=<script>','/hoan-tien','/hoan-tien'),"
		"vgbMoTuDiaChi('','/hoan-tien','/hoan-tien'),"
		"vgbMoTuDiaChi('?mo=GG-00012','/bep/danh-gia-google','/danh-gia-google'),"
		"vgbMoTuDiaChi('?mo=HT-1','/bep/danh-gia-google','/hoan-tien')]))")
	la("thanh toán nội bộ", r[0], "TTNB-26-12-00045")
	la("hoàn tiền, dấu / cuối vẫn nhận", r[1], "HT-2026-00112")
	la("màn khác không nhận", r[2], None)
	la("mã lạ không nhận", r[3], None)
	la("không có mã", r[4], None)
	la("link chuông có /bep ở đầu vẫn đúng màn đó, không nhận nhầm màn khác", r[5:], ["GG-00012", None])
	# Đường mở thẳng phiếu chạy thật ở ca _mo_chay_that (Codex #920: dò chuỗi không phải kiểm thử).
	tc = (GOI / "public/js/bep/02-trang-chu.js").read_text(encoding="utf-8")
	dung("hai đường màn có trong VGB_DUONG", "'danh-sach-thanh-toan-noi-bo': 'DSTTNB'" in tc and "'hoan-tien': 'HT'" in tc)
