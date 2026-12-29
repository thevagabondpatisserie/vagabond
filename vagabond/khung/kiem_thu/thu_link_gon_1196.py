"""v1196 (anh Việt 29/12/2026): bỏ hẳn /banh và /banh# khỏi địa chỉ trang khách, link cũ vẫn mở đúng chỗ."""
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[2]
CHINH = "thevagabondpatisserie.com"


@ca("v1196 mở /banh trên tên miền khách: về / một lần chuyển, giữ mã quảng cáo; tắt bản Vue, bản cũ, xem trước thì ở lại")
def _chuyen():
	from vagabond.ten_mien import chuyen_ten_mien as c
	la("/banh", c(CHINH, "/banh"), ("/", 301))
	la("/banh/ giữ chuỗi hỏi", c(CHINH, "/banh/", "GET", "utm_source=fb&x=1"), ("/?utm_source=fb&x=1", 301))
	la("QR bàn cũ giữ mã bàn", c(CHINH, "/banh", "GET", "diem=TCV&ban=5&k=00ff"), ("/?diem=TCV&ban=5&k=00ff", 301))
	for m in ("order.", "www."):
		la(m + " đi thẳng một bước", c(m + CHINH, "/banh", "GET", "a=1", True), ("https://%s/?a=1" % CHINH, 301))
	la("order. khi công tắc tên miền tắt", c("order." + CHINH, "/banh", "GET", "", False), None)
	for hoi in ("ban=cu", "ban=CU&x=1", "bien_tap=1"):
		la("ở lại " + hoi, c(CHINH, "/banh", "GET", hoi), None)
	la("tắt bản Vue: /banh là trang cũ, không chạy vòng", (c(CHINH, "/banh", vue=False), c(CHINH, "/", vue=False)), (None, ("/banh", 302)))
	la("POST", c(CHINH, "/banh", "POST"), None)
	for d in ("/banh/bo-mon", "/banh/xong", "/banh/xong/T", "/banh-si", "/banh-co-san-hom-nay"):
		la("không đụng " + d, c(CHINH, d), None)
	for h in ("app." + CHINH, "erp." + CHINH, "x.s.frappe.cloud", "localhost:8000"):
		la("tên miền khác " + h, c(h, "/banh"), None)


@ca("v1196 hook thật: /banh trả 301 không cho trình duyệt nhớ, chuyển hướng khác giữ như cũ")
def _hook():
	from vagabond.khung.kiem_thu.thu_ten_mien_605 import _Req, _chay_hook
	for host, dich in ((CHINH, "/?a=1"), ("order." + CHINH, "https://%s/?a=1" % CHINH)):
		e, doc, H = _chay_hook(_Req(host, "/banh", qs=b"a=1"))
		r = e.get_response()
		la(host, (e.code, tuple(r), r.headers.get("Cache-Control")), (301, ("REDIRECT", dich, 301), "no-cache"))
	e, doc, H = _chay_hook(_Req(CHINH, "/shop"))
	la("WordPress cũ", e.get_response().headers, {})
	e, doc, H = _chay_hook(_Req(CHINH, "/banh"), bat=0)
	la("tắt bản Vue", e, None)


@ca("v1196 chữ có link cũ đổi thành link gọn; link khác, chữ khác giữ nguyên từng ký tự")
def _chu():
	from vagabond.link_gon import chu_gon, duong_gon
	W = "https://" + CHINH
	for vao, ra in (
		("💻Website: %s/banh" % W, "💻Website: " + W),
		("%s/banh#/in-store" % W, W + "/in-store"),
		("Xem %s/banh. Cảm ơn" % W, "Xem %s. Cảm ơn" % W),
		("Vào %s/banh?" % CHINH, "Vào %s?" % CHINH),
		("(%s/banh#/)" % W, "(%s)" % W),
		("%s/banh#/uu-dai/km-1, nhé" % W, "%s/uu-dai/km-1, nhé" % W),
		("%s/banh?utm_source=fb#/dat-truoc" % W, W + "/dat-truoc?utm_source=fb"),
		("%s/banh?utm_source=fb" % W, W + "/?utm_source=fb"),
		("Đặt bánh online: order.%s" % CHINH, "Đặt bánh online: " + CHINH),
		("https://order.%s/banh#/in-season\nDòng hai" % CHINH, W + "/in-season\nDòng hai"),
		("https://order.%s/tra-the/A1?k=2" % CHINH, W + "/tra-the/A1?k=2")):
		la(vao, chu_gon(vao), ra)
		la("chạy lại " + vao, chu_gon(ra), ra)
	for s in ("%s/banh/bo-mon" % W, "%s/banh-si" % W, "%s/banh-co-san-hom-nay" % W, "%s/banh/xong/T" % W, "https://app.%s/banh" % CHINH,
			"%s/banh?ban=cu" % W, "a@order.%s" % CHINH, "https://khac.vn/banh#/x", "", "bánh /banh"):
		la("giữ " + s, chu_gon(s), s)
	la("ô liên kết của khối web", [duong_gon(x) for x in ("/banh", "/banh#/dat-truoc", "/banh?a=1", "#/dat-truoc", "/thanh-vien#ho-so", "/banh-si", "https://r.grab.com/g/1", W + "/banh")],
		["/", "/dat-truoc", "/?a=1", "#/dat-truoc", "/thanh-vien#ho-so", "/banh-si", "https://r.grab.com/g/1", W])


@ca("v1196 khối web Marketing gõ /banh: bản trang khách đọc ra link gọn, ô khác giữ nguyên")
def _khoi():
	from vagabond import noi_dung_web as w
	la("khối", w._link_gon({"khoi": [{"id": "a", "lien_ket": "/banh", "anh": "/files/banh"}, {"id": "b"}, {"id": "c", "lien_ket": ""}], "nhan": {}}),
		{"khoi": [{"id": "a", "lien_ket": "/", "anh": "/files/banh"}, {"id": "b"}, {"id": "c", "lien_ket": ""}], "nhan": {}})


@ca("v1196 trang khách và link phát ra không còn chỗ nào dẫn tới /banh hay /banh#")
def _het():
	xau = re.compile(r"""(?:href|location\.href|location)\\?["']?\s*[:=]\s*\\?["']/banh\\?["'#?]|(?:order\.)?thevagabondpatisserie\.com/banh(?![\w/-])""")
	tep = [p for d in ("www", "public/web_vue", "public/web_order") for p in (GOC / d).rglob("*") if p.suffix in (".html", ".js", ".py")]
	tep += [p for p in GOC.glob("*.py") if p.name != "link_gon.py"] + [GOC / "trang/kiem-banh.js"]
	dung("có quét đủ tệp", len(tep) > 100)
	con = ["%s:%d" % (p.relative_to(GOC), i) for p in tep for i, d in enumerate(p.read_text(encoding="utf-8").split("\n"), 1) if xau.search(d)]
	la("chỗ còn dẫn /banh", con, [])
	from vagabond.link_ngan import duong_form
	la("form Sales gửi", duong_form("/dat-banh/k7m2xq9p", "utm=1"), "/?f=k7m2xq9p&utm=1")
