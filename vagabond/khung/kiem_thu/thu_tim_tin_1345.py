# -*- coding: utf-8 -*-
"""v1359 Madeleine: tìm chữ trong một cuộc chat, và gõ mã đơn ở ô tìm thì ra đúng cuộc chat (Sales đề nghị 01/01/2027).

Lỗi cũ: ô tìm chỉ so tên, số điện thoại và tin CUỐI, lại lọc sẵn một ngày, nên gõ mã đơn lên từ hai hôm trước là không thấy.
Bộ lọc chạy SQL thật trên sqlite, màn chạy mã thật trong node. Dữ liệu giả. Bảng thật: kiem_that/thu_tim_tin_1345.py.
Bấm thật trên Chromium: cong_cu/ui_b/kich_ban_1345_tim_tin.cjs.
"""

import json
import os
import sqlite3
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_chat_rieng_1144 import BI_MAT, CHU, KHAC, Chan, _gia

import frappe

from vagabond import chat_rieng as R
from vagabond import hop_thu_khach as H
from vagabond import hop_thu_thuan as t
from vagabond import tim_tin as T

DAY = os.path.dirname(os.path.abspath(__file__))
BEP = os.path.join(DAY, "..", "..", "public", "js", "bep", "97-hop-thu.js")


@ca("v1359 tìm trong chat: không cần gõ dấu, đủ mọi từ, số viết kiểu nào cũng ra; không có thì rỗng")
def _khop():
	ds = [{"noi_dung": x} for x in ("Bánh kem dâu đặt cho bà", "BÁNH KEM phô mai", "sđt em 0900 000 123 nha", "Tổng 1.200.000đ", None, "Đặt bàn", "ba\u0301nh tổ hợp")]

	def tim(q):
		return [ds.index(x) for x in T.tim_trong_ds(ds, q)]
	la("bỏ dấu", tim("banh kem"), [0, 1])
	la("có dấu, chữ hoa", tim("BÁNH dâu"), [0])
	la("đ", (tim("dat"), tim("đặt")), ([0, 5], [0, 5]))
	la("dấu tổ hợp của iPhone", tim("bánh tổ"), [6])
	la("số liền", (tim("0900000123"), tim("0900 000 123"), tim("1200000")), ([2], [2], [3]))
	la("thiếu một từ, trống", (tim("bánh xoài"), tim(""), tim("  ")), ([], [], []))


@ca("v1359 đoạn trích: tô đúng chữ tìm thấy, ghép lại đúng nguyên văn, tin dài thì cắt quanh chỗ trúng")
def _khuc():
	la("tô đậm", T.khuc("Bánh kem và kem", "KEM"), [["Bánh ", 0], ["kem", 1], [" và ", 0], ["kem", 1]])
	dai = "chào em " * 30 + "tới Đường Giả số 9 " + "cảm ơn em " * 30
	k = T.khuc(dai, "duong gia")
	la("hai đầu có dấu chấm", (k[0], k[-1]), (["...", 0], ["...", 0]))
	la("tô đúng chữ có dấu", [c for c, d in k if d], ["Đường", "Giả"])
	giua = "".join(c for c, _ in k[1:-1])
	dung("nguyên văn, vừa dài", giua in dai and len(giua) <= T.DAI_DOAN)
	la("số viết rời: không tô nhưng vẫn có đoạn", "".join(c for c, _ in T.khuc("sđt 0900 000 123", "0900000123")), "sđt 0900 000 123")
	for c in "İẞﬁ漢😀Ệ":
		la("giữ số ký tự %r" % c, len(T.gap(c)), 1)


@ca("v1359 mã đơn: nhận mã đủ, vài ký tự cuối, mã Pancake; tên khách, số điện thoại thì không coi là mã")
def _ma():
	la("mã", [T.ma_don_go(x) for x in ("vgb2612E0139", " #VGB2612D0001 ", "E0139", "101234")], ["VGB2612E0139", "VGB2612D0001", "E0139", "101234"])
	la("mã đơn web có gạch ngang", [T.ma_don_go(x) for x in ("dw-2612-00139", "#DW-2612-00139", "2612-00139", "wo-261224-00139", "261224-00139")],
		["DW-2612-00139", "DW-2612-00139", "2612-00139", "WO-261224-00139", "261224-00139"])
	la("không phải mã", [T.ma_don_go(x) for x in ("Hà", "Thu Hà", "0900000123", "+84900000123", "E01", "a%0139", "VGB 2612", None, "0900-000-123", "-2612", "DW--2612", "900000123", "0900-000123")], [""] * 13)


@ca("v1359 danh sách, SQL thật: gõ mã đơn ra đúng cuộc chat; người khác vẫn không thấy chat Zalo riêng; gõ tên vẫn như cũ")
def _sql():
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, kenh text, chu_rieng text, luu_tru int, tin_cuoi_luc text, cho_tra_loi int, han_nhan text, cho_nhac int, ten_hien text, tin_cuoi text, sdt text)")
	db.executemany("insert into h values (?,?,?,0,'2026-12-30 20:00:00',0,'2026-12-31 00:00:00',0,?,'cảm ơn em','')", [
		("A", "instagram", None, "Khách A"), ("B", "facebook", None, "Khách B"), ("R", "zalo_rieng", CHU, "Khách R")])
	db.create_function("ifnull", 2, lambda a, b: b if a is None else a)

	def hoi(tim, nguoi=KHAC, don=()):
		w, p = t.dk_loc("", "", 0, tim, nguoi, "2027-01-01 12:00:00", don=don)
		return sorted(r[0] for r in db.execute("select h.name from h where " + w.replace("%s", "?"), p))
	la("chưa biết đơn: không ra", hoi("VGB2612E0139"), [])
	la("biết đơn", hoi("VGB2612E0139", don=("A",)), ["A"])
	la("đơn của chat riêng", (hoi("VGB2612E0139", don=("A", "R")), hoi("VGB2612E0139", CHU, ("A", "R"))), (["A"], ["A", "R"]))
	la("mã toàn số", hoi("101234", don=("B",)), ["B"])
	la("tên khách", hoi("Khách B"), ["B"])
	la("không tìm thì bỏ qua đơn", hoi("", don=("A",)), ["A", "B"])


@ca("v1359 danh_sach đưa cuộc chat của đơn vào danh sách VÀ mọi số đếm")
def _ds():
	import sys

	cau = []

	def sql(q, p=(), **k):
		cau.append((str(q), p))
		return ([] if "group by" in q else [[0]]) if "count(" in q else []
	gia = types.ModuleType("vagabond.khach_hang")
	gia.ds_khach_gop, gia.la_khach_gop = lambda: ["Khách lẻ Online"], lambda ma: not ma
	with um.patch.dict(sys.modules, {"vagabond.khach_hang": gia}), um.patch.object(frappe.db, "sql", sql, create=True), um.patch.object(H, "_kiem", lambda *a, **k: None), \
			um.patch.object(H, "cd", lambda: Doi()), um.patch.object(H, "_ten_nguoi", lambda ds: {}), um.patch.object(T, "ht_theo_don", lambda tim: ("HT-DON",) if tim == "VGB2612E0139" else ()):
		H.danh_sach(tim="VGB2612E0139", so_ngay=0)
		dung("có chạy câu thật", len(cau) > 8)
		la("câu nào cũng có cuộc chat của đơn", [q[:60] for q, p in cau if "`tabVagabond Hoi Thoai` h" in q and "HT-DON" not in str(p)], [])


def _trong(nguoi, ht, tim, tin):
	"""Gọi trong_chat trên kho giả, trả (kết quả, bộ lọc đã gửi)."""
	loc = []

	def get_all(dt, filters=None, **k):
		loc.append(filters)
		return [Doi(x) for x in tin] if dt == H.DT_TIN else []
	with _gia(nguoi=nguoi), um.patch.object(frappe, "get_all", get_all), um.patch("vagabond.gop_kenh.nhom", lambda a, k: [a, "C2"] if a == "C1" else [a]), \
			um.patch.object(H, "_ten_nguoi", lambda ds: {"s@vi-du.test": "Sales Thử"}):
		return T.trong_chat(ht, tim), loc


def _tin(ten, chu, chieu="Vào", **k):
	return dict({"name": ten, "chieu": chieu, "noi_dung": chu, "luc": "2026-12-30 10:00:00", "nguoi": "", "nguoi_gui": ""}, **k)


@ca("v1359 cửa tìm trong chat: đủ mọi kênh của khách, bỏ câu chờ duyệt và ghi chú nội bộ, báo khi còn nhiều kết quả")
def _cua():
	r, loc = _trong(KHAC, "C1", "banh", [_tin("T2", "Có bánh ạ", "Ra", nguoi="s@vi-du.test"), _tin("T1", "bánh gì"), _tin("T0", "chào")])
	la("kết quả", [(x["name"], x["ten"], x["chieu"]) for x in r["ds"]], [("T2", "Sales Thử", "Ra"), ("T1", "Khách", "Vào")])
	la("lọc", (loc[-1]["hoi_thoai"], loc[-1]["trang_thai"], loc[-1]["chieu"]), (["in", ["C1", "C2"]], ["not in", ["Chờ duyệt", "Đã bỏ"]], ["!=", "Nội bộ"]))
	r, _ = _trong(KHAC, "C1", "banh", [_tin("N%d" % i, "bánh %d" % i) for i in range(T.KET_QUA + 1)])
	la("quá trần", (len(r["ds"]), r["con_nua"]), (T.KET_QUA, 1))
	r, loc = _trong(KHAC, "C1", "b", [_tin("T1", "bánh")])
	la("một chữ thì chưa tìm", (r["ds"], loc), ([], []))


@ca("v1359 chat Zalo riêng: chủ tìm được trong tin mã hoá; người khác, kể cả biết mã hội thoại, bị chặn")
def _rieng():
	with _gia():
		kin = R.dong(BI_MAT, CHU)
	r, _ = _trong(CHU, "R1", "chuyen rieng", [_tin("K1", kin)])
	la("chủ", ["".join(c for c, _ in x["khuc"]) for x in r["ds"]], [BI_MAT])
	try:
		_trong(KHAC, "R1", "chuyen rieng", [_tin("K1", kin)])
		dung("phải bị chặn", False)
	except Chan:
		pass


@ca("v1359 màn, node thật: đang tìm thì mọi ngày, xoá chữ thì về khoảng ngày cũ; tới tin cũ thì tải đủ trang rồi mới cuộn, hết tin thì dừng")
def _man():
	js = r"""
const fs=require('fs'),s=fs.readFileSync(process.argv[1],'utf8');
function lay(ten){const i=s.search(new RegExp('(async )?function '+ten+'\\('));let j=s.indexOf('{',i),n=0;do{if(s[j]==='{')n++;if(s[j]==='}')n--;j++;}while(n);return s.slice(i,j);}
const ra={};eval(lay('htkDatTim'));
const L={tim:'',so_ngay:1};const v=()=>[L.tim,L.so_ngay];
ra.ngay=[];for(const q of ['a','ab','','x']){htkDatTim(L,q);ra.ngay.push(v());}
L.so_ngay=7;L.ngay_cu=null;htkDatTim(L,'xy');htkDatTim(L,'');ra.ngay.push(v());
const M={tim:'',so_ngay:0};htkDatTim(M,'a');htkDatTim(M,'');ra.moiluc=M.so_ngay;
(async()=>{
  eval('var htkMoToiTin='+lay('htkMoToiTin'));
  var goi=0,toi=[];var toast=()=>{},htkToiTin=(w,m)=>toi.push(m);
  async function chay(trang,dich,doi){goi=0;toi=[];
    const el={isConnected:true,hkLuot:1,hkHt:'H',hkM:{tin:[{name:'t9'}],con_cu:1},querySelector:()=>null};
    global.htkTaiCu=async()=>{goi++;if(doi)el.hkLuot=2;const x=trang.shift();if(x){el.hkM.tin.unshift({name:x});el.hkM.con_cu=trang.length?1:0;}};
    await htkMoToiTin(el,'H',{},dich);return [goi,toi];}
  ra.xa=await chay(['t8','t7','t6'],'t7');
  ra.san=await chay(['t8'],'t9');
  ra.khong=await chay(['t8','t7'],'mat');
  ra.loi=await chay([],'t1');
  ra.doi=await chay(['t8','t7'],'t7',1);
  console.log(JSON.stringify(ra));
})();"""
	r = subprocess.run(["node", "-e", js, BEP], capture_output=True, text=True, timeout=30)
	dung("node chạy được: " + r.stderr[-400:], r.returncode == 0)
	k = json.loads(r.stdout)
	la("khoảng ngày", k["ngay"], [["a", 0], ["ab", 0], ["", 1], ["x", 0], ["", 7]])
	la("đang Mọi lúc thì giữ", k["moiluc"], 0)
	la("tin xa hai trang", k["xa"], [2, ["t7"]])
	la("tin đang có sẵn", k["san"], [0, ["t9"]])
	la("không còn tin đó: hết trang thì dừng", k["khong"], [2, ["mat"]])
	la("tải lỗi: không lặp mãi", k["loi"], [1, ["t1"]])
	la("đã sang khách khác: thôi, không cuộn", k["doi"], [1, []])
