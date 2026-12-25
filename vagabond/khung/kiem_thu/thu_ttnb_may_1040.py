# -*- coding: utf-8 -*-
"""v1041: máy đọc bill, soát phiếu, duyệt gộp và loại Thưởng nhân viên của Thanh toán nội bộ. Dữ liệu giả."""
import json
import pathlib
import subprocess
from unittest.mock import patch

from vagabond import de_nghi_chi as dc
from vagabond import ttnb_may_soat as ms
from vagabond import ttnb_thuong as tt
from vagabond.khung.kiem_thu.nen import ca, dung, la

PL = ["Mua nguyên vật liệu", "Vận chuyển"]


def _kq(**k):
	return dict({"loai": "bill", "tien": 320000, "ngay": "2027-01-04", "so": "B12", "mst": "", "ban": "Chợ Mẫu",
		"noi_dung": "Mua đá", "phan_loai": "", "chac": True}, **k)


def _p(**k):
	return dict({"chi_phi": True, "tien": 320000, "tran": 500000, "doc": [_kq()], "dang_doc": False, "trung_anh": [],
		"trung_bill": [], "giong": [], "can_unc": False, "hom_nay": "2027-01-05"}, **k)


@ca("v1041 đọc bill: chép đúng ô, bỏ giá trị lạ, tiền viết kiểu nào cũng ra số")
def _chuan():
	k = ms.chuan('```json\n{"loai":"bill","tong_tien":"320.000","ngay":"2027-01-04","so":"12","mst":"0312","nguoi_ban":"<b>Chợ Mẫu",'
		'"noi_dung":"Mua đá","phan_loai":"Vận chuyển","chac":true}\n```', PL)
	la("các ô", (k["loai"], k["tien"], k["ngay"], k["so"], k["mst"], k["ban"], k["phan_loai"], k["chac"]),
		("bill", 320000, "2027-01-04", "12", "", "bChợ Mẫu", "Vận chuyển", True))
	k = ms.chuan('{"loai":"lạ","tong_tien":null,"ngay":"hôm qua","phan_loai":"Tiền lương","chac":"true"}', PL)
	la("giá trị lạ", (k["loai"], k["tien"], k["ngay"], k["phan_loai"], k["chac"]), ("khac", None, "", "", False))
	la("không phải JSON", ms.chuan("Xin lỗi", PL), None)
	la("tiền vô lý", [ms.so_tien(x) for x in (True, 0, "abc", 12, 5e12, float("nan"))], [None] * 6)


@ca("v1041 soát đạt chỉ khi bill rõ, đúng tiền, không trùng gì")
def _dat():
	la("đạt", ms.ly_do_xem(_p()), [])
	la("bill kèm ảnh hàng vẫn đạt", ms.ly_do_xem(_p(doc=[_kq(), _kq(loai="hang_hoa", tien=None, ngay="")])), [])
	la("đúng trần 500.000 đ vẫn đạt", ms.ly_do_xem(_p(tien=500000, doc=[_kq(tien=500000)])), [])
	for ten, p, chu in (
		("trên trần", _p(tien=500001, doc=[_kq(tien=500001)]), "Trên 500.000 đ"),
		("loại khác", _p(chi_phi=False), "Loại này cần người xem"),
		("không ảnh", _p(doc=[]), "Chưa có ảnh"),
		("chưa đọc được", _p(doc=[_kq(), None]), "chưa đọc được"),
		("đang đọc", _p(doc=[None], dang_doc=True), "đang đọc"),
		("ảnh tin nhắn", _p(doc=[_kq(loai="tin_nhan")]), "ảnh tin nhắn"),
		("lệch tiền", _p(tien=350000), "Bill ghi 320.000 đ, phiếu ghi 350.000 đ"),
		("hai bill khác tiền", _p(doc=[_kq(), _kq(tien=100000)]), "số tiền khác nhau"),
		("không rõ tiền", _p(doc=[_kq(chac=False)]), "chưa rõ số tiền"),
		("không có tiền", _p(doc=[_kq(tien=None)]), "chưa rõ số tiền"),
		("bill cũ", _p(doc=[_kq(ngay="2026-11-01")]), "Bill ghi ngày 01/11/2026"),
		("bill ngày mai", _p(doc=[_kq(ngay="2027-01-06")]), "Bill ghi ngày 06/01/2027"),
		("trùng ảnh", _p(trung_anh=["P2"]), "Dùng chung ảnh với P2"),
		("trùng bill", _p(trung_bill=["P2", "P3", "P4"]), "Cùng tờ bill với P2, P3 và 1 phiếu khác"),
		("giống phiếu", _p(giong=["P2"]), "Giống nội dung"),
		("thiếu UNC", _p(can_unc=True), "uỷ nhiệm chi"),
	):
		ds = ms.ly_do_xem(p)
		dung("%s: %s" % (ten, ds), len(ds) == 1 and chu in ds[0])
	la("mốc 45 ngày", [len(ms.ly_do_xem(_p(doc=[_kq(ngay=n)]))) for n in ("2026-11-21", "2026-11-20")], [0, 1])


@ca("v1041 nhận ra cùng một tờ bill chụp hai tấm; thiếu số hay người bán thì không đoán")
def _bill():
	la("cùng tờ", ms.khoa_bill(_kq(so="b-12", ban="chợ mẫu")), ms.khoa_bill(_kq()))
	la("thiếu dữ kiện", [ms.khoa_bill(x) for x in (None, _kq(so=""), _kq(ban=""), _kq(ngay=""), _kq(tien=None), _kq(loai="tin_nhan"))], [None] * 6)
	la("ô hỏng", [ms.doc_may_doc(x) for x in (None, "x", "[]", '{"tep":1}')], [{"tep": {}, "lan": 0}] * 4)


class D(dict):
	__getattr__ = dict.get


@ca("v1041 duyệt gộp: phiếu đã sang bước khác hay máy soát chưa đạt thì bỏ qua, không duyệt nhầm bước")
def _gop():
	tt_db = {"P1": "Cho duyet", "P2": "Cho ke toan", "P3": "Cho duyet", "P4": "Cho duyet"}
	da = []
	class Db:
		def __getattr__(self, ten):
			return lambda *a, **k: None
		def sql(self, q, gt=()):
			dung("khoá dòng", "for update" in q)
			return [[tt_db[gt[0]]]] if gt[0] in tt_db else []
	def duyet(ma):
		if ma == "P4":
			raise ms.frappe.ValidationError("Người lập phiếu không tự duyệt")
		da.append(ma)
	with patch.object(ms.frappe, "db", Db()), patch.object(ms, "soat", lambda ds: {ds[0]: {"dat": ds[0] != "P3", "ly_do": ["Bill ghi khác"]}}), \
			patch.object(dc, "duyet", duyet), patch.object(ms.frappe, "utils", D(strip_html=lambda s: s), create=True), \
			patch.object(ms.frappe, "log_error", lambda *a, **k: None, create=True), \
			patch.object(ms.frappe, "PermissionError", PermissionError, create=True):
		r = ms.duyet_gop.__wrapped__("Cho duyet", ["P1", "P1", "P2", "P3", "P4", "P9"]) if hasattr(ms.duyet_gop, "__wrapped__") \
			else ms.duyet_gop("Cho duyet", ["P1", "P1", "P2", "P3", "P4", "P9"])
	la("chỉ P1", (da, r["xong"]), (["P1"], ["P1"]))
	la("bốn phiếu còn lại", [x["ma"] for x in r["bo"]], ["P2", "P3", "P4", "P9"])


@ca("v1041 thưởng: đủ người, tiền, ngày mới gửi; một người hai dòng thì nhắc gộp")
def _thuong():
	la("người khác gửi thì thẳng tới giám đốc, không qua Mua hàng", dc.buoc_khi_gui(dc.NV_THUONG), dc.TT_CHO_GIAM_DOC)
	p = {"loai_nghiep_vu": dc.NV_THUONG, "dien_giai": "Tiệc mẫu", "ngay_su_kien": "2027-01-04",
		"cac_khoan": [{"nhan_vien": "NV1", "noi_dung": "Người A", "so_tien": 100000}, {"nhan_vien": "NV2", "noi_dung": "Người B", "so_tien": 500000}]}
	la("đủ", dc.thieu_gi(p), [])
	la("không bị trần 500.000 đ", dc.ly_do_chan(dict(p, _ap_quy_tac_317=True)), None)
	la("thiếu hết", len(dc.thieu_gi({"loai_nghiep_vu": dc.NV_THUONG})), 3)
	xau = dict(p, cac_khoan=[p["cac_khoan"][0], dict(p["cac_khoan"][0], so_tien=0), {"noi_dung": "", "so_tien": 1}])
	la("ba lỗi dòng", dc.thieu_gi(xau), ["Người A có hai dòng, gộp lại một dòng", "Người A: chưa có số tiền", "Người 3: chưa chọn nhân viên"])
	dung("trạng thái riêng, không lẫn với chờ chi", dc.TT_VAO_LUONG not in (dc.TT_HOAN_TAT, dc.TT_DA_CHI)
		and dc.trang_thai_theo_chip("vao_luong") == [dc.TT_VAO_LUONG] and dc.TT_VAO_LUONG not in dc.trang_thai_theo_chip("cho_chi"))


@ca("v1041 tháng lương của thưởng: tháng sự kiện, sự kiện cũ thì từ tháng trước, qua năm đúng")
def _thang():
	la("tháng đầu", [tt.thang_dau(*x) for x in (("2026-12-24", "2026-12-25"), ("2026-12-31", "2027-01-01"),
		("2026-09-01", "2027-01-15"), ("2027-02-28", "2027-03-31"), ("2027-02-01", "2027-01-31"))],
		["2026-12", "2026-12", "2026-12", "2027-02", "2027-02"])
	la("tháng sau", [tt.thang_sau(x) for x in ("2026-11", "2026-12", "2027-01")], ["2026-12", "2027-01", "2027-02"])
	ds = [{"nhan_vien": "NV1", "ma": "1", "ho_ten": "A", "bo_phan": "", "su_kien": "x", "ngay": "2027-01-04", "tien": t, "phieu": "P"} for t in (100000, 50000)]
	la("cộng theo người", tt.cong_nguoi(ds), {"NV1": 150000.0})
	la("trang thưởng", (len(tt.trang(ds)), tt.trang(ds)[1][5]), (3, 100000))


@ca("v1041 cột thưởng nằm đúng cột Tiền thưởng của mẫu Phòng Nhân sự")
def _cot():
	from vagabond import tep_luong_mau as t
	o = [x for x in t.mau() if x["sheet"] == "Salary"][0]["o"]
	cot = [c for c, k in t.COT_LUONG.items() if k == "thuong"]
	la("tiêu đề", ["Tiền thưởng" in str(chu) and "Bonus" in str(chu) for r, c, chu in o if c == cot[0]], [True])


NODE = """
var fs=require('fs'),s=fs.readFileSync(process.argv[1],'utf8');
function lay(a,b){var i=s.indexOf(a),j=s.indexOf(b,i);if(i<0||j<0)throw new Error('khong thay '+a);return s.slice(i,j);}
var DOM={},document={activeElement:null,getElementById:function(i){return DOM[i]||null;}};
var soTien=function(v){return Number(String(v==null?'':v).replace(/[^0-9]/g,''))||0;},tienChuoi=function(v){return soTien(v)?soTien(v).toLocaleString('vi-VN'):'';},
 h=String,money=function(n){return Number(n).toLocaleString('vi-VN');};
var dncDm={loai_chung_tu:[{ten:'Hoá đơn VAT',la_hoa_don_vat:1},{ten:'Hoá đơn bán lẻ',la_hoa_don_vat:0}]},dncForm,ve=0,goi=[],TRA={};
function dncCoCT(t){return dncDm.loai_chung_tu.filter(function(x){return x.ten===t;})[0]||{};}
function dncDoc(){dncForm.cac_khoan.forEach(function(k){['noi_dung','so_tien'].forEach(function(o){var n=DOM['dnk_'+o+'_'+k.id];if(n)k[o]=n.value;});});}
function dncNhayTong(){} function dncVe(){ve++;dncForm.cac_khoan.forEach(function(k){['noi_dung','so_tien'].forEach(function(o){var n=DOM['dnk_'+o+'_'+k.id];if(n)n.value=k[o]||'';});});}
async function api(m,a){goi.push(a.url);if(TRA.truoc)TRA.truoc();if(TRA.loi)throw new Error('x');return TRA[a.url];}
eval(lay('function dncMayChu(','/* ---------- v1041: loại Thưởng'));
function moi(k){dncForm={loai_nghiep_vu:'Chi phí',cac_khoan:[k]};DOM={};['dnk_noi_dung_','dnk_so_tien_'].forEach(function(o,i){DOM[o+k.id]={value:k[i?'so_tien':'noi_dung']};});DOM['dncMay_'+k.id]={innerHTML:''};goi=[];TRA={};return k;}
var BILL={ok:1,loai:'bill',tien:320000,noi_dung:'Mua đá',phan_loai:'Vận chuyển'};
(async function(){
 var ra={},k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']=BILL;
 await dncDocBill(k);ra.dien=[k.noi_dung,k.so_tien,k.phan_loai,k.loai_chung_tu,DOM.dnk_so_tien_a.value];
 await dncDocBill(k);ra.mot_lan=goi.length;
 k=moi({id:'a',noi_dung:'Tôi gõ',so_tien:'350.000',phan_loai:'Khác',loai_chung_tu:'Hoá đơn bán lẻ',tep:[{url:'1'}]});TRA['1']=BILL;
 await dncDocBill(k);ra.giu=[k.noi_dung,k.so_tien,k.phan_loai,dncMayChu(k).indexOf('320.000')>0];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']=BILL;TRA.truoc=function(){DOM.dnk_noi_dung_a.value='Gõ lúc chờ';};
 await dncDocBill(k);ra.go_luc_cho=k.noi_dung;
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']=BILL;var v0=ve;TRA.truoc=function(){dncForm={cac_khoan:[]};};
 await dncDocBill(k);ra.bo_man=[k.so_tien,ve-v0];
 var B2={ok:1,loai:'bill',tien:90000,noi_dung:'Mua khăn',phan_loai:''};
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']=BILL;TRA['2']=B2;TRA.truoc=function(){k.tep=k.tep.filter(function(x){return x.url!=='1';});};
 await dncDocBill(k);ra.go_luc_doc=[k.so_tien,k.noi_dung,k.may];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']=BILL;TRA['2']=B2;
 await dncDocBill(k);DOM.dnk_noi_dung_a.value='Tôi sửa';dncDoc();k.tep=[{url:'2'}];await dncDocBill(k);await new Promise(function(r){setTimeout(r,20);});ra.thay_bill=[k.noi_dung,k.so_tien,k.phan_loai,k.may.tien];
 k.tep=[];await dncDocBill(k);ra.go_het=[k.noi_dung,k.so_tien,k.may];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'},{url:'2'}]});TRA['1']=BILL;TRA['2']=B2;
 await dncDocBill(k);await new Promise(function(r){setTimeout(r,20);});k.tep=[{url:'2'}];await dncDocBill(k);ra.con_bill_hai=[k.noi_dung,k.so_tien,k.may.tien];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'},{url:'2'}]});TRA['1']=BILL;TRA['2']={ok:1,loai:'hang_hoa'};
 await dncDocBill(k);await new Promise(function(r){setTimeout(r,20);});ra.hai_anh=[k.may.loai,k.so_tien,goi.length];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA.loi=1;
 await dncDocBill(k);ra.loi=[k.so_tien,dncMayChu(k).indexOf('Gõ tay')>0];
 k=moi({id:'a',noi_dung:'',so_tien:'',phan_loai:'',loai_chung_tu:'',tep:[{url:'1'}]});TRA['1']={ok:1,loai:'hoa_don',tien:200000,so:'99',mst:'0300000000',ngay:'2027-01-04',ban:'Cty Mẫu'};
 await dncDocBill(k);ra.vat=[k.loai_chung_tu,k.so_hoa_don,k.mst];
 console.log(JSON.stringify(ra));
})().catch(function(e){console.error(e);process.exit(1);});
"""


@ca("v1041 màn lập phiếu: máy điền ô trống, giữ chữ đã gõ (cả lúc máy đang đọc), đọc hỏng thì vẫn gõ tay")
def _man():
	tep = pathlib.Path(dc.__file__).parent / "public/js/bep/16-mua-hang.js"
	r = subprocess.run(["node", "-e", NODE, str(tep)], capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-1200:])
	la("kết quả", json.loads(r.stdout), {
		"dien": ["Mua đá", "320.000", "Vận chuyển", "Hoá đơn bán lẻ", "320.000"], "mot_lan": 1,
		"giu": ["Tôi gõ", "350.000", "Khác", True], "go_luc_cho": "Gõ lúc chờ", "bo_man": ["", 0],
		"go_luc_doc": ["", "", None], "thay_bill": ["Tôi sửa", "90.000", "", 90000], "go_het": ["Tôi sửa", "", None],
		"con_bill_hai": ["Mua khăn", "90.000", 90000], "hai_anh": ["bill", "320.000", 2], "loi": ["", True], "vat": ["Hoá đơn VAT", "99", "0300000000"]})
