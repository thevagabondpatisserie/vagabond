# -*- coding: utf-8 -*-
"""v1059 (anh Việt 25/12/2026): Chat tư vấn khách gửi tin không khựng, và thông báo "Chat khách" cho vai Sales.

- "tốc độ gõ và enter bỗng làm app lag rồi tin nhắn mới đi": bấm Gửi là tin hiện ngay, ô soạn trống ngay.
- "Báo cho tất cả bạn nào có vai sales ... làm sao để các bạn không bị loãng thông báo": chờ quá 2 phút mới báo,
  gộp một thông báo, cách nhau 10 phút, tắt riêng được.
Dữ liệu trong ca là dữ liệu giả.
"""
import datetime
import json
import os
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import chuong_chat as c  # noqa: E402
from vagabond import cong_ty_khach as k  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
BEP = os.path.join(DAY, "..", "..", "public", "js", "bep")


def _g(gio, phut=0, ngay=25):
	return datetime.datetime(2026, 12, ngay, gio, phut)


@ca("v1059 chuông Chat khách: chưa đủ 2 phút không rung; đủ thì rung, đếm đúng khách quá hạn và khách chờ lâu nhất")
def _cho():
	nay = _g(10, 0)
	la("không ai chờ", c.nen_rung([], None, nay), (False, 0, 0))
	la("mới 1 phút", c.nen_rung([_g(9, 59)], None, nay), (False, 0, 0))
	la("đúng 2 phút", c.nen_rung([_g(9, 58)], None, nay), (True, 1, 2))
	la("hai quá hạn, một chưa", c.nen_rung([_g(9, 59), _g(9, 50), _g(9, 30)], None, nay), (True, 2, 30))


@ca("v1059 chuông Chat khách: cách nhau ít nhất 10 phút; khách cũ chưa trả lời không làm rung lại; khách mới thì rung")
def _gian():
	cu = _g(9, 20)
	la("mới rung 5 phút", c.nen_rung([cu, _g(9, 57)], _g(9, 55), _g(10, 0))[0], False)
	la("đủ 10 phút, chỉ khách cũ", c.nen_rung([cu], _g(9, 50), _g(10, 0))[0], False)
	la("đủ 10 phút, có khách mới quá hạn", c.nen_rung([cu, _g(9, 51)], _g(9, 50), _g(10, 0))[0], True)
	la("khách nhắn 1 phút trước lần rung trước, khi đó chưa đủ 2 phút: lần này phải tính", c.nen_rung([_g(9, 49)], _g(9, 50), _g(10, 0))[0], True)


@ca("v1059 chuông Chat khách: ngoài 7 giờ tới 22 giờ không rung; sáng ra rung một lần cho khách nhắn ban đêm")
def _dem():
	dem = [_g(23, 30, 24)]
	for g, p, mong in ((22, 0, False), (23, 59, False), (0, 0, False), (6, 59, False)):
		la("%02d:%02d" % (g, p), c.nen_rung([_g(g, p) - datetime.timedelta(minutes=30)], None, _g(g, p))[0], mong)
	la("21:59 còn rung", c.nen_rung([_g(21, 50)], None, _g(21, 59))[0], True)
	la("7:00 rung cho khách đêm", c.nen_rung(dem, _g(21, 50, 24), _g(7, 0)), (True, 1, 450))
	la("7:10 không rung lại", c.nen_rung(dem, _g(7, 0), _g(7, 10))[0], False)


@ca("v1059 chữ thông báo: không có tên khách, nội dung tin; quá một giờ ghi theo giờ")
def _chu():
	la("phút", c.chu(5, 12), ("Chat khách", "5 khách đang chờ trả lời, lâu nhất 12 phút."))
	la("giờ", c.chu(1, 450), ("Chat khách", "1 khách đang chờ trả lời, lâu nhất 7 giờ."))


@ca("v1059 ai nhận: người đang trong ca; không ai trong ca thì cả vai Sales; người đã tắt không nhận và không đẩy chuông sang người nghỉ")
def _ai():
	s = ["a@vi-du.test", "b@vi-du.test", "c@vi-du.test"]
	la("trong ca", c.chon_nguoi(s, {s[1], "kho@vi-du.test"}, set()), [s[1]])
	la("không ai trong ca", c.chon_nguoi(s, {"kho@vi-du.test"}, {s[0]}), s[1:])
	la("người trong ca đã tắt", c.chon_nguoi(s, {s[1]}, {s[1]}), [])
	la("trạng thái theo lượt chấm cuối", c.dang_lam_tu([(s[0], "Vào ca"), (s[1], "Vào ca"), (s[1], "Nghỉ giữa ca"), (s[2], "Nghỉ giữa ca"),
		(s[2], "Vào lại"), (s[0], "Ra ca"), (None, "Vào ca")]), {s[2]})


@ca("v1059 quét mỗi phút: rung thì ghi mốc trước khi gửi, gửi đúng người với tag riêng; lượt sau trong 10 phút không gửi")
def _quet():
	from vagabond import thong_bao

	kho, goi = {}, []

	class Cache:
		def get_value(self, k):
			return kho.get(k)

		def set_value(self, k, v):
			kho[k] = v

	def gui(u, tieu_de, than, duong_dan="/bep", tag=None):
		goi.append((u, tieu_de, than, duong_dan, tag, bool(kho)))
		return {"gui": 1}

	nay = [_g(10, 0)]
	doc = lambda x: x if isinstance(x, datetime.datetime) else datetime.datetime.fromisoformat(str(x))  # noqa: E731
	with patch.object(frappe, "cache", Cache(), create=True), patch.object(c, "now_datetime", lambda: nay[0]), \
			patch.object(c, "get_datetime", doc), patch.object(thong_bao, "gui", gui), \
			patch.object(c, "_cho_tu", lambda t: [_g(9, 50), nay[0] - datetime.timedelta(minutes=3)]), \
			patch.object(c, "_sales", lambda: ["a@vi-du.test", "b@vi-du.test"]), \
			patch.object(c, "_dang_lam", lambda t: {"a@vi-du.test"}), patch.object(c, "_da_tat", lambda u: 0), \
			patch.object(c, "_quet_rieng", lambda t: 0):
		la("rung một người", c.quet(), 1)
		la("nội dung", goi, [("a@vi-du.test", "Chat khách", "2 khách đang chờ trả lời, lâu nhất 10 phút.", "/chat-tu-van-khach", "chat-khach", True)])
		nay[0] = _g(10, 9)
		la("9 phút sau không gửi", (c.quet(), len(goi)), (0, 1))
		nay[0] = _g(10, 10)
		la("10 phút sau có khách mới thì gửi", (c.quet(), len(goi)), (1, 2))


@ca("v1059 công tắc: người không có vai Sales không tắt, bật được; lịch quét có trong hooks")
def _quyen():
	with patch.object(frappe, "get_roles", lambda *a: ["Kho"], create=True), \
			patch.object(frappe, "throw", side_effect=PermissionError("chan")), patch.object(frappe, "PermissionError", PermissionError, create=True):
		try:
			c.dat(0)
			dung("phải chặn", False)
		except PermissionError:
			pass
	with open(os.path.join(DAY, "..", "..", "hooks.py"), encoding="utf-8") as f:
		dung("có lịch", '"* * * * *", []).append("vagabond.chuong_chat.quet")' in f.read())


@ca("v1059 màn chat chạy thật trong node: gửi hiện ngay, ô gõ không bị thay, tin nối tiếp đúng thứ tự, không hiện hai lần; lỗi thì Gửi lại cùng khoá, Chưa rõ thì không mời gửi lại")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "gui_nhanh_1058.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.returncode), (None, 0))
	la("bấm Gửi", kq["ngay"], {"hien": 1, "dang": True, "o_trong": True, "cung_o": True, "so_goi": 1})
	la("bấm đúp, câu hai chờ câu một", kq["noi_tiep"], {"hien": [1, 1], "da_goi": ["Dạ em chào"]})
	la("sổ có trước khi lời gửi trả về", kq["khong_lap"], [1, 1])
	la("đúng thứ tự", kq["cau_hai_di"], ["Dạ em chào", "Bánh còn ạ"])
	la("xong, chữ đang gõ còn nguyên", kq["xong"], {"hien": [1, 1], "dang": False, "go_do": "đang gõ dở", "cung_o": True})
	la("câu trùng chữ với tin cũ vẫn hiện", kq["trung_chu_cu"], 2)
	la("kênh từ chối", kq["hong"], {"hien": 2, "nut": True, "bao": 1})
	la("Gửi lại cùng khoá", kq["gui_lai"]["cung_khoa"], True)
	la("Chưa rõ", kq["chua_ro"], {"nut": False, "dan": True})
	la("Bỏ", kq["bo"], {"hien": 0, "so_goi": 1})
	la("đổi hội thoại giữa chừng", kq["doi_ht"], {"e": 0, "con_treo": 0})
	la("Codex #1035: lời tải cũ tới sau không làm mất tin vừa gửi", (kq["nguoc"], kq["tai_cu"], kq["tai_moi"]),
		({"so_tai": 2, "con": "r0,r1,r2"}, "r0,r1,r2,r3", "r0,r1,r2,r3,r4"))
	la("câu trợ lý soạn chỉ đi một lần", kq["du_thao"], {"so_goi": 1, "ma": "dt1", "khung": False})


@ca("v1059 màn Thông báo trên điện thoại: chỉ vai Sales thấy công tắc Chat khách, công tắc đúng trạng thái")
def _cong_tac():
	js = """const fs=require('fs'),vm=require('vm');
function lay(tep,ten){const s=fs.readFileSync(tep,'utf8'),i=s.indexOf('function '+ten+'(');return s.slice(i,s.indexOf('\\n}\\n',i)+3)}
const c={};vm.createContext(c);
vm.runInContext(lay(process.argv[1]+'/58-crm.js','crmCongTac')+lay(process.argv[1]+'/17-cai-dat.js','tbTheLoai')+lay(process.argv[1]+'/17-cai-dat.js','tbChatKhach'),c);
const m={la_sales:1,bat:1,cho_phut:2,gian_phut:10,gio_tu:7,gio_den:22};
const b=c.tbChatKhach(m),t=c.tbChatKhach(Object.assign({},m,{bat:0}));
console.log(JSON.stringify([c.tbChatKhach({la_sales:0,bat:1}),c.tbChatKhach({}),/aria-checked="true"/.test(b),/aria-checked="false"/.test(t),b.includes('quá 2 phút')&&b.includes('ít nhất 10 phút')&&b.includes('từ 7 giờ tới 22 giờ')]))"""
	r = subprocess.run(["node", "-e", js, BEP], capture_output=True, text=True, timeout=30)
	la("vẽ", json.loads(r.stdout or '"' + r.stderr[:200].replace('"', "'").replace("\n", " ") + '"'), ["", "", True, True, True])


A, B, C = "0100000001", "0100000002001", "0100000003"


def _hd(mst, ngay, ten="Công ty Thử", **o):
	return dict({"mst": mst, "ten_cty": ten, "dia_chi": "", "email": "", "ngay": ngay}, **o)


@ca("v1059 công ty của khách: gộp hoá đơn theo mã số thuế, lấy ô có chữ của tờ mới nhất, đếm lần, hay xuất đứng trước")
def _gop():
	hd = [_hd(B, "2026-12-20", "Chi nhánh B"), _hd(A, "2026-12-10", "Tên mới A", email=""),
		_hd("0100000001", "2026-10-01", "Tên cũ A", email="cu@thu.example"), _hd("123", "2026-12-24", "Mã sai"), _hd("", "2026-12-24")]
	ds = k.gop(hd, [])
	la("thứ tự, số lần", [(x["mst"], x["so_lan"], x["lan_cuoi"]) for x in ds], [(A, 2, "2026-12-10"), (B, 1, "2026-12-20")])
	la("tên mới, email bù từ tờ cũ", (ds[0]["ten_cty"], ds[0]["email"]), ("Tên mới A", "cu@thu.example"))
	la("mã có gạch là một mã", len(k.gop([_hd("0100000002-001", "2026-12-01"), _hd(B, "2026-12-02")], [])), 1)
	la("cùng số lần: gần nhất trước", [x["mst"] for x in k.gop([_hd(A, "2026-01-01"), _hd(C, "2026-02-01")], [])], [C, A])


@ca("v1059 công ty của khách: dòng Sales sửa thắng hoá đơn cũ, ô để trống giữ trống, mặc định đứng đầu, đã bỏ thì không hiện")
def _so():
	hd = [_hd(A, "2026-12-10", "Tên A", email="a@thu.example"), _hd(A, "2026-12-01"), _hd(C, "2026-12-02", "Tên C")]
	so = [{"name": "R1", "mst": C, "ten_cty": "C sửa tay", "dia_chi": "3 Đường Thử", "email": "", "mac_dinh": 1, "an": 0},
		{"name": "R2", "mst": B, "ten_cty": "B thêm tay", "dia_chi": None, "email": None, "mac_dinh": 0, "an": 0}]
	ds = k.gop(hd, so)
	la("thứ tự", [(x["mst"], x["ten_cty"], x["so_lan"], x["ma"]) for x in ds], [(C, "C sửa tay", 1, "R1"), (A, "Tên A", 2, ""), (B, "B thêm tay", 0, "R2")])
	la("ô trống Sales chọn", k.gop([_hd(A, "2026-12-10", email="a@thu.example")], [{"mst": A, "ten_cty": "A", "email": "", "an": 0}])[0]["email"], "")
	la("đã bỏ", [x["mst"] for x in k.gop(hd, [{"mst": A, "an": 1}])], [C])


@ca("v1059 công ty của khách: ô nhập sai dạng bị nói rõ, đúng dạng thì qua")
def _sach():
	tot = {"mst": "0100000002-001", "ten_cty": " Công ty Thử ", "dia_chi": "1 Đường\nThử", "email": "a@thu.example", "mac_dinh": 1}
	x, loi = k.sach(tot)
	la("đúng", (x, loi), ({"mst": B, "ten_cty": "Công ty Thử", "dia_chi": "1 Đường Thử", "email": "a@thu.example", "mac_dinh": 1}, ""))
	for o, sai, chu in (("mst", "01000", "Mã số thuế"), ("ten_cty", " ", "tên công ty"),
			("email", "a@thu", "Email"), ("email", "a@thu.example, b@thu.example", "Email")):
		dung("%s=%r" % (o, sai), chu in k.sach(dict(tot, **{o: sai}))[1])
	la("email trống được", k.sach(dict(tot, email=""))[1], "")


@ca("v1059 thẻ Tạo đơn: bật Xuất hoá đơn VAT là điền công ty hay dùng, đổi công ty được, mã đã gõ thì giữ, khách chưa có công ty thì để trống")
def _vat():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "tao_don_751.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", kq.get("loi"), None)
	a = ["0100000001", "Công ty A", "1 Đường Thử", "a@thu.example"]
	la("điền", kq["cong_ty_vat"], {"bat": a + [2], "doi": ["0100000002", "Công ty B", "2 Đường Thử", "", 2], "mot": a + [0],
		"giu": ["0100000009", "Công ty khác", "", "", 1], "khong_co": ["", "", "", "", 0]})


@ca("v1059 thẻ phân loại trên đầu màn chat luôn hiện dù trợ lý tắt; trợ lý tắt thì mời Bỏ xếp loại, không mời Để trợ lý tự xếp")
def _the_loai():
	js = """const fs=require('fs'),vm=require('vm');const s=fs.readFileSync(process.argv[1]+'/97-hop-thu.js','utf8');
function lay(ten){const i=s.indexOf('function '+ten+'(');return s.slice(i,s.indexOf('\\n}\\n',i)+3)}
let ds=null;const c={h:x=>String(x),htkIc:()=>'',sheet:(t,d)=>{ds=d.map(x=>x.label)}};vm.createContext(c);
vm.runInContext(lay('htkNutLoai')+lay('htkDoiLoai'),c);
const L=[{ma:'Hỏi mua'},{ma:'Khác'}],chon=g=>{c.htkDoiLoai({hkM:{goi_y:g}},'H',{});return ds.slice(2)};
console.log(JSON.stringify([/data-loai.*Xếp loại/.test(c.htkNutLoai({bat:0,loai:'',loai_ds:L})),/data-loai.*Hỏi mua/.test(c.htkNutLoai({bat:0,loai:'Hỏi mua',loai_ds:L})),
chon({bat:0,loai:'',loai_ds:L}),chon({bat:0,loai:'Khác',loai_ds:L}),chon({bat:1,loai:'',loai_ds:L})]))"""
	r = subprocess.run(["node", "-e", js, BEP], capture_output=True, text=True, timeout=30)
	la("nút và lựa chọn", json.loads(r.stdout or json.dumps(r.stderr[:300])), [True, True, [], ["Bỏ xếp loại"], ["Để trợ lý tự xếp"]])
