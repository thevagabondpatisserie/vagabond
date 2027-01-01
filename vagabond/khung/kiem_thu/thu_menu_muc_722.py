"""v722 (anh Việt 05/12/2026): thanh "Đang xem" và bảng chọn mục thay Vành nghiêng của
trang đặt bánh; tên mục mới (Bánh ổ hôm nay, Đặt bánh ổ trước, Đặt bánh của mùa, Giao bánh
tại tiệm); tagline của tiệm một nguồn; web không đưa số điện thoại, hỗ trợ qua Zalo OA.

Ca ở đây:
- chạy bộ ca node hanh_vi/menu_muc_722.mjs (hàm thuần thật, MenuMuc mount bằng Vue thật);
- quét mọi trang khách và câu máy chủ trả khách: không còn số điện thoại của tiệm, không
  còn đường gọi tel:, chữ mặc định trong sổ nhãn cũng vậy (dựng đúng chữ khách đọc);
- máy chủ dựng câu báo thật (mua_vu_web, ton_don_web, dat_ban) không có số;
- tagline đúng một nguồn, chân trang dùng nguồn đó.
"""
import json
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
APP = GOC / "vagabond"
SO = re.compile(r"0931[ .]?224[ .]?334|\+?84931224334|tel:")

# Trang và tệp khách nhìn thấy. Ngoài danh sách: trình biên tập (bien-tap-moi.js, ô nhập
# số điện thoại của thẻ Liên hệ là việc nội bộ) và app nội bộ /bep.
TRANG_KHACH = (
	sorted((APP / "public/web_vue").rglob("*.js")) + sorted((APP / "public/web_vue").rglob("*.css"))
	+ [p for p in sorted((APP / "public/web_order").glob("*.js")) if p.name != "bien-tap-moi.js"]
	+ sorted((APP / "www").rglob("*.html")) + [APP / "trang/banh.html", APP / "trang/tt.html"]
)


@ca("v722 bảng chọn mục: bộ ca node hanh_vi/menu_muc_722.mjs đều đạt")
def _():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/menu_muc_722.mjs"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la(r.stdout[-1500:] + r.stderr[-800:], r.returncode, 0)
	dung("đủ 9 ca", "9 ca dat, 0 ca hong" in r.stdout)


@ca("v722 không số điện thoại trên trang khách: mọi tệp trang, mọi chữ mặc định sổ nhãn, không còn số tiệm và đường gọi tel:")
def _():
	thay = []
	for p in TRANG_KHACH:
		if "/lib/" in str(p):
			continue
		for i, dong in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
			if SO.search(dong):
				thay.append("%s:%d" % (p.relative_to(GOC), i))
	la("chỗ còn số hoặc tel:", thay, [])
	dung("đủ nhiều tệp để phép quét có nghĩa", len(TRANG_KHACH) > 40)
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	la("chữ mặc định còn số", sorted(k for k, v in so.items() if SO.search(v.get("mac_dinh") or "")), [])
	from vagabond import noi_dung_web as nw
	la("nhãn máy chủ còn số", sorted(k for k, v in nw.NHAN.items() if SO.search(v.get("mac_dinh") or "")), [])


@ca("v722 câu máy chủ trả khách không có số: ngày mùa vụ đã đủ, vượt số tối đa, bánh đặt trước, đặt bàn đóng")
def _():
	from vagabond import mua_vu_web as mv
	dung("câu ngày ngưng không có số, mời nhắn Zalo", not SO.search(mv.CAU_NGAY_NGUNG % "24/12") and "nhắn Zalo" in mv.CAU_NGAY_NGUNG)
	goi = re.compile(r"[Gg]ọi 0931|qua số 0931|0931 224 334\.?[\"']")
	for tep in ("mua_vu_web.py", "ton_don_web.py", "dat_ban.py"):
		s = (APP / tep).read_text(encoding="utf-8")
		la(tep + " còn câu mời gọi số tiệm", goi.findall(s), [])
		# v1096: cửa bánh đặt trước hướng khách chọn ngày khác trên web, không mời nhắn Zalo (luật C13).
		dung(tep + " đúng cách hướng khách", ("hắn Zalo cho chúng tôi" in s) == (tep != "ton_don_web.py"))


@ca("v722 tagline của tiệm: một nguồn chu.js, chân trang và bảng chọn mục dùng nguồn đó, hệ thiết kế cùng câu")
def _():
	chu = (APP / "public/web_vue/kho/chu.js").read_text(encoding="utf-8")
	la("một câu", re.findall(r"export const TAGLINE = '([^']+)'", chu), ["Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015"])
	nguon = "".join(p.read_text(encoding="utf-8") for p in sorted((APP / "public/web_vue").rglob("*.js")) if p.name != "chu.js" and "/lib/" not in str(p))
	dung("không trang nào chép tay câu tagline", "Nhà sáng tạo bánh ngọt tại Sài Gòn" not in nguon)
	dung("chân trang đọc tagline qua nhãn sửa được", "h('p', {class: 'ctr-cau', 'aria-label': tagline()}, taglineDong().map(" in (APP / "public/web_vue/banh/chan-trang.js").read_text(encoding="utf-8"))
	# Codex #660: không trang nào dùng thẳng hằng TAGLINE/TAGLINE_DONG (bỏ qua trình biên tập), chỉ qua tagline()/taglineDong().
	la("trang dùng thẳng hằng tagline", sorted(p.name for p in (APP / "public/web_vue").rglob("*.js") if p.name != "chu.js" and "/lib/" not in str(p) and re.search(r"\bTAGLINE(?:_DONG)?\b", p.read_text(encoding="utf-8"))), [])
	dung("tagline() đọc nhãn tagline_tiem với chữ mặc định đúng TAGLINE", "t('tagline_tiem', 'Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015')" in chu)
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	la("nhãn tagline trong sổ", so["tagline_tiem"]["mac_dinh"], "Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015")
	dung("bỏ nhãn câu thương hiệu cũ không còn dùng", "ct630_thuong_hieu" not in so)
	dung("hai dòng ghép lại đúng câu", "export const TAGLINE_DONG = ['Nhà sáng tạo bánh ngọt', 'tại Sài Gòn từ 2015'];" in chu)
	dung("bỏ câu thương hiệu cũ ở chân trang", "Bánh Pháp thủ công ở Sài Gòn." not in nguon)


@ca("v722 tên mục mới ở mọi chữ khách đọc: không còn In season, Tại quầy, Có sẵn hôm nay làm tên mục; trang Vue, trang in sẵn và sổ nhãn cùng chữ")
def _():
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	moi = {"dat_banh_323acda9d": "00 / Đặt bánh của mùa", "dat_banh_289234b8c": "00 / Giao bánh tại The Vagabond",
		"dat_banh_5e7da44cb": "Đặt bánh ổ trước", "can_banh_hom_nay": "Cần bánh hôm nay? Xem mục Bánh ổ hôm nay"}
	la("sổ nhãn", {k: so[k]["mac_dinh"] for k in moi}, moi)
	cu = re.compile(r"In season|Tại quầy|Xem tab Có sẵn hôm nay|'Đặt bánh trước'|\"Đặt bánh trước\"")
	for tep in ("public/web_vue/banh/mau.js", "in_san_web.py"):
		chu_khach = re.findall(r"""\bt\(\s*['"][\w]+['"]\s*,\s*(['"][^'"]*['"])""", (APP / tep).read_text(encoding="utf-8"))
		la(tep + " còn tên mục cũ", [c for c in chu_khach if cu.search(c)], [])


@ca("v722 Codex #660 vòng 2: chữ liên kết Zalo ở trang Đặt bàn, Trả thẻ, Ứng tuyển dựng bằng Jinja thật theo nhãn nut_zalo; mọi liên kết zalo.me trên trang khách đều đi qua nhãn")
def _():
	sua = "Nhắn Zalo đã sửa"

	def dung_trang(tep, ctx):
		"""Dựng trang bằng Jinja thật khi máy có jinja2 (bench, máy anh); CI Python trần không có
		jinja2 thì dựng riêng các liên kết Zalo: tính đúng biểu thức {{ ... | e }} trong thẻ <a>."""
		goc = (APP / tep).read_text(encoding="utf-8")
		try:
			import jinja2
		except ImportError:
			import html
			from types import SimpleNamespace
			ns = {k: (SimpleNamespace(**v) if isinstance(v, dict) else v) for k, v in ctx.items()}
			ns.setdefault("nut_zalo", None)
			the = re.findall(r"<a [^>]*zalo\.me[^>]*>[^<]*</a>", goc)
			return "".join(re.sub(r"\{\{\s*(.+?)\s*\|\s*e\s*\}\}", lambda m: html.escape(str(eval(m.group(1), {}, ns))), a) for a in the)
		return jinja2.Environment().from_string(goc).render(**ctx)

	for tep, ctx in (("www/dat-ban.html", {"nhan": {"nut_zalo": sua, "dat_ban_ho_tro": "Cần hỗ trợ?"}}),
			("www/tra-the.html", {"nut_zalo": sua}), ("www/ung-tuyen.html", {"nut_zalo": sua})):
		la(tep + " theo nhãn đã sửa", re.findall(r"<a [^>]*zalo\.me[^>]*>([^<]*)</a>", dung_trang(tep, ctx)), [sua])
	la("trả thẻ: đọc nhãn hỏng thì vẫn hiện Zalo", re.findall(r"<a [^>]*zalo\.me[^>]*>([^<]*)</a>", dung_trang("www/tra-the.html", {})), ["Zalo"])
	for tep in ("www/tra_the.py", "www/ung_tuyen.py"):
		dung(tep + " đưa nhãn nut_zalo vào trang", 'context.nut_zalo = ' in (APP / tep).read_text(encoding="utf-8"))
	# Quét cùng loại: liên kết zalo.me nào trên trang khách cũng phải qua nhãn (data-vgb-chu hoặc Jinja).
	# Ngoại lệ có lý do: trang/tt.html là màn thanh toán tại quầy, cả trang chưa có hệ nhãn (chờ anh Việt quyết).
	thieu = []
	for p in [x for x in TRANG_KHACH if x.suffix == ".html" and x.name != "tt.html"]:
		for a in re.findall(r"<a [^>]*zalo\.me[^>]*>[^<]*</a>", p.read_text(encoding="utf-8")):
			if 'data-vgb-chu="nut_zalo"' not in a and "nut_zalo" not in a:
				thieu.append("%s: %s" % (p.relative_to(GOC), a[:80]))
	la("liên kết Zalo chưa qua nhãn", thieu, [])


@ca("v722 trang Khách sỉ phương án H: bốn lý do và biểu tượng loại hình một nguồn (si/app.js và trang in sẵn trùng); hai nút gạt đúng chữ anh Việt đặt")
def _():
	from vagabond import in_san_web as s
	app = (APP / "public/web_vue/si/app.js").read_text(encoding="utf-8")
	la("bốn lý do trùng trang in sẵn", re.findall(r"\['(bsi_ly_do_\d|bsi1188_ly_do_4)', '([^']+)'\]", app), [tuple(x) for x in s.SI_LY_DO])
	la("bốn lý do anh Việt đặt 06/12/2026, lý do 4 đổi 29/12/2026", [x[1].replace("\xa0", " ") for x in s.SI_LY_DO], ["Bánh chất lượng với tiêu chuẩn khắt khe",
		"Nguyên liệu tuyển lựa từ các vùng tốt nhất trên thế giới", "Quảng cáo kéo khách cùng The Vagabond trên mọi nền tảng", "Xuất hoá đơn đúng mặt hàng, đầy đủ giấy phép khi được yêu cầu thanh tra"])
	khoi = app[app.index("export const BIEU_TUONG"):app.index("export const LY_DO_SI")]
	for k, net in s.SI_BIEU_TUONG.items():
		dong = re.search(r"\b%s: \[(.*)\],?\n" % k, khoi)
		dung("biểu tượng %s có ở si/app.js" % k, dong is not None)
		la("biểu tượng %s trùng nét" % k, re.findall(r"'([a-z]+)', \{([^}]*)\}", dong.group(1)) if dong else [],
			[(the, ", ".join("%s: '%s'" % (a, v) for a, v in thuoc.items())) for the, thuoc in net])
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	# v769 (#704): nấc đăng ký đổi thành "Quán mới đăng ký" (khoá mới, bsi_the_dk đã gỡ).
	la("chữ nút gạt", [so["bsi_the_dn"]["mac_dinh"], so["bsi769_the_dk"]["mac_dinh"]], ["Đã có tài khoản", "Quán mới đăng ký"])
	h = s.html_banh_si({})
	dung("trang in sẵn mở sẵn thẻ đăng ký", 'aria-selected="true" data-si-the="dk"' in h and 'id="siDangKy"' in h)
	dung("trang sỉ không mời gọi điện", not re.search(r"[Gg]ọi Sales|gọi lại|tel:", h + app + (APP / "public/web_vue/si/kho-si.js").read_text(encoding="utf-8")))
