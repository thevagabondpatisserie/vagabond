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
	la("món tuần: mở đúng món theo slug của trang đặt bánh", gm.duong_dat(gm.tim(ds, "BADB-THU-2")), "/banh#/banh/phi-tu-tieu")
	la("tên có dấu phẩy, đ, số", gm.duong_dat({"ma": "X", "nguon": gm.NGUON_DAC_BIET, "khoa_banh": "bánh đậu stollen, hũ 200 gr"}),
		"/banh#/banh/banh-dau-stollen-hu-200-gr")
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
	c = t725._dung_trang("mini-panettone-thu", ds)
	la("context Mini (mở bằng link chữ)", c.duong_dat, "/banh#/in-season/BASS00062")
	la("context món tuần", t725._dung_trang("BADB-THU-2", ds).duong_dat, "/banh#/banh/phi-tu-tieu")
	try:
		import jinja2
	except ImportError:
		return
	html = jinja2.Template(mau).render(**vars(c))
	la("HTML: nút trỏ đúng bánh", re.findall(r'<a class="mon-nut" href="([^"]+)"', html), ["/banh#/in-season/BASS00062"])
