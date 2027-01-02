# -*- coding: utf-8 -*-
"""v1082 tăng tốc Chat tư vấn khách (anh Việt 27/12/2026): giữ sẵn mã Trang để gửi một lượt, màn hỏi nhịp 3 giây,
hồ sơ một khách không cộng hoá đơn của cả tiệm. Mã, tên trong ca đều là dữ liệu giả."""

import json
import subprocess
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import Kho, Moi, frappe
from vagabond import mxh


class _Nho:
	"""Bộ nhớ đệm giả; hong=True thì đọc ghi đều ném lỗi."""

	def __init__(self, hong=False):
		self.o, self.hong = {}, hong

	def get_value(self, k, *a, **kw):
		if self.hong:
			raise IOError("mat bo nho dem")
		return self.o.get(k)

	def set_value(self, k, v, **kw):
		if self.hong:
			raise IOError("mat bo nho dem")
		self.o[k] = v


class _Meta:
	"""Meta giả: đếm lượt xin mã Trang và lượt gửi. tra là kết quả từng lượt gửi."""

	def __init__(self, tra=(), nho=None):
		self.xin, self.gui, self.tra, self.nho, self.cfg = 0, [], list(tra), nho or _Nho(), "MA-HE-THONG-1"

	def chay(self, f):
		def trang(c, hieu):
			self.xin += 1
			return {"id": "P", "token": "MA-TRANG-%d" % self.xin}

		def goi(phuong_thuc, url, params=None, json=None, timeout=None):
			self.gui.append((url.rsplit("/v", 1)[-1].split("/", 1)[-1], params["access_token"]))
			kq = self.tra.pop(0) if self.tra else {"message_id": "m%d" % len(self.gui)}
			if isinstance(kq, Exception):
				raise kq
			import json as j
			return Doi(status_code=400 if "error" in kq else 200, content=j.dumps(kq), json=lambda: kq)
		loi = type("L", (), {"ConnectTimeout": type("CT", (Exception,), {})})
		mat_khau = Doi(encrypt=lambda s: "kin:" + s[::-1], decrypt=lambda s: s[4:][::-1])
		with Moi(Kho()) as hk, um.patch.dict("sys.modules", {"requests": Doi(request=goi, exceptions=loi), "frappe.utils.password": mat_khau}), \
				um.patch.object(mxh, "_cfg", lambda: {}), um.patch.object(mxh, "_trang_hieu", trang), \
				um.patch.object(mxh, "nguon_cua", lambda c, h: (self.cfg, "P", "")), \
				um.patch.object(frappe, "cache", lambda: self.nho, create=True), \
				um.patch.object(hk, "cd", lambda: Doi()), um.patch.object(hk.P, "qua_pancake", lambda c, k: False), \
				um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), \
				um.patch.object(frappe, "get_traceback", lambda *a, **k: "", create=True):
			return f(hk)


H = Doi(kenh="facebook", ma_khach_kenh="KH-GIA")


@ca("v1082 gửi Facebook: tin đầu xin mã Trang một lần, các tin sau gửi thẳng; mã giữ trong bộ nhớ đệm là bản mã hoá")
def _mot_luot():
	m = _Meta()
	la("ba tin", m.chay(lambda hk: [hk._gui_kenh(H, "x") for _ in range(3)]), ["m1", "m2", "m3"])
	la("xin mã một lần, gửi ba lượt", (m.xin, [t for _u, t in m.gui]), (1, ["MA-TRANG-1"] * 3))
	dung("không lưu mã trần", "MA-TRANG" not in json.dumps(m.nho.o) and "MA-HE" not in json.dumps(m.nho.o) and len(m.nho.o) == 1)
	m.cfg = "MA-HE-THONG-2"
	m.chay(lambda hk: hk._gui_kenh(H, "x"))
	la("đổi mã ở Cài đặt thì xin mã mới ngay", (m.xin, m.gui[-1][1]), (2, "MA-TRANG-2"))


@ca("v1082 mã Trang cũ bị Meta từ chối (190): xin mã mới rồi gửi lại đúng một lần; vẫn bị từ chối thì báo lỗi, không lặp")
def _ma_cu():
	loi = {"error": {"code": 190, "message": "x"}}
	m = _Meta()
	m.chay(lambda hk: hk._gui_kenh(H, "x"))
	m.tra = [loi]
	la("gửi lại được", m.chay(lambda hk: hk._gui_kenh(H, "x")), "m3")
	la("mã mới", (m.xin, m.gui[-1][1]), (2, "MA-TRANG-2"))
	m.chay(lambda hk: hk._gui_kenh(H, "x"))
	la("lần sau dùng luôn mã mới", (m.xin, m.gui[-1][1]), (2, "MA-TRANG-2"))
	m2 = _Meta([loi, loi, loi])

	def thu(hk):
		try:
			hk._gui_kenh(H, "x")
		except hk.LoiGui as e:
			return isinstance(e, hk.LoiChuaRo)
	la("hết cách: lỗi rõ ràng", (m2.chay(thu), len(m2.gui)), (False, 2))


@ca("v1082 mất mạng giữa chừng hay Meta từ chối vì lý do khác thì KHÔNG gửi lại: khách không bao giờ nhận hai tin")
def _khong_lap():
	for ten, tra, ro in (("mất mạng", IOError("dut"), True), ("quá giờ nhắn", {"error": {"code": 10, "message": "x"}}, False),
			("lỗi máy chủ Meta", {"error": {"code": 2, "message": "x"}}, False)):
		m = _Meta([tra])

		def thu(hk):
			try:
				hk._gui_kenh(H, "x")
			except hk.LoiGui as e:
				return isinstance(e, hk.LoiChuaRo)
		la(ten, (m.chay(thu), len(m.gui)), (ro, 1))


@ca("v1082 bộ nhớ đệm hỏng thì vẫn gửi được, chỉ chậm như trước")
def _dem_hong():
	m = _Meta(nho=_Nho(hong=True))
	la("gửi", m.chay(lambda hk: [hk._gui_kenh(H, "x"), hk._gui_kenh(H, "y")]), ["m1", "m2"])
	la("xin mỗi lần", m.xin, 2)


@ca("v1082 nhịp của màn: mã chỉ đổi SAU khi tin đã ghi xong; hội thoại không đổi thì mã giữ nguyên; người ngoài vai Sales không đọc được")
def _nhip():
	from vagabond import pancake_tin

	nho, sau = _Nho(), []
	db = Doi(after_commit=Doi(add=sau.append), get_value=lambda *a, **k: None)
	with Moi(Kho()) as hk, um.patch.object(frappe, "cache", lambda: nho, create=True), \
			um.patch.object(frappe, "publish_realtime", lambda *a, **k: None, create=True), \
			um.patch.object(pancake_tin, "nhac_quet", lambda: None):
		la("chưa có gì", hk.nhip()["n"], "")
		with um.patch.object(frappe, "db", db):
			hk.bao_man("HT-1", sau_commit=True)
			la("chưa ghi xong: mã chưa đổi", nho.o, {})
			[f() for f in sau]
		a = hk.nhip()["n"]
		dung("ghi xong: có mã", bool(a))
		la("không có gì mới", hk.nhip()["n"], a)
		hk.bao_man("HT-1")
		dung("tin mới: mã khác", hk.nhip()["n"] != a)
	with Moi(Kho(), vai=("Stock User",)) as hk:
		loi = ""
		try:
			hk.nhip()
		except Exception as e:  # noqa: BLE001
			loi = str(e)
		dung("ngoài vai", "chưa được mở" in loi)


@ca("v1082 màn chat: mã nhịp đổi thì mọi khung tải lại ngay, mã đứng yên thì không tải; đang tải dở không chạy chồng; rời màn thì thôi hỏi; hỏi hỏng còn nhịp 15 giây")
def _man():
	js = r"""
const fs=require('fs'),vm=require('vm');const s=fs.readFileSync('vagabond/public/js/bep/97-hop-thu.js','utf8');
const cat=(t,d)=>{const i=s.indexOf('\n'+d+t);return s.slice(i+1,d==='var '?s.indexOf('\n',i+1)+1:s.indexOf('\n}\n',i)+3)};
let hen=[],ma='a',goi=0,hong=0;const c={HTK_M:'m.',document:{hidden:false},setTimeout:(f,ms)=>{hen.push({f,ms});return hen.length},clearTimeout:i=>{if(hen[i-1])hen[i-1].f=null},tinBat:()=>false,tinCoMoi:()=>false,
 api:async t=>{goi++;if(hong)throw 1;return {n:ma}}};vm.createContext(c);
vm.runInContext(cat('HTK_NHIP','var ')+cat('htkHen(','function ')+cat('htkNhipChay(','function '),c);
const xa=async()=>{for(let i=0;i<8;i++)await new Promise(r=>setImmediate(r))};
const nhay=async ms=>{const d=hen.filter(x=>x.f&&x.ms===ms);for(const x of d){const f=x.f;x.f=null;f();await xa()}};
(async()=>{const r=[];const A={isConnected:true},B={isConnected:true};let a=0,b=0,giu=null;
c.htkHen(A,15000,async()=>{a++;if(giu)await giu.p});c.htkHen(B,15000,async()=>{b++});
await nhay(3000);r.push([a,b]);await nhay(3000);r.push([a,b]);ma='b';await nhay(3000);r.push([a,b,goi]);
giu={};giu.p=new Promise(k=>giu.k=k);ma='c';await nhay(3000);ma='d';await nhay(3000);r.push([a,b]);const g=giu;giu=null;g.k();await xa();r.push([a,b]);
hong=1;await nhay(3000);await nhay(15000);r.push([a,b]);hong=0;
c.document.hidden=true;ma='e';await nhay(3000);r.push([a,b]);c.document.hidden=false;await nhay(3000);r.push([a,b]);
A.isConnected=B.isConnected=false;await nhay(3000);const t=goi;await nhay(3000);r.push(goi-t,hen.filter(x=>x.f&&x.ms===3000).length);
console.log(JSON.stringify(r))})();"""
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
	la("số lần tải (khung A, khung B)", json.loads(r.stdout or "null") or r.stderr[-300:],
		[[1, 1], [1, 1], [2, 2, 3], [3, 4], [4, 4], [5, 5], [5, 5], [6, 6], 0, 0])


@ca("v1082 hồ sơ một khách chỉ đọc hoá đơn của khách đó; xét hạng cả danh sách vẫn cộng một lượt như cũ; số tiền như nhau")
def _chi_tieu():
	from vagabond import khach_hang as K

	cau = []
	hd = [{"customer": "KH-A", "tien": 500000, "so_don": 2, "gan_nhat": "2026-12-20"}, {"customer": "KH-B", "tien": 90000, "so_don": 1, "gan_nhat": "2026-12-01"}]

	def sql(q, v=None, as_dict=False):
		if "Sales Invoice" not in q:
			return [{"name": "KH-A", "tien": 100000}]
		cau.append((" ".join(q.split()), v))
		return [r for r in hd if len(v) == 1 or r["customer"] in v[1]]
	with um.patch.object(K.frappe, "db", Doi(sql=sql)), um.patch.object(K, "add_months", lambda d, n: "2025-12-27"), \
			um.patch.object(K, "getdate", lambda d: d), um.patch.object(K, "nowdate", lambda: "2026-12-27"):
		mot = K._chi_tieu(["KH-A"])
		nhieu = K._chi_tieu(["KH-A", "KH-B"] + ["KH-%d" % i for i in range(60)])
		la("một khách", mot["KH-A"]["tien"], 600000.0)
		la("bằng số khi cộng cả danh sách", mot["KH-A"], nhieu["KH-A"])
		dung("lọc ngay trong câu đọc", "customer in %s" in cau[0][0] and cau[0][1][1] == ("KH-A",))
		dung("danh sách dài: một lượt, không kèm nghìn mã", "customer in" not in cau[1][0] and len(cau[1][1]) == 1)
