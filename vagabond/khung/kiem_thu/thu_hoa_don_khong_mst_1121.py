# -*- coding: utf-8 -*-
"""v1121: xuất hoá đơn cho khách không có mã số thuế (anh Việt 27/12/2026).

"Có những trường hợp công ty nhưng không có mã số thuế, hoặc là các cơ quan của nhà nước, nên phần này
cũng không cần bắt buộc." Ba cái bẫy ca này giữ:
  - để trống, gõ 0 hay ghi "không có" thì qua; gõ dở mã thì vẫn báo, và câu báo chỉ cách để trống;
  - mọi cửa nhập hỏi cùng một hàm, không cửa nào tự đếm số chữ số;
  - thông tin công ty Sales điền trên thẻ Tạo đơn phải tới tờ hoá đơn, không thành "Bán cho người tiêu dùng".
Dữ liệu trong ca là giả.
"""

import inspect
import json
import os
import re
import subprocess

from vagabond import cong_ty_khach, don_erp_thuan, don_quay, hoa_don_vat, hop_thu_thuan
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_don_web_367 import _don as _don_banh, _moi_truong_tao_don, _Tra
from vagabond.khung.kiem_thu.thu_xhd_dong_bo_khong_de_595 import MAC_DINH, _dong_bo, _to

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEN = "Uỷ ban nhân dân Phường Mẫu"
DC = "1 Đường Giả, Phường Mẫu"


def _don(**hd):
	return {"id": "VGB0001", "display_id": "VGB0001", "note": "Khách lấy hoá đơn VAT", "invoice_info_list": [{"invoice_detail": dict(
		{"company_tax_id": "", "company_name": TEN, "company_address": DC, "company_email": "vp@vidu.test"}, **hd)}]}


@ca("v1121 đọc ô mã số thuế: trống, số 0, chữ không có thì qua; đủ 10, 12, 13 số thì nhận; gõ dở hay mã nước ngoài thì báo kèm cách để trống")
def _doc_mst():
	for s in (None, "", " ", "0", "000", "-", "không", "Không có", "ko", "N/A"):
		la("không có mã: %r" % s, hoa_don_vat.doc_mst(s), ("", ""))
	la("đủ số", [hoa_don_vat.doc_mst(s) for s in ("0100000000", "079000000001", "0100000000-001")],
		[("0100000000", ""), ("079000000001", ""), ("0100000000-001", "")])
	for s in ("01", "010000000", "01000000001", "01000000000012", "201900000K"):
		ma, loi = hoa_don_vat.doc_mst(s)
		la("gõ dở %r" % s, (ma, loi), ("", hoa_don_vat.LOI_MST))
	dung("câu báo chỉ cách để trống", "để trống ô này" in hoa_don_vat.LOI_MST)


@ca("v1121 khối hoá đơn trên thẻ đơn: không có mã thì chỉ cần tên thật; có mã thì như cũ, chưa có tên cũng lưu được")
def _the():
	f = hoa_don_vat.loi_nguoi_mua
	la("cơ quan, không mã", [f("", TEN), f("0", TEN), f(None, "Công đoàn Trường Mẫu")], ["", "", ""])
	la("có mã, máy tra tên sau", f("0100000000", ""), "")
	la("không mã, không tên", f("", " "), hoa_don_vat.LOI_THIEU_TEN)
	la("tên chỉ có loại hình", f("", "CÔNG TY CỔ PHẦN"), hoa_don_vat.LOI_TEN_CUT)
	la("mã gõ dở vẫn báo dù có tên", f("0100", TEN), hoa_don_vat.LOI_MST)


@ca("v1121 đúng ca trong ảnh Sales gửi: thẻ Tạo đơn bật Xuất hoá đơn VAT, gõ 0, có tên và địa chỉ thì lưu được; sửa đơn trong sổ đơn cũng vậy")
def _hai_the():
	p = {"mon": [], "vat": 1, "mst": "0", "ten_cty": TEN, "dia_chi_cty": DC, "email_hd": "vp@vidu.test"}
	la("thẻ Tạo đơn", hop_thu_thuan.chuan_nhap(p, set(), set())[1], [])
	la("gõ dở vẫn báo", hop_thu_thuan.chuan_nhap(dict(p, mst="0100"), set(), set())[1], [hoa_don_vat.LOI_MST])
	la("tắt hoá đơn thì không xét", hop_thu_thuan.chuan_nhap(dict(p, vat=0, mst="0100"), set(), set())[1], [])

	def loi(**k):
		return [x for x in don_erp_thuan.loi_o(dict({"hd": 1, "ten_cty": TEN}, **k), [], "2026-12-27") if x in
			(hoa_don_vat.LOI_MST, hoa_don_vat.LOI_THIEU_TEN)]
	la("sửa đơn", [loi(mst="0"), loi(mst=""), loi(mst="01"), loi(mst="", ten_cty="")], [[], [], [hoa_don_vat.LOI_MST], [hoa_don_vat.LOI_THIEU_TEN]])
	m = don_erp_thuan.ra_man(_don(), None, [])
	la("mở lại đơn: ô xuất hoá đơn vẫn bật", (m["hd"], m["mst"], m["ten_cty"], m["dia_chi_cty"]), (1, "", TEN, DC))


@ca("v1121 khách đặt giao trên web: không mã thì cần tên và địa chỉ; quầy nhận đủ thông tin và thấy trên thẻ đơn")
def _web():
	hd = {"tax_code": "", "name": TEN, "address": DC, "email": ""}
	la("nhận", don_quay.doc_hoa_don(hd), (hd, ""))
	dung("thiếu địa chỉ", "địa chỉ" in don_quay.doc_hoa_don(dict(hd, address=""))[1])
	dung("gõ dở", "10 số" in don_quay.doc_hoa_don(dict(hd, tax_code="0100"))[1])
	la("bốn ô cho phiếu quầy", don_quay._xhd_phieu({"hoa_don": hd}), {"xhd_ten": TEN, "xhd_mst": "", "xhd_dia_chi": DC, "xhd_email": ""})
	r = {"name": "DW-1", "creation": "2026-12-27 09:00:00"}
	la("thẻ đơn giao", don_quay.the_don(r, {"hoa_don": hd})["xhd"], {"ten": TEN, "mst": ""})
	la("không xin thì không có khối", don_quay.the_don(r, {"hoa_don": None})["xhd"], None)


@ca("v1121 (Codex PR 1099) trang /banh: không có mã số thuế mà thiếu tên hay địa chỉ, hoặc gõ dở mã, thì máy chủ không nhận đơn; đủ thì nhận")
def _trang_banh():
	def gui(**hd):
		vet, tao_don = _moi_truong_tao_don(lambda v: _Tra(200, {"data": {"id": "91500"}}))
		r = tao_don(_don_banh(hoa_don=dict({"tax_code": "", "name": TEN, "address": DC, "email": ""}, **hd)))
		return r.get("ly_do") or r.get("ok"), "địa chỉ" in str(r.get("chi_tiet")), "ghi" in vet.su
	la("đủ tên, địa chỉ", gui(), (1, False, True))
	la("gõ 000", gui(tax_code="000"), (1, False, True))
	la("thiếu địa chỉ", gui(address=" "), ("hoa_don_cong_ty", True, False))
	la("thiếu tên", gui(name=""), ("hoa_don_cong_ty", False, False))
	la("gõ dở mã", gui(tax_code="0100"), ("hoa_don_cong_ty", False, False))
	la("có mã thì không đòi địa chỉ", gui(tax_code="0100000000", address=""), (1, False, True))
	la("khối trống là không xin", don_quay.loi_hoa_don_web({"tax_code": "", "name": "", "address": "", "email": ""}), "")
	la("không gửi khối", don_quay.loi_hoa_don_web(None), "")


@ca("v1121 (Codex PR 1099) link khách tự điền: gõ 000 kèm tên, địa chỉ, email thì gửi lên được, mã đi lên là trống")
def _link_tu_dien():
	js = """const fs=require('fs'),vm=require('vm');const o={},goi=[],bao=[];
const el=id=>o[id]||(o[id]={value:'',style:{},focus(){}});
const c={URLSearchParams,location:{search:'?d=HD1&t=x'},document:{getElementById:el},alert:x=>bao.push(x),console,
fetch:u=>{goi.push(u);return Promise.resolve({json:()=>Promise.resolve({message:{name:'HD1',items:[]}})})}};
vm.createContext(c);vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);
setTimeout(()=>{goi.length=0;Object.assign(el('xMst'),{value:'000'});el('xTen').value='Trường Mẫu';el('xEmail').value='a@vidu.test';
el('xMst').onblur();el('xLuu').onclick();el('xDc').value='1 Đường Giả';el('xLuu').onclick();
setTimeout(()=>console.log(JSON.stringify([bao,goi.length,goi[0]&&goi[0].includes('xhd_khach_luu'),goi[0]&&new URLSearchParams(goi[0].split('?')[1]).get('mst')])),20)},20)"""
	r = subprocess.run(["node", "-e", js, os.path.join(GOI, "trang", "xhd.js")], capture_output=True, text=True, timeout=30)
	la("node", json.loads(r.stdout or json.dumps(r.stderr[:400])), [["Đơn vị không có mã số thuế vui lòng điền địa chỉ trên hoá đơn."], 1, True, ""])


@ca("v1121 thông tin công ty trên đơn sang đúng tờ hoá đơn: không mã số thuế, có mã số thuế, và không đè tên Sales đã sửa")
def _sang_hoa_don():
	kq = _dong_bo(_to(vgb_xhd_ten=MAC_DINH), _don())
	la("cơ quan không mã", kq, {"vgb_xhd_ten": TEN, "vgb_xhd_mst": "", "vgb_xhd_dia_chi": DC, "vgb_xhd_email": "vp@vidu.test"})
	kq = _dong_bo(_to(), _don(company_tax_id="0100000000001", company_name="Công ty TNHH Mẫu"))
	la("công ty có mã chi nhánh", (kq["vgb_xhd_ten"], kq["vgb_xhd_mst"]), ("Công ty TNHH Mẫu", "0100000000-001"))
	kq = _dong_bo(_to(), _don(company_tax_id="0100000000", company_name=""), tra_mst=lambda m: {"ok": 1, "ten": "CÔNG TY TNHH TRA RA", "dia_chi": DC})
	la("có mã chưa có tên thì máy tra", (kq["vgb_xhd_ten"], kq["vgb_xhd_mst"], kq["vgb_xhd_email"]), ("CÔNG TY TNHH TRA RA", "0100000000", "vp@vidu.test"))
	kq = _dong_bo(_to(vgb_xhd_ten="Tên Sales đã sửa"), _don())
	la("không đè", kq["vgb_xhd_ten"], "Tên Sales đã sửa")
	la("mã gõ sai dạng thì để người xem lại", hoa_don_vat.nguoi_mua_cua_don(_don(company_tax_id="0100")), ("", "", "", ""))
	la("đơn không xin hoá đơn", [hoa_don_vat.nguoi_mua_cua_don(o) for o in (None, {}, {"invoice_info_list": []}, {"invoice_info_list": [None]})], [("", "", "", "")] * 4)


@ca("v1121 Công ty hay xuất hoá đơn nhớ được cơ quan không có mã: gộp theo tên, không nhặt tên cá nhân từ hoá đơn cũ")
def _nho_cong_ty():
	k = cong_ty_khach
	x, loi = k.sach({"mst": "0", "ten_cty": TEN, "dia_chi": DC})
	la("lưu được", (x["mst"], x["ten_cty"], loi), ("", TEN, ""))
	la("tên cụt thì báo", k.sach({"mst": "", "ten_cty": "CÔNG TY TNHH"})[1], hoa_don_vat.LOI_TEN_CUT)
	hd = [{"mst": "", "ten_cty": "UỶ BAN NHÂN DÂN PHƯỜNG MẪU", "ngay": "2026-12-20"}, {"mst": "", "ten_cty": "Người Mua Lẻ", "ngay": "2026-12-21"},
		{"mst": "0100000000", "ten_cty": "Công ty A", "ngay": "2026-12-01"}]
	ds = k.gop(hd, [{"name": "R1", "mst": None, "ten_cty": TEN, "dia_chi": DC, "email": "", "mac_dinh": 1, "an": 0}])
	la("danh sách", [(c["mst"], c["ten_cty"], c["so_lan"]) for c in ds], [("", TEN, 1), ("0100000000", "Công ty A", 1)])
	la("đã bỏ thì không hiện", [c["ten_cty"] for c in k.gop(hd, [{"mst": "", "ten_cty": TEN, "an": 1}])], ["Công ty A"])


@ca("v1121 một nguồn: các cửa nhập đều gọi hàm chung, không nơi nào còn tự đếm độ dài mã số thuế")
def _mot_nguon():
	def doc(f):
		with open(os.path.join(GOI, f), encoding="utf8") as x:
			return x.read()
	bh = doc("ban_hang.py")
	for ham in ("luu_xhd", "tao_don_tay", "pos_sua_don", "xhd_khach_luu"):
		than = bh.split("\ndef %s(" % ham)[1].split("\ndef ")[0]
		dung("%s gọi doc_mst" % ham, "hoa_don_vat.doc_mst(" in than)
	dung("đơn web", "hoa_don_vat.doc_mst(" in inspect.getsource(don_quay.doc_hoa_don))
	tu_dem = re.compile(r"len\([^)]*mst[^)]*\)+ not in|0-9\]\{10\}")
	la("còn tự đếm", [f for f in ("ban_hang.py", "hop_thu_thuan.py", "don_erp_thuan.py", "don_quay.py", "don_hang.py") if tu_dem.search(doc(f))], [])


@ca("v1121 màn app: hai dòng cùng công ty khi trùng mã, không mã thì trùng tên; tờ có tên riêng mà không mã vẫn tính là khách xin hoá đơn")
def _man():
	js = """const fs=require('fs'),vm=require('vm'),D=process.argv[1];
function lay(f,ten){const s=fs.readFileSync(D+'/'+f,'utf8'),i=s.indexOf('function '+ten+'(');return s.slice(i,s.indexOf('\\n}\\n',i)+3)}
const c={};vm.createContext(c);vm.runInContext(lay('97-hop-thu.js','htkCungCty')+lay('08-doanh-so-sales.js','xhdCoNguoiMua'),c);
const A={mst:'01',ten_cty:'A'},K={mst:'',ten_cty:'Trường Mẫu'};
console.log(JSON.stringify([[c.htkCungCty(A,{mst:'01',ten_cty:'B'}),c.htkCungCty(K,{mst:'',ten_cty:' trường mẫu '}),c.htkCungCty(K,{mst:'01',ten_cty:'Trường Mẫu'}),c.htkCungCty(K,{mst:'',ten_cty:'Hội Mẫu'})],
[{vgb_xhd_mst:'01'},{vgb_xhd_ten:'Trường Mẫu'},{vgb_xhd_ten:'Bán cho người tiêu dùng'},{}].map(c.xhdCoNguoiMua)]))"""
	r = subprocess.run(["node", "-e", js, os.path.join(GOI, "public", "js", "bep")], capture_output=True, text=True, timeout=30)
	la("node", json.loads(r.stdout or json.dumps(r.stderr[:300])), [[True, True, False, False], [True, True, False, False]])
