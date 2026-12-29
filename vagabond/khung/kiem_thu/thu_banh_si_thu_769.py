# -*- coding: utf-8 -*-
"""v769 (#704): trang Khách sỉ cho quán mới, đăng ký thử croissant Échiré.

Chốt:
  1. phiếu đăng ký ghi nhu cầu (Thử bánh / Nhận bảng giá); trang cũ còn mở không gửi nhu cầu thì
     là Nhận bảng giá (form cũ là form xin giá); gửi chuỗi rỗng hay mã lạ thì báo lỗi, không tự
     đổi thành mặc định; Sales không sửa được nhu cầu khách đã gửi;
  2. tin Zalo nhóm Bán hàng nói rõ quán xin thử bánh; màn Sales đọc cột nhu cầu;
  3. trang in sẵn (máy không chạy JS) và trang Vue dùng cùng chữ, cùng mã nhu cầu, cùng hai ô ảnh;
     ảnh chỉ nhận tệp /files/, chưa tải ảnh thì không có khối ảnh; không còn ô mã số thuế;
  4. khoá nhãn đã gỡ nằm trong NHAN_DA_GO để nội dung đã lưu trên site vẫn lưu được;
  5. doctype có cột nhu cầu, đẩy mốc modified.
Dữ liệu trong ca là dữ liệu giả.
"""
import json
import re
import sys
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402
from vagabond import in_san_web as s  # noqa: E402
from vagabond import noi_dung_web as ndw  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
APP = GOC / "vagabond"
OK = {"ten_quan": "Café Thử", "sdt": "0909000111", "loai_hinh": "cafe", "luong": "duoi_50"}


@ca("v769 nhu cầu đăng ký: Thử bánh, Nhận bảng giá; trang cũ không gửi thì là Nhận bảng giá; rỗng hay mã lạ thì báo lỗi")
def _nhu_cau():
	la("thử bánh", bs.chuan_dang_ky(dict(OK, nhu_cau="thu_banh"))["nhu_cau"], "Thử bánh")
	la("bảng giá", bs.chuan_dang_ky(dict(OK, nhu_cau="bang_gia"))["nhu_cau"], "Nhận bảng giá")
	la("trang cũ không gửi nhu cầu", bs.chuan_dang_ky(dict(OK))["nhu_cau"], "Nhận bảng giá")
	for sai in ("", "mau_mien_phi", 0, False):
		nem("nhu cầu %r bị chặn" % (sai,), lambda sai=sai: bs.chuan_dang_ky(dict(OK, nhu_cau=sai)), ValueError)
	la("không gửi mã số thuế vẫn qua", bs.chuan_dang_ky(dict(OK, nhu_cau="thu_banh"))["mst"], "")


@ca("v769 tin Zalo nhóm Bán hàng: quán xin thử bánh có tiêu đề riêng và dòng nhu cầu; phiếu cũ không có nhu cầu đọc là Nhận bảng giá")
def _tin():
	thu = bs.tin_dang_ky(dict(bs.chuan_dang_ky(dict(OK, nhu_cau="thu_banh"))))
	dung("tiêu đề thử bánh", thu.startswith("QUÁN ĐĂNG KÝ THỬ BÁNH SỈ\n") and "Nhu cầu: Thử bánh" in thu)
	gia = bs.tin_dang_ky(dict(bs.chuan_dang_ky(dict(OK, nhu_cau="bang_gia"))))
	dung("tiêu đề cũ cho bảng giá", gia.startswith("QUÁN ĐĂNG KÝ ĐẶT BÁNH SỈ\n") and "Nhu cầu: Nhận bảng giá" in gia)
	cu = bs.tin_dang_ky({"ten_quan": "Café Thử", "sdt": "0909000111", "loai_hinh": "Quán cà phê", "luong_tuan": "Dưới 50 cái"})
	dung("phiếu không có nhu cầu", "Nhu cầu: Nhận bảng giá" in cu)
	dung("không gạch dài", not re.search("[\u2013\u2014]", thu + gia))


@ca("v769 Sales không sửa được nhu cầu khách đã gửi; danh sách đăng ký đọc cột nhu cầu")
def _khoa():
	class Phieu(dict):
		def __init__(self, **k):
			super().__init__(**k)
			self.flags = types.SimpleNamespace(dang_ky_web=False)
		__getattr__ = dict.get

		def is_new(self):
			return False

		def get_doc_before_save(self):
			return self.cu
	goc = dict(ten_quan="Café Thử", mst="", sdt="0909000111", loai_hinh="Quán cà phê", luong_tuan="Dưới 50 cái", ghi_chu="",
		bam_noi_dung="x", nhu_cau="Thử bánh", trang_thai="Chờ duyệt")
	moi = Phieu(**dict(goc, nhu_cau="Nhận bảng giá"))
	moi.cu = Phieu(**goc)
	nem("đổi nhu cầu bị chặn", lambda: bs.kiem_phieu_dang_ky(moi), Exception)
	giu = Phieu(**dict(goc, xu_ly="Đã gọi, hẹn mẫu thứ Sáu"))
	giu.cu = Phieu(**goc)
	bs.kiem_phieu_dang_ky(giu)
	nguon = (APP / "banh_si.py").read_text(encoding="utf-8")
	ham = nguon[nguon.index("def ds_dang_ky"):nguon.index("def tim_khach")]
	dung("ds_dang_ky đọc nhu_cau", '"nhu_cau"]' in ham)


@ca("v769 trang in sẵn và trang Vue cùng mã nhu cầu, cùng hai ô ảnh, cùng ba bước")
def _mot_nguon():
	kho = (APP / "public/web_vue/si/kho-si.js").read_text(encoding="utf-8")
	app = (APP / "public/web_vue/si/app.js").read_text(encoding="utf-8")
	nc_js = re.findall(r"\['([a-z_]+)', '(bsi769_[a-z_]+)', '([^']+)'\]", kho[kho.index("export const NHU_CAU"):])[:2]
	la("nhu cầu kho-si.js = in sẵn", nc_js, [tuple(x) for x in s.SI_NHU_CAU])
	la("mã nhu cầu = máy chủ", [(k, n) for k, _, n in s.SI_NHU_CAU], list(bs.NHU_CAU))
	anh_js = re.findall(r"\['(anh_si_[a-z_]+)', '(bsi769_[a-z0-9_]+)', '([^']+)'\]", app[app.index("export const ANH_SI"):])[:2]
	la("hai ô ảnh app.js = in sẵn", anh_js, [tuple(x) for x in s.SI_ANH])
	buoc_js = re.findall(r"\['(bsi769_buoc_\d)', '([^']+)'\]", app[app.index("export const BUOC_SI"):])
	la("ba bước app.js = in sẵn", buoc_js, [tuple(x) for x in s.SI_BUOC])
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	for ka, kc, md in s.SI_ANH:
		dung("%s là ô ảnh trong nhóm Ảnh trên trang" % ka, so[ka].get("anh") is True and so[ka]["nhom"] == "anh" and so[ka]["mac_dinh"] == "")
		la("chú thích %s" % kc, so[kc]["mac_dinh"], md)


def _than(h):
	return h[:h.index('<script type="application/json"')]


@ca("v769 trang in sẵn: H1 croissant, nút Đăng nhập đặt sỉ, hai nút, Thử bánh chọn sẵn, không còn ô mã số thuế, không giá")
def _in_san():
	t = _than(s.html_banh_si({}))
	la("một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", t), ["Croissant bơ Échiré cho quán cà phê"])
	dau = t[t.index('<div class="si-dau">'):t.index('<section class="si-mo-dau"')]
	dung("nút Đăng nhập đặt sỉ nằm ở đầu trang", 'data-si-mo-dn="1">Đăng nhập đặt sỉ</button>' in dau)
	dung("hai nút", 'data-si-thu-banh="1">Đăng ký thử bánh<' in t and 'data-si-bang-gia="1">Nhận bảng giá<' in t)
	dung("Thử bánh chọn sẵn", 'class="si-o-chon on" aria-pressed="true" data-si-nc="thu_banh"' in t and 'aria-pressed="false" data-si-nc="bang_gia"' in t)
	dung("không ô mã số thuế", "si_dk_mst" not in t and "Mã số thuế" not in t[:t.index("<footer")])
	dung("chưa tải ảnh: không khối ảnh", "si-anh-mo" not in t and "<figure" not in t)
	dung("không hứa mẫu miễn phí hay thời gian trả lời mới", not re.search(r"miễn phí|trong \d+ (giờ|phút)", t))


@ca("v769 ảnh trang in sẵn: chỉ tệp /files/ hợp lệ; ảnh có trong mồi để Vue dựng đúng ảnh đó")
def _anh():
	nd = {"nhan": {"anh_si_croissant": "/files/web-1a2b.jpg", "anh_si_mat_cat": "/files/web-3c4d.webp"}}
	h = s.html_banh_si(nd)
	t = _than(h)
	la("hai ảnh", re.findall(r'<img src="(/files/[^"]+)" alt="([^"]+)"', t), [("/files/web-1a2b.jpg", "Croissant bơ Échiré"), ("/files/web-3c4d.webp", "Mặt cắt croissant")])
	moi = json.loads(h[h.index('<script type="application/json"'):].split(">", 1)[1].rsplit("</script>", 1)[0])
	la("mồi mang hai ô ảnh", [moi["nhan"].get(k) for k in ("anh_si_croissant", "anh_si_mat_cat")], ["/files/web-1a2b.jpg", "/files/web-3c4d.webp"])
	for xau in ("https://la.example/a.jpg", "/files/a.svg", "/private/files/a.jpg", "/files/../a.jpg", '/files/a.jpg" onerror="x'):
		t = _than(s.html_banh_si({"nhan": {"anh_si_croissant": xau}}))
		dung("bỏ ảnh %s" % xau, "<figure" not in t and "onerror" not in t)
	t = _than(s.html_banh_si({"nhan": {"anh_si_mat_cat": "/files/web-3c4d.webp"}}))
	dung("một ảnh: khối một cột", 'class="si-anh-mo mot" data-si-anh="1"' in t)
	la("ô ảnh Biên tập web nhận đúng các đường dẫn đó", [ndw.anh_nhan_hop_le(u) for u in ("/files/web-1a2b.jpg", "https://la.example/a.jpg")], [True, False])


@ca("v769 khoá nhãn đã gỡ: có trong NHAN_DA_GO, không còn trong sổ nhãn, nội dung đã lưu giữ khoá cũ vẫn lưu được")
def _da_go():
	cu = ("bsi_dk_loi_mst", "bsi_dk_mst", "bsi_dk_mst_vd", "bsi_the_dk", "bsi_tieu_de_phu")
	dung("đã gỡ đủ", all(k in ndw.NHAN_DA_GO and k not in ndw.NHAN for k in cu))
	moi = ndw.bo_nhan_da_go({"bsi_the_dk": "Đăng ký nhận bảng giá", "bsi769_h1": "Croissant cho quán"})
	la("bỏ khoá cũ, giữ khoá mới", moi, {"bsi769_h1": "Croissant cho quán"})
	for k in ("bsi769_h1", "bsi769_mo_dn", "bsi769_nut_thu", "bsi769_nut_gia", "anh_si_croissant", "anh_si_mat_cat"):
		dung("khoá mới %s trong sổ nhãn" % k, k in ndw.NHAN)


@ca("v769 doctype Vagabond Dang Ky Si có cột Nhu cầu, đẩy mốc modified; không đổi các cột cũ")
def _doctype():
	d = json.loads((APP / "vagabond/doctype/vagabond_dang_ky_si/vagabond_dang_ky_si.json").read_text(encoding="utf-8"))
	f = {x["fieldname"]: x for x in d["fields"]}
	dung("có cột", f.get("nhu_cau", {}).get("fieldtype") == "Data" and f["nhu_cau"].get("read_only") == 1)
	la("thứ tự", d["field_order"][:3], ["ten_quan", "nhu_cau", "mst"])
	dung("mốc modified mới", d["modified"] >= "2026-12-10")
	dung("cột cũ giữ nguyên", all(k in f for k in ("ten_quan", "mst", "sdt", "loai_hinh", "luong_tuan", "ghi_chu", "trang_thai", "bam_noi_dung")))


@ca("v769 thẻ đăng ký trên màn Sales: chip trạng thái và chip nhu cầu chữ từ 13 điểm (Codex #707, sổ mẫu loại 9)")
def _chip_13():
	nguon = (APP / "public/js/bep/64-banh-si.js").read_text(encoding="utf-8")
	ham = nguon[nguon.index("function bsiTheDk(r)"):nguon.index("function bsiTheKhach(r)")]
	chip = re.findall(r"border-radius:999px;[^\"']*", ham)
	dung("thẻ có chip trạng thái và chip nhu cầu", len(chip) >= 2)
	co = [float(x) for c in chip for x in re.findall(r"font-size:([0-9.]+)px", c)]
	dung("mỗi chip có cỡ chữ", len(co) == len(chip))
	dung("mọi chip từ 13 điểm: %r" % (co,), co and min(co) >= 13)
