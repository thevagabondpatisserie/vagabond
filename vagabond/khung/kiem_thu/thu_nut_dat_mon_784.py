# -*- coding: utf-8 -*-
"""v784 (anh Việt 11/12/2026): nút "Đặt bánh trên trang của The Vagabond" trên trang /mon mở
thẳng đúng bánh, không về trang chủ.

Sự cố: khách bấm thẻ Gửi món trong Chat tư vấn khách, mở trang /mon của Mini Classic
Panettone, bấm nút đặt bánh thì về trang chủ (Bánh sinh nhật hôm nay), phải tự tìm lại bánh.
Nguyên nhân: mon.html gắn cứng href="/banh".

Ca chốt:
  - bánh theo mùa: nút mở /in-season/<mã size>, đúng size của trang (Mini mở Mini, size lớn
    mở size lớn); mã có ký tự lạ được mã hoá;
  - món Đặc biệt tuần: nút mở /banh/<tên thẻ> theo đúng luật slug của trang đặt bánh
    (thuan.js): "phi tử tiếu" thành phi-tu-tieu, như ca DOM F71 mở được;
  - thiếu dữ liệu (bản nhớ cũ chưa có khoá, nguồn lạ): về trang đặt bánh như cũ, không link hỏng;
  - _dac_biet gắn khoá thẻ, gop_mon giữ khoá;
  - trang /mon dựng ra HTML có đúng link đó, không còn href="/banh" gắn cứng trên nút.
"""
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import google_merchant as gm  # noqa: E402
from vagabond.khung.kiem_thu import thu_seo_noel_725 as t725  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _ds():
	return t725._ds() + gm.gop_mon([[t725._b("BADB-THU-2", "Bánh Phi Tử Tiếu 16cm", 880000, nguon=gm.NGUON_DAC_BIET, khoa_banh="phi tử tiếu")]])


@ca("v784 nút Đặt bánh trên /mon: bánh mùa mở đúng size ở tab In season, món tuần mở đúng món, thiếu dữ liệu về trang đặt bánh")
def _duong_dat():
	ds = _ds()
	la("Mini Panettone: mở khung chọn của mùa, chọn sẵn size Mini", gm.duong_dat(gm.tim(ds, "BASS00062")), "/banh#/in-season/BASS00062")
	la("size lớn: chọn sẵn size lớn", gm.duong_dat(gm.tim(ds, "BASS00061")), "/banh#/in-season/BASS00061")
	la("mã có ký tự lạ được mã hoá", gm.duong_dat({"ma": "A B/1", "nguon": gm.NGUON_MUA}), "/banh#/in-season/A%20B%2F1")
	la("món tuần: mở đúng món theo slug của trang đặt bánh, giữ đúng cỡ (Codex #726)", gm.duong_dat(gm.tim(ds, "BADB-THU-2")), "/banh?co=BADB-THU-2#/banh/phi-tu-tieu")
	la("tên có dấu phẩy, đ, số", gm.duong_dat({"ma": "X", "nguon": gm.NGUON_DAC_BIET, "khoa_banh": "bánh đậu stollen, hũ 200 gr"}),
		"/banh?co=X#/banh/banh-dau-stollen-hu-200-gr")
	la("món tuần chưa có khoá (bản nhớ cũ): về trang đặt bánh", gm.duong_dat(gm.tim(ds, "BADB-THU-1")), "/banh")
	la("khoá toàn ký tự lạ: về trang đặt bánh", gm.duong_dat({"ma": "X", "nguon": gm.NGUON_DAC_BIET, "khoa_banh": "!!!"}), "/banh")
	la("nguồn lạ, rỗng: về trang đặt bánh", (gm.duong_dat({"ma": "X", "nguon": "khac"}), gm.duong_dat(None), gm.duong_dat({"nguon": gm.NGUON_MUA})),
		("/banh", "/banh", "/banh"))
	la("gop_mon giữ khoá thẻ", gm.tim(ds, "BADB-THU-2")["khoa_banh"], "phi tử tiếu")
	nguon = (GOC / "vagabond/google_merchant.py").read_text()
	dung("_dac_biet gắn khoá thẻ của đợt cho từng size", '"khoa_banh": m["khoa"]' in nguon.split("def _dac_biet", 1)[1].split("def _theo_mua", 1)[0])


@ca("v784 trang /mon dựng ra nút đặt bánh có link đúng bánh, không còn href=\"/banh\" gắn cứng")
def _trang():
	ds = _ds()
	mau = (GOC / "vagabond/www/mon.html").read_text()
	dung("mẫu không còn nút gắn cứng /banh", '<a class="mon-nut" href="/banh">' not in mau and 'href="{{ duong_dat }}"' in mau)
	# Luật v692: link khách thấy là đường sạch, không /banh#.
	c = t725._dung_trang("mini-panettone-thu", ds)
	la("context Mini (mở bằng link chữ)", c.duong_dat, "/in-season/BASS00062")
	la("context món tuần", t725._dung_trang("BADB-THU-2", ds).duong_dat, "/banh/phi-tu-tieu?co=BADB-THU-2")
	la("context món tuần chưa có khoá: trang chủ", t725._dung_trang("BADB-THU-1", ds).duong_dat, "/")
	try:
		import jinja2
	except ImportError:
		return
	html = jinja2.Template(mau).render(**vars(c))
	la("HTML: nút trỏ đúng bánh, đường sạch", re.findall(r'<a class="mon-nut" href="([^"]+)"', html), ["/in-season/BASS00062"])


@ca("v784 thẻ Gửi món: link mở thẳng khung chọn bánh trên trang đặt bánh (đường sạch), không qua trang /mon, không về trang chủ khi có bánh")
def _gui_mon():
	ds = _ds()
	cakes = [{"k": "CANDLE", "sizes": [{"id": "BTHU-C16"}, {"id": "BTHU-C20"}]}, {"k": "Phi Tử Tiếu", "sizes": [{"id": "BADB-THU-2"}]},
		{"k": "", "sizes": [{"id": "BTHU-RONG"}]}, {"k": "Bánh Mini Panettone Thử", "sizes": [{"id": "BASS00062"}]}]
	l = gm.link_dat_theo_ma(ds, cakes, "https://vd.thu/")
	la("bánh thường: /banh/<tên bánh>, mỗi cỡ giữ đúng cỡ Sales gửi (Codex #726)", (l["BTHU-C16"], l["BTHU-C20"]),
		("https://vd.thu/banh/candle?co=BTHU-C16", "https://vd.thu/banh/candle?co=BTHU-C20"))
	la("bánh mùa: khung mùa chọn sẵn size, thắng dòng danh mục", l["BASS00062"], "https://vd.thu/in-season/BASS00062")
	la("món tuần: đúng món, đúng cỡ", l["BADB-THU-2"], "https://vd.thu/banh/phi-tu-tieu?co=BADB-THU-2")
	dung("bánh tên rỗng: không có link (nơi gọi về trang chủ)", "BTHU-RONG" not in l)
	la("món tuần chưa có khoá: về trang chủ", l["BADB-THU-1"], "https://vd.thu/")
	dung("không link nào trỏ trang /mon hay chứa #", all("/mon/" not in x and "#" not in x for x in l.values()))
	la("đường sạch", [gm.duong_sach(x) for x in ("/banh#/in-season/A", "/banh", "/banh#/banh/b", "", "/banh?co=X1#/banh/b")],
		["/in-season/A", "/", "/banh/b", "/", "/banh/b?co=X1"])
	la("mã cỡ có ký tự lạ được mã hoá", gm.link_dat_theo_ma([], [{"k": "A", "sizes": [{"id": "X 1/2"}]}], "")["X 1/2"], "/banh/a?co=X%201%2F2")

	from vagabond import hop_thu_don as htd, in_san_web, kiem_banh
	cu = (gm.mon_dua_google, kiem_banh.co_the_ban_hom_nay, in_san_web.danh_muc)
	try:
		gm.mon_dua_google = lambda: ds
		kiem_banh.co_the_ban_hom_nay = lambda: {}
		in_san_web.danh_muc = lambda ton: {"cakes": cakes}
		w = htd._web_theo_ma()
		la("Gửi món: Mini mở khung mùa", w["BASS00062"]["link"], gm.GOC + "/in-season/BASS00062")
		la("Gửi món: bánh thường mở đúng bánh, đúng cỡ", w["BTHU-C20"]["link"], gm.GOC + "/banh/candle?co=BTHU-C20")
		dung("Gửi món: bánh mùa giữ ảnh, mô tả của trang web", w["BASS00062"]["anh"] and w["BASS00062"]["mo_ta"])
		in_san_web.danh_muc = lambda ton: 1 / 0
		w = htd._web_theo_ma()
		la("danh mục đọc hỏng: bánh mùa vẫn có link đúng", w["BASS00062"]["link"], gm.GOC + "/in-season/BASS00062")
		gm.mon_dua_google = lambda: 1 / 0
		la("cả hai đọc hỏng: rỗng, thẻ vẫn gửi", htd._web_theo_ma(), {})
	finally:
		gm.mon_dua_google, kiem_banh.co_the_ban_hom_nay, in_san_web.danh_muc = cu
	nguon = (GOC / "vagabond/hop_thu_don.py").read_text()
	dung("thẻ không có link thì về trang chủ, không còn /banh cũ", 'gm.GOC + "/"})' in nguon and 'gm.GOC + "/banh"' not in nguon)


def _ds_co():
	b = lambda ma, ten, gia, k, **kw: dict({"ma": ma, "ten": ten, "mo_ta": "", "anh": "/files/%s.jpg" % ma, "gia": gia, "con": gm.CON,
		"nguon": gm.NGUON_MUA, "khoa_nhom": k}, **kw)
	return gm.gop_mon([[b("BTHU-P1", "Bánh Panettone Thử, 1 kg/bánh", 780000, "pan-thu"), b("BTHU-P2", "Bánh Mini Panettone Thử, 250 gr/bánh", 320000, "pan-thu"),
		b("BTHU-B1", "Bánh Bûche Thử", 990000, "buche-thu")],
		[dict(b("BTHU-D16", "Bánh Tuần Thử 16cm", 880000, "", nguon=gm.NGUON_DAC_BIET), khoa_banh="bánh tuần thử"),
		dict(b("BTHU-D12", "Bánh Tuần Thử 12cm", 660000, "", nguon=gm.NGUON_DAC_BIET), khoa_banh="bánh tuần thử")]])


@ca("v784 trang /mon vẽ lại: chip chọn cỡ đúng các size của cùng bánh, rẻ trước, đánh dấu size đang xem; nút đầu trang theo nhãn trang đặt bánh; đường dẫn không gạch chân")
def _ve_lai():
	ds = _ds_co()
	co = gm.cac_co(ds, gm.tim(ds, "BTHU-P2"))
	la("bánh mùa hai size: rẻ trước, quy cách sau dấu phẩy", [(x["gia"], x["nhan"], x["on"]) for x in co],
		[(gm.chu_gia(320000), "250 gr/bánh", True), (gm.chu_gia(780000), "1 kg/bánh", False)])
	la("link từng size là trang /mon của size đó", [x["duong"] for x in co], ["/mon/BTHU-P2", "/mon/BTHU-P1"])
	la("bánh một size: không có chip", gm.cac_co(ds, gm.tim(ds, "BTHU-B1")), [])
	la("món tuần: chip theo khoá thẻ, quy cách cm", [(x["nhan"], x["on"]) for x in gm.cac_co(ds, gm.tim(ds, "BTHU-D16"))], [("12cm", False), ("16cm", True)])
	la("chưa có khoá: không chip", gm.cac_co(ds, dict(gm.tim(ds, "BTHU-D16"), khoa_banh="")), [])
	la("quy cách", [gm.quy_cach(x) for x in ("A, 250 gr/bánh", "Bánh X 16cm", "Bánh Y", None)], ["250 gr/bánh", "16cm", "", ""])
	c = t725._dung_trang("BTHU-P2", ds)
	la("context: chip, nhãn nút đầu trang mặc định như trang đặt bánh",
		(len(c.cac_co), c.chu_chon_co, c.chu_dat_ban, c.chu_khach_si, c.chu_thanh_vien), (2, "Chọn cỡ", "Đặt bàn", "Khách sỉ", "Thành viên"))
	la("bánh cùng nhóm có giá", [x["gia"] for x in c.cung_nhom], [gm.chu_gia(780000), gm.chu_gia(990000)])
	s = t725._dung_trang("BTHU-P2", ds, {"mon784_chon_co": "Cỡ bánh", "nut_khach_si": "Quán, khách sỉ"})
	la("Marketing sửa nhãn ở Biên tập web", (s.chu_chon_co, s.chu_khach_si), ("Cỡ bánh", "Quán, khách sỉ"))
	mau = (GOC / "vagabond/www/mon.html").read_text()
	dung("đường dẫn không gạch chân, ngăn cách bằng CSS", ".mon-duong a{display:inline-flex;align-items:center;min-height:44px;color:inherit;text-decoration:none}" in mau
		and '.mon-duong a+a::before{content:"\\203A"' in mau and '<span aria-hidden="true">/</span>' not in mau)
	dung("chip cỡ, nút dịch vụ, nút đặt cao từ 44 điểm", "min-height:56px" in mau and ".mon-dv a{display:inline-flex;align-items:center;min-height:44px" in mau and "min-height:52px" in mau)
	try:
		import jinja2
	except ImportError:
		return
	html = jinja2.Template(mau).render(**vars(c))
	la("HTML: chip size đang xem có aria-current", re.findall(r'<a href="([^"]+)" aria-current="page">', html), ["/mon/BTHU-P2"])
	dung("HTML: logo về trang chủ, ba nút dịch vụ", '<a href="/" class="tk-logo">' in html and all('href="%s"' % d in html for d in ("/dat-ban", "/banh-si", "/thanh-vien")))
	h1 = jinja2.Template(mau).render(**vars(t725._dung_trang("BTHU-B1", ds)))
	dung("HTML bánh một size: không có hàng chọn cỡ", "mon-co" not in h1.split("</style>")[-1])
