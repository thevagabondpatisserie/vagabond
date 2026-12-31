# -*- coding: utf-8 -*-
"""Thông báo có định dạng, có việc cần làm, tờ ghim biết lắc (anh Việt 31/12/2026). Ca khẳng định việc KHÔNG được xảy ra: mã chạy được lọt vào nội dung,
tờ đã xong mà còn lắc, nhắc người đã xong, nhắc dồn dập. Dữ liệu giả."""

import json
import os
import shutil
import subprocess
from datetime import date, datetime, timedelta

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import bang_tin as B, bang_tin_thuan as T, chi_phi_ai_thuan  # noqa: E402

NAY = date(2027, 1, 5)
D = lambda n: NAY + timedelta(days=n)  # noqa: E731


@ca("v1330 lọc nội dung: giữ đậm, nghiêng, màu trong bảng, danh sách, hình của app; bỏ mã chạy được, liên kết lạ, hình ngoài; thẻ hở thì tự đóng")
def _loc():
	s = T.sach_html
	la("giữ", s('<p>a <b>b</b> <i>c</i></p><ul><li>d</li></ul><h3>e</h3>'), '<p>a <b>b</b> <i>c</i></p><ul><li>d</li></ul><h3>e</h3>')
	la("màu: rgb, thẻ font, màu lạ", [s('<span style="color: rgb(192, 52, 29); font-size:90px">a</span>'), s('<font color="#c0341d">a</font>'), s('<span style="color:red">a</span>')],
		['<span style="color:#C0341D">a</span>'] * 2 + ["<span>a</span>"])
	la("căn giữa", s('<div style="text-align:center;position:fixed">a</div>'), '<div style="text-align:center">a</div>')
	la("mã chạy được", [s(x) for x in ('<script>alert(1)</script>a', '<img src=x onerror=alert(1)>', '<b onclick="x()">a</b>', '<svg><a>x</a></svg>b', '<style>p{}</style>c', '<script>x')], ["a", "", "<b>a</b>", "b", "c", ""])
	la("chữ có dấu nhỏ hơn", s("1 &lt; 2 & <b>3</b>"), "1 &lt; 2 &amp; <b>3</b>")
	la("liên kết", ["href" in s('<a href="%s">a</a>' % x) for x in ("https://a.vn/b?c=1&d=2", "/don-hang", "javascript:alert(1)", "//a.vn", "/\\a.vn", "data:text/html,x", " JaVascript:x")], [True, True] + [False] * 5)
	la("hình", ["<img" in s('<img src="%s">' % x) for x in ("/files/thong-bao-ab12.jpg", "https://a.vn/x.jpg", "/private/files/x.jpg", "/files/a b.jpg", "/api/method/x")], [True] + [False] * 4)
	la("thẻ hở, đóng thừa", [s("<p><b>a"), s("a</b></p>"), s("<b><i>a</b>b</i>")], ["<p><b>a</b></p>", "a", "<b><i>a</i></b>b"])
	la("lọc hai lần như một", s(s('<font color="#c0341d">1 &lt; 2</font><p>x')), s('<font color="#c0341d">1 &lt; 2</font><p>x'))
	la("chữ trơn", T.chu_tho("<p>Chào&nbsp;cả nhà</p><ul><li>một</li><li>hai</li></ul><br>1 &lt; 2"), "Chào cả nhà\n- một\n- hai\n1 < 2")
	la("app bản cũ gửi chữ trơn", T.tu_chu_tron("a <b>\n\nc"), "<p>a &lt;b&gt;</p><p>c</p>")


@ca("v1330 khi nào lắc: chưa đọc thì nhẹ; việc còn một ngày hay quá hạn mà chưa xong thì mạnh, kể cả đã đọc; đã đọc tin chỉ để biết, đã làm xong thì đứng yên")
def _lac():
	x = lambda viec="v", han=None, xem=True, xong=False: T.lac(viec, han, xem, xong, NAY)  # noqa: E731
	la("theo hạn, đã đọc", [x(han=D(i)) for i in (-3, 0, 1, 2)], [2, 2, 2, 0])
	la("chưa đọc", [x(han=D(i), xem=False) for i in (1, 2)] + [x("", xem=False)], [2, 1, 1])
	la("đứng yên", [x(""), x(), x(han=D(0), xong=True), x("", han=D(0))], [0, 0, 0, 0])
	c = lambda viec="v", han=None, xem=True, xong=False: T.nhan_viec(viec, han, xem, xong, NAY)  # noqa: E731
	la("chip", [c(han=D(i)) for i in (-2, 0, 1, 7)], [("Quá hạn 2 ngày", "do"), ("Hạn hôm nay", "do"), ("Hạn ngày mai", "do"), ("Hạn 12/01", "vang")])
	la("chip khác", [c(xong=True, han=D(-1)), c(), c("", xem=False), c("")], [("Đã làm xong", "xanh"), ("Có việc cần làm", "vang"), ("Chưa đọc", "vang"), ("", "")])


@ca("v1330 dấu đã đọc: đổi việc hay hạn thì phải đọc lại; nhắc theo thứ thì hôm sau là lượt mới; tin thường thì đọc một lần")
def _dau():
	luc = datetime(2027, 1, 4, 9)
	r = {"ban": 1, "xem_luc": luc, "xong_luc": luc}
	g = lambda t, r=r: T.con_gia_tri(dict({"ban": 1, "loai": "chung", "thu": ""}, **t), r, NAY)  # noqa: E731
	la("còn, đổi, chưa có dòng", [g({}), g({"ban": 2}), g({}, None), g({}, {"ban": -1, "xem_luc": None})], [(True, True), (False, False), (False, False), (False, False)])
	la("theo thứ", [g({"loai": "nhac", "thu": "0,1"}), g({"loai": "nhac", "thu": ""}), g({"loai": "nhac", "thu": "1"}, dict(r, xem_luc=datetime(2027, 1, 5, 6), xong_luc=None))], [(False, False), (True, True), (True, False)])
	la("tin ghim trước bản này không có số lần đổi", T.con_gia_tri({"ban": None}, {"ban": 0, "xem_luc": luc}, NAY), (True, False))


@ca("v1330 tin nhắc theo thứ: ngày không hiện thì KHÔNG báo, KHÔNG nhắc vì người nhận chưa mở được tin")
def _thu():
	x = lambda loai, thu: B.dung_thu({"loai": loai, "thu": thu}, NAY)  # noqa: E731
	la("thứ Ba", [x("nhac", "1"), x("nhac", "0,1"), x("nhac", "5"), x("nhac", ""), x("chung", "5"), x("chung", None)], [True, True, False, True, True, True])


@ca("v1330 nhắc: chỉ người chưa đọc hay chưa xong; người đã xong, người vừa được nhắc trong ba giờ thì KHÔNG nhắc")
def _nhac():
	bay = datetime(2027, 1, 5, 12)
	n = lambda u, xem, xong, truoc=None: {"u": u, "xem": xem, "xong": xong, "nhac_luc": bay - timedelta(hours=truoc) if truoc is not None else None}  # noqa: E731
	ds = [n("a", 0, 0), n("b", 1, 0), n("c", 1, 1), n("d", 0, 0, 2), n("e", 1, 0, 3)]
	la("có việc", T.ai_can_nhac(ds, "v", bay), (["a", "b", "e"], ["d"]))
	la("chỉ để biết", T.ai_can_nhac(ds, "", bay), (["a"], ["d"]))
	la("giãn ba giờ, qua nửa đêm vẫn tính", [T.vua_bao(x and datetime(2027, 1, 5, 1) - timedelta(minutes=x), datetime(2027, 1, 5, 1)) for x in (1, 120, 179, 180, None)], [True, True, True, False, False])
	la("câu", [T.cau_bao("Bấm nhận ca", D(1), "x"), T.cau_bao("", None, "a\nb"), T.cau_bao("", None, ""), len(T.cau_bao("", None, "chữ " * 90)) <= 120], ["Cần làm: Bấm nhận ca. Hạn 06/01", "a b", "Bấm để đọc trên Bảng thông báo.", True])


@ca("v1330 kiểm tin có việc, có hạn: hạn đã qua thì chặn trừ khi giữ hạn cũ lúc sửa; tờ còn trên bảng tới hết hạn; không có việc thì bỏ hạn")
def _kiem():
	d = {"loai": "chung", "pham_vi": "cong_ty", "tieu_de": "Họp", "noi_dung": "<p><b>a</b></p><script>x</script>", "viec": " Bấm  nhận ca ", "han": D(3), "den_ngay": D(1)}
	k = lambda **x: B.kiem_tin(dict(d, **x), NAY)  # noqa: E731
	la("đủ", {a: k()[a] for a in ("viec", "han", "den_ngay", "noi_dung", "noi_dung_html")}, {"viec": "Bấm nhận ca", "han": D(3), "den_ngay": D(3), "noi_dung": "a", "noi_dung_html": "<p><b>a</b></p>"})
	la("không việc", (k(viec="")["han"], k(viec="")["den_ngay"]), (None, D(1)))
	la("ô soạn trống", k(noi_dung="<p><br></p>")["noi_dung_html"], "")
	la("chỉ có hình", k(noi_dung='<img src="/files/a.jpg">')["noi_dung_html"], '<img src="/files/a.jpg">')
	la("sửa tin quá hạn, giữ hạn", k(han=D(-1), han_cu=D(-1))["han"], D(-1))
	for ten, x in (("hạn đã qua", {"han": D(-1)}), ("đổi sang hạn đã qua", {"han": D(-2), "han_cu": D(-1)}), ("việc dài", {"viec": "a" * 141}), ("hạn kéo quá 60 ngày", {"han": D(61)})):
		nem(ten, lambda x=x: k(**x), ValueError)


@ca("v1330 Viết gọn giúp: đọc đúng khuôn, bỏ hạn đã qua hay sai ngày, không việc thì không hạn, sai khuôn thì báo lỗi; việc AI có tên trên màn chi phí")
def _gon():
	g = lambda s: T.doc_viet_gon(s, NAY)  # noqa: E731
	la("đúng", g('Đây:\n{"tieu_de":"Họp","viec":"Bấm nhận ca \u2014 trước thứ Năm","han":"2027-01-07"}'), {"tieu_de": "Họp", "viec": "Bấm nhận ca - trước thứ Năm", "han": "2027-01-07"})
	la("hạn", [g('{"viec":"%s","han":"%s"}' % x)["han"] for x in (("a", "2027-01-04"), ("a", "thứ Năm"), ("", "2027-01-07"), ("a", ""))], ["", "", "", ""])
	for x in ("", "không rõ", "{hỏng}", None):
		nem(repr(x), lambda x=x: g(x), ValueError)
	dung("có tên", B.VIEC_AI in chi_phi_ai_thuan.TEN_VIEC)


@ca("v1330 màn: mỗi lúc một tờ lắc, việc tới hạn trước tin chưa đọc; việc cần làm đứng trước nội dung; chữ người nhập được thoát")
def _man():
	if not shutil.which("node"):
		return
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	s = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	ma = s[s.index("var BTB_MAU ="):s.index("var btbS =")] + s[s.index("/* THUẦN: thân màn đọc đủ một tin."):s.index("function btbXemTin(")]
	js = """function h(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')} var CC_CUA={hinh:function(){return ''}},BTB_CSS='';function dmy(x){return x} function btbSach(x){return x}
%s
function T(i,lac,k){return Object.assign({ma:'t'+i,tin:'t'+i,nhan:'n',ten:'<i>'+i,phu:'x',mau:'trang',dinh:'#000',lac:lac},k)}
function D(s,k){return s.split(k).length-1}
var M={het:0,giay:{}},a=btbBang({giay:[],to:[T(1,1),T(2,2,{chip:'Hạn <hôm nay',chip_mau:'do'}),T(3,2)]},M),b=btbBang({giay:[],to:[T(1,0),T(2,0)]},M);
var d=btbDocTin({ten:'<b>x',boi:'<b>x',ai:'a',den:'d',viec:'<b>x việc',han:'h',html:'<p>nội dung</p>',hoi:'<b>x'});
console.log(JSON.stringify({lac:[D(a,'data-btblac="'),a.indexOf('data-btblac="2"')<a.indexOf('data-btbto="t2"')&&a.indexOf('data-btblac="2"')>a.indexOf('data-btbto="t1"'),D(b,'data-btblac="')],thoat:[D(a,'<i>'),D(a,'<hôm'),D(d,'<b>x')],
 viec:d.indexOf('Việc cần làm')<d.indexOf('nội dung'),cho:D(d,'Đang chờ người đăng')}));""" % ma
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
	dung("chạy được: %s" % r.stderr[-300:], r.returncode == 0)
	la("đếm", json.loads(r.stdout), {"lac": [1, True, 0], "thoat": [0, 0, 0], "viec": True, "cho": 1})
