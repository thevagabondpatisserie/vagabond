# -*- coding: utf-8 -*-
"""Soạn sẵn đơn đặt trên sàn (Shopee...) ngay trong chi tiết Đơn mua hàng (v1145).

Anh Việt 28/12/2026: "có cách nào máy đi mua shopee dùm luôn được không". Shopee không mở lệnh đặt
hàng cho phần mềm bên mua và điều khoản không cho phần mềm tự động, nên hệ thống KHÔNG đặt hàng:
chỉ nhớ link từng món, chia theo kho nhận, soạn địa chỉ và thông tin hoá đơn để Thu mua chép.
Người bấm mua và trả tiền.

Địa chỉ kho và người nhận đọc từ ô Địa chỉ giao trên đơn đặt hàng của Vagabond Settings, một nguồn với tờ gửi
nhà cung cấp (don_dat_hang.py).
Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import html as _html
import re
from urllib.parse import urlsplit, urlunsplit

import frappe

from vagabond.bo_phan_nguoi import ten_ngan_kho

DT = "Vagabond Link Mua"
# Giá trị ô Kênh đặt hàng mặc định của nhà cung cấp: người tự đặt trên ứng dụng của họ, không gửi email.
KENH_APP = "App nhà cung cấp"
DAI_LINK, DAI_LOAI = 500, 140


# ------------------------------------------------------------ phần thuần


def doc_link(chu):
	"""THUẦN: link sản phẩm trong đoạn chữ dán vào (nút Chia sẻ của Shopee chép cả câu mời lẫn link).

	Trả (link, câu lỗi). Chỉ nhận trang web công khai; link sản phẩm shopee.vn bỏ phần đuôi theo dõi."""
	chu = str(chu or "").strip()
	m = re.search(r"https?://[^\s<>\"'\\]+", chu, re.I)
	if not m:
		return "", "Chưa thấy link. Trên Shopee mở sản phẩm, bấm Chia sẻ, chọn Sao chép liên kết rồi dán vào đây."
	try:
		p = urlsplit(m.group(0).rstrip(".,;:!?)]}"))
		may, cong = (p.hostname or "").lower(), p.port
	except ValueError:
		return "", "Link không đúng dạng."
	if p.username or p.password or cong or not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", may):
		return "", "Link không đúng dạng."
	bo_duoi = may in ("shopee.vn", "www.shopee.vn") and (re.search(r"-i\.\d+\.\d+$", p.path) or re.match(r"^/product/\d+/\d+", p.path))
	link = urlunsplit(("https", may, p.path, "" if bo_duoi else p.query, ""))
	if len(link) > DAI_LINK:
		return "", "Link quá dài. Dùng nút Chia sẻ của ứng dụng để lấy link ngắn."
	return link, ""


def dia_chi_kho(mau_in, kho):
	"""THUẦN: địa chỉ giao của một kho theo mẫu in Đơn đặt hàng ({% if "D1" in wh %}{% set wh_dc = "..." %}).
	Không nhận ra thì rỗng, không đoán. Chỉ còn dùng để chép mẫu cũ sang cài đặt (don_dat_hang.tu_mau_cu)."""
	for dau, dc in re.findall(r"""if\s+["']([^"']+)["']\s+in\s+wh\s*%}\s*{%\s*set\s+wh_dc\s*=\s*["']([^"']*)["']""", str(mau_in or "")):
		if dau in str(kho or ""):
			return _html.unescape(dc).strip()
	return ""


def nguoi_nhan(mau_in):
	"""THUẦN: dòng người nhận in dưới địa chỉ giao ("Tên (chức danh) · số điện thoại"). Mẫu ghi khác đi thì rỗng."""
	m = re.search(r"Người nhận:\s*(.*?)\s*(?:<br|</td)", _html.unescape(str(mau_in or "")), re.S)
	chu = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
	return "" if "{{" in chu or "{%" in chu else chu


def la_san(ten, kenh):
	"""THUẦN: nhà cung cấp này người tự đặt trên ứng dụng, sàn (không gửi email đặt hàng)."""
	return kenh == KENH_APP or bool(re.search(r"shopee|lazada|tiktok|\btiki\b", str(ten or ""), re.I))


def gom_theo_kho(dong):
	"""THUẦN: dòng đơn còn chờ hàng -> [{kho, mon: [...]}] theo thứ tự trên đơn.

	Cùng kho, cùng món, đơn vị, hãng và lời dặn thì gộp số: trên sàn chỉ bỏ giỏ một lần. Khác đơn vị giữ riêng."""
	ra, cho = [], {}
	for d in dong or []:
		con = float(d.get("con_lai") or 0)
		if con <= 0.0001:
			continue
		kho = d.get("kho") or ""
		if kho not in cho:
			cho[kho] = {"kho": kho, "mon": [], "_co": {}}
			ra.append(cho[kho])
		k = tuple(d.get(x) or "" for x in ("ma", "dvt", "hang", "dan"))
		co = cho[kho]["_co"].get(k)
		if co:
			co["sl"] += con
			co["so_dong"] += 1
			continue
		m = {x: d.get(x) or "" for x in ("ma", "ten", "dvt", "hang", "dan")}
		m.update(sl=con, gia=float(d.get("gia") or 0), so_dong=1)
		cho[kho]["_co"][k] = m
		cho[kho]["mon"].append(m)
	for n in ra:
		n.pop("_co")
	return ra


def hoa_don_cty(ten, mst, email, phap_nhan):
	"""THUẦN: thông tin xuất hoá đơn của công ty đứng tên đơn. Địa chỉ chỉ điền khi đúng pháp nhân đã khai."""
	dc = ""
	if mst and re.sub(r"\D", "", str(mst)) == phap_nhan["mst"]:
		dc = re.sub(r"\s*\([^)]*\)", "", phap_nhan["dia_chi"][0]["dia_chi"])
	return {"ten": ten or "", "mst": mst or "", "dia_chi": dc, "email": email or ""}


# ------------------------------------------------------------ phần chạm hệ


def _link_da_nho(ncc, cac_ma):
	return {r.mon: r for r in frappe.get_all(DT, filters={"ncc": ncc, "mon": ["in", cac_ma]},
		fields=["mon", "link", "loai"], order_by="modified asc", limit_page_length=0)} if cac_ma else {}


def khoi(d, mon):
	"""Khối đặt hàng cho màn chi tiết đơn mua (mua_hang.xem_po gọi sau khi kiểm quyền). None thì màn không hiện.

	Hiện khi đơn đã xác nhận, còn hàng chưa về, và nhà cung cấp đặt qua ứng dụng hoặc đã có link nhớ sẵn."""
	if d.docstatus != 1 or d.status in ("Closed", "On Hold"):
		return None
	nhom = gom_theo_kho([dict(m, kho=r.warehouse) for m, r in zip(mon, d.items)])
	if not nhom:
		return None
	cac_ma = sorted({m["ma"] for n in nhom for m in n["mon"] if m["ma"]})
	nho = _link_da_nho(d.supplier, cac_ma)
	kenh = frappe.db.get_value("Supplier", d.supplier, "kenh_dat_hang_mac_dinh") if frappe.db.has_column("Supplier", "kenh_dat_hang_mac_dinh") else ""
	if not la_san(d.supplier_name or d.supplier, kenh) and not any(x.link for x in nho.values()):
		return None
	from vagabond.don_web import PHAP_NHAN
	from vagabond.hoa_don_thu import DIA_CHI_MAC_DINH
	from vagabond.don_dat_hang import cai_dat_giao, doc_giao

	anh = {r.name: r.image for r in frappe.get_all("Item", filters={"name": ["in", cac_ma]}, fields=["name", "image"], limit_page_length=0)} if cac_ma else {}
	giao = cai_dat_giao()
	for n in nhom:
		n["dia_chi"], n["nguoi_nhan"] = doc_giao(giao, n["kho"])
		n["kho"] = ten_ngan_kho(n["kho"])
		for m in n["mon"]:
			x = nho.get(m["ma"]) or {}
			m.update(link=x.get("link") or "", loai=x.get("loai") or "", anh=anh.get(m["ma"]) or "")
	cty = frappe.db.get_value("Company", d.company, ["company_name", "tax_id"], as_dict=True) or {}
	hop = frappe.db.get_single_value("Vagabond Settings", "hd_thu_dia_chi") or DIA_CHI_MAC_DINH
	return {"nhom": nhom, "hoa_don": hoa_don_cty(cty.get("company_name"), cty.get("tax_id"), hop.strip(), PHAP_NHAN)}


@frappe.whitelist(methods=["POST"])
def luu_link(ncc=None, mon=None, link="", loai=""):
	"""Thu mua dán link sản phẩm của một món ở một nhà cung cấp. Link trống là bỏ link đã nhớ."""
	from vagabond.ncc import _kiem

	_kiem("lưu link mua hàng")
	if not (ncc and frappe.db.exists("Supplier", ncc)) or not (mon and frappe.db.exists("Item", mon)):
		frappe.throw("Không tìm thấy mặt hàng hoặc nhà cung cấp.")
	sach, loi = doc_link(link) if str(link or "").strip() else ("", "")
	if loi:
		frappe.throw(loi)
	loai = re.sub(r"\s+", " ", str(loai or "")).strip()[:DAI_LOAI]
	# Hai người dán cùng lúc: khoá nhà cung cấp rồi mới tìm, và tìm bằng câu đọc có khoá để thấy bản ghi
	# người kia vừa lưu (câu đọc thường vẫn thấy ảnh chụp cũ của giao dịch). Không thì ra hai bản ghi một món.
	frappe.db.get_value("Supplier", ncc, "name", for_update=True)
	co = frappe.db.get_value(DT, {"ncc": ncc, "mon": mon}, "name", for_update=True)
	doc = frappe.get_doc(DT, co, for_update=True) if co else frappe.get_doc({"doctype": DT, "ncc": ncc, "mon": mon})
	doc.link, doc.loai = sach, loai if sach else ""
	doc.save(ignore_permissions=True) if co else doc.insert(ignore_permissions=True)
	return {"ok": 1, "link": doc.link, "loai": doc.loai}
