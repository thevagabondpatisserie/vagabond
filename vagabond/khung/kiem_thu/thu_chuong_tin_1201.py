# -*- coding: utf-8 -*-
"""v1201 chuông báo tin khách (anh Việt 29/12/2026: "làm thêm cả tiếng chuông báo cho tin nhắn đến của khách hàng").
Dữ liệu trong ca là dữ liệu giả."""

import datetime
import json
import subprocess
import time
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import Kho, Moi, frappe
from vagabond.khung.kiem_thu.thu_toc_do_chat_1082 import _Nho

NAY = datetime.datetime(2026, 12, 29, 10, 0, 0)


def _chay(chu, luc=NAY, nho=None, commit=True):
	"""Khách nhắn vào một hội thoại có chủ chu (None là chat chung). Trả về bộ nhớ đệm sau đó."""
	nho, sau = nho or _Nho(), []
	with Moi(Kho()) as hk, um.patch.object(frappe, "cache", lambda: nho, create=True), \
			um.patch.object(frappe, "db", Doi(after_commit=Doi(add=sau.append))), \
			um.patch.object(hk, "now_datetime", lambda: NAY), um.patch.object(hk, "get_datetime", lambda x: x), \
			um.patch.object(hk.chat_rieng, "chu_cua", lambda ht: chu):
		hk._bao_chuong("HT-GIA", luc)
		truoc = dict(nho.o)
		if commit:
			[f() for f in sau]
	return truoc, nho


def _ma():
	with Moi(Kho()) as hk:
		return hk.ma_tin_khach()


def _nghe(nho, ai):
	from vagabond import pancake_tin

	with Moi(Kho()) as hk, um.patch.object(frappe, "cache", lambda: nho, create=True), \
			um.patch.object(pancake_tin, "nhac_quet", lambda: None), um.patch.object(hk.chat_rieng, "nguoi_xem", lambda: ai):
		r = hk.nhip()
		return bool(r["k"]), bool(r["kr"])


@ca("v1201 khách nhắn vào chat chung: ghi xong mới báo chuông, ai mở được Madeleine cũng nghe")
def _chung():
	truoc, nho = _chay(None)
	la("chưa ghi xong thì chưa báo", truoc, {})
	la("ghi xong", (_nghe(nho, "a@vi.du"), _nghe(nho, "b@vi.du")), ((True, False), (True, False)))
	cu = dict(nho.o)
	_chay(None, nho=nho)
	dung("tin sau thì mã khác", nho.o != cu)
	# App đọc phần đầu của mã làm mốc (tinMoc ở 77-chuong-mau.js) để lời đáp cũ tới muộn không kêu lại.
	with um.patch.object(time, "time", lambda: 1790000000.5):
		ma = _ma()
	la("mã mở đầu bằng mốc mili giây", ma.split("-")[0], "1790000000500")


@ca("v1201 Zalo riêng: chỉ chính chủ nghe; người khác và phiên quản trị đăng nhập hộ không nhận gì; hội thoại hỏng tên chủ thì không báo ai")
def _rieng():
	_t, nho = _chay("chu@vi.du")
	la("chủ nghe", _nghe(nho, "chu@vi.du"), (False, True))
	la("người khác", _nghe(nho, "b@vi.du"), (False, False))
	la("đăng nhập hộ", _nghe(nho, ""), (False, False))
	la("hỏng tên chủ", _chay("")[1].o, {})


@ca("v1201 tin cũ kênh gửi bù quá 10 phút thì không kêu, đúng 10 phút còn kêu; bộ nhớ đệm hỏng không làm hỏng việc nhận tin")
def _cu():
	p = datetime.timedelta(minutes=1)
	la("11 phút", _chay(None, NAY - 11 * p)[1].o, {})
	la("10 phút", len(_chay(None, NAY - 10 * p)[1].o), 1)
	_chay(None, nho=_Nho(hong=True))


JS = r"""
const fs=require('fs'),vm=require('vm');const D='vagabond/public/js/bep/';
const a=fs.readFileSync(D+'77-chuong-mau.js','utf8'),s=fs.readFileSync(D+'97-hop-thu.js','utf8');
const k1=a.slice(a.indexOf('var TIN_KHOA_MAU'),a.indexOf('function tinKhoiChonBao'));
const k2=s.slice(s.indexOf('var HTK_NHIP'),s.indexOf('\n}\n',s.indexOf('function htkTuNghe'))+3);
let nay=1e12,hen=[],o={},r={},goi=0,loi=null,keu=0,kho={};
const c={S:{user:'a@vi.du'},tcCo:()=>!!o.quyen,HTK_M:'m.',document:{hidden:false},Date:{now:()=>nay},localStorage:{getItem:k=>k in kho?kho[k]:null,setItem:(k,v)=>{kho[k]=String(v)}},
 setTimeout:(f,ms)=>{hen.push({f,ms});return 1},api:async()=>{goi++;if(loi)throw loi;return Object.assign({},r)},
 tienAc:()=>({state:o.khoa?'suspended':'running'}),tienKeuChuong:(ac,n)=>{keu++;o.not=n}};
vm.createContext(c);vm.runInContext(k1+k2,c);
const xa=async()=>{for(let i=0;i<6;i++)await new Promise(z=>setImmediate(z))};
const nhip=async(n,ms=3000)=>{for(let i=0;i<n;i++){nay+=ms;const d=hen;hen=[];for(const x of d)x.f();await xa()}};
const man={con:()=>o.mo!==0,lap:()=>{o.tai=(o.tai||0)+1}};
(async()=>{const R={};
c.HTK_NHIP.ds.push(man);r={n:'1',k:'x',kr:''};c.htkNhipChay();await nhip(1);R.mo_lan_dau=keu;
r={n:'2',k:'y',kr:''};await nhip(1);R.khach_nhan=keu;await nhip(3);R.khong_tin_moi=keu;
r={n:'3',k:'y',kr:''};await nhip(1);R.sales_tra_loi=keu;
await nhip(4);r.k='z1';await nhip(1);r.k='z2';await nhip(1);R.nhan_don_dap=keu;
await nhip(5);r.kr='p1';await nhip(1);R.zalo_rieng=keu;
await nhip(5);r.k='';await nhip(1);r.k='';R.may_chu_xoa_nho=keu;r.k='z3';await nhip(1);R.sau_xoa_nho=keu;
o.mo=0;await nhip(1);let g=goi,t=o.tai;await nhip(20);R.man_khac=[goi-g,o.tai-t];r.k='z4';await nhip(5);R.man_khac_keu=keu;
c.document.hidden=true;nay+=6e4;r.k='z5';await nhip(1);R.tab_khuat=keu;c.document.hidden=false;
o.khoa=1;nay+=6e4;r.k='z6';await nhip(1);const cho=hen.filter(x=>x.ms===250);hen=hen.filter(x=>x.ms!==250);o.khoa=1;cho.forEach(x=>x.f());R.loa_khoa=keu;o.khoa=0;
loi={status:0};await nhip(6);loi=null;r.k='z7';await nhip(6);R.co_mang_lai=keu;
loi={status:403};await nhip(6);R.mat_quyen=hen.length;loi=null;
c.HTK_NHIP.thoi=0;c.htkNhipChay();c.tinDatMauBao('tat');nay+=6e4;r.k='z8';await nhip(1);R.tat=[keu,hen.length];
o.mo=1;c.HTK_NHIP.ds.push(man);c.htkNhipChay();r.k='z9';await nhip(1);R.tat_dang_mo=keu;
kho={};c.tinDatMauBao('hai_not');let k0=keu;o.khoa=1;c.tinBao();hen.splice(0).forEach(x=>x.f());R.tab_khoa_khong_giu_moc=['vgb_tin_luc_keu' in kho,keu-k0];
o.khoa=0;c.tinBao();c.tinBao();R.tab_mo_van_keu=keu-k0;
kho.vgb_tin_luc_keu='0';o.khoa=1;c.tinBao();o.khoa=0;c.tinBao();hen.splice(0).forEach(x=>x.f());R.loa_vua_mo_khong_keu_lai=keu-k0;
R.dai=['hai_not','giot_nuoc','ba_go'].every(m=>c.tinNotChuong(m).every(n=>n.t+n.d<2)&&c.tinNotChuong(m).length>1);
kho.vgb_tin_mau_bao='la';R.mau_la=c.tinMauBao();
await xa();kho={};c.HTK_NHIP.ds=[];o.mo=0;hen=[];c.HTK_NHIP.hen=0;c.HTK_NHIP.thoi=0;let k1=keu;const cham=async(n)=>{c.htkTuNghe();return hen.length===n};
R.cham=[await cham(0)];o.quyen=1;R.cham.push(await cham(1),await cham(1));
nay+=6e4;r={k:'m1',kr:''};await nhip(1);R.cham.push(keu-k1);nay+=6e4;r={k:'m2',kr:''};await nhip(1);R.cham.push(keu-k1);
loi={status:403};nay+=6e4;await nhip(1);loi=null;R.cham.push(await cham(0));c.S.user='b@vi.du';R.cham.push(await cham(1));
r={k:'m9',kr:'cua-b'};nay+=6e4;await nhip(1);R.cham.push(keu-k1);
hen=[];c.HTK_NHIP.hen=0;c.tinDatMauBao('tat');R.cham.push(await cham(0));
console.log(JSON.stringify(R))})();"""


@ca("v1201 app: khách nhắn thì kêu, kể cả ở màn khác hay tab khuất; Sales trả lời không kêu; nhắn dồn kêu một lần; tắt tiếng, mất quyền thì thôi hỏi")
def _app():
	r = subprocess.run(["node", "-e", JS], capture_output=True, text=True, timeout=60)
	la("số tiếng đã kêu tới từng bước", json.loads(r.stdout or "null") or r.stderr[-400:], {
		"mo_lan_dau": 0, "khach_nhan": 1, "khong_tin_moi": 1, "sales_tra_loi": 1, "nhan_don_dap": 2, "zalo_rieng": 3,
		"may_chu_xoa_nho": 3, "sau_xoa_nho": 4, "man_khac": [4, 0], "man_khac_keu": 5, "tab_khuat": 6, "loa_khoa": 6,
		"co_mang_lai": 7, "mat_quyen": 0, "tat": [7, 0], "tat_dang_mo": 7, "tab_khoa_khong_giu_moc": [False, 0],
		"tab_mo_van_keu": 1, "loa_vua_mo_khong_keu_lai": 2, "dai": True, "mau_la": "hai_not",
		# chưa có quyền; có quyền thì nghe, không chạy hai vòng; lượt đầu ghi nhớ; tin mới kêu; bị từ chối thì thôi; người khác vào thì nghe lại từ đầu; đã tắt
		"cham": [True, True, True, 0, 1, True, True, 1, True]})


@ca("v1201 app thật: chạm vào màn bất kỳ là chuông bắt đầu nghe, chưa cần mở Madeleine; chưa có quyền hoặc đã tắt tiếng thì không hỏi máy chủ")
def _cham():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/chuong_tin_1201.js"], capture_output=True, text=True, timeout=60)
	la("[số lần hỏi, số nốt đã phát]", json.loads(r.stdout or "null") or r.stderr[-600:], {"chua_cham": [0, 0], "cham_chua_co_quyen": [0, 0],
		"cham_co_quyen": [1, 0], "khach_nhan": True, "cham_nua_khong_keu_lai": 0, "da_tat": [0, 0],
		# mở hai tab: một tin chỉ một tab kêu; câu gửi dồn đã gộp thì tab hỏi thưa cũng không kêu bù; tin sau vẫn kêu
		"hai_tab_mot_tin": [True, False], "hai_tab_nhan_don": 0, "hai_tab_tin_sau": [True, False],
		# lời đáp cũ tới sau tin mới hơn thì không kêu lại, và không làm mất tiếng của tin kế tiếp
		"dap_muon_a_keu": True, "dap_muon_b_keu": 0, "sau_dap_muon": [True, False]})
