# -*- coding: utf-8 -*-
"""v1251 Số từ giấy bếp, máy điền Bếp làm và BTP sẵn trên màn Kiểm bánh (anh Việt chọn 30/12/2026).

`doc` chỉ đọc ảnh và đề nghị, không ghi. `ghi` ghi các món người xem đã tích, trong một giao dịch:
  - Bếp làm qua doc.save() của Kiem Banh Ngay, nên quyền Sales (v764), nhật ký và phần trừ BTP giữ nguyên;
  - BTP sẵn cộng trên dòng đã khoá, nhật ký mang khoá ảnh để một tờ không cộng hai lần.
Quyền từng ô giữ như cũ: Bếp làm do Sales, BTP sẵn do Bếp. Riêng phiếu cân mẻ hệ thống lấy từ nhóm Zalo bếp
thì Sales ghi được (anh Việt chọn 30/12/2026, xem giay_bep_zalo.py). Phép ghép ở giay_bep_so_banh_thuan.py.
"""

import hashlib
import json

import frappe
from frappe.utils import add_days, cint, get_datetime, getdate, nowdate

from vagabond import btp, giay_bep_so_banh_thuan as T, kiem_banh, quyen_kiem_banh

VIEC_AI = "doc_giay_bep"
TRAN_THANG = 800
ANH_TOI_DA = 6
BYTE_TOI_DA = 4 * 1024 * 1024


def _duoc():
	return {"sx": 1 if quyen_kiem_banh.phien_sua_bep_lam() else 0, "btp": 1 if btp._duoc_sua_btp() else 0}


def _json(v):
	if isinstance(v, str):
		try:
			return json.loads(v)
		except ValueError:
			return None
	return v


def _bang(ngay, khoa=False):
	kiem_banh.chan_ngay_da_qua(ngay)
	ten = "KB-%s" % ngay
	if not frappe.db.exists("Kiem Banh Ngay", ten):
		frappe.throw("Ngày này chưa có bảng Kiểm bánh. Bấm Đồng bộ rồi chụp lại.")
	doc = frappe.get_doc("Kiem Banh Ngay", ten, for_update=True) if khoa else frappe.get_doc("Kiem Banh Ngay", ten)
	if doc.tinh_trang == "Da chot":
		frappe.throw("Ngày này đã chốt sổ, không ghi thêm số.")
	return doc


def _anh(ds):
	from vagabond import doc_so_cong_thuc as dsc

	ds = _json(ds)
	ds = [str(x).strip()[:300] for x in ds if str(x or "").strip()] if isinstance(ds, list) else []
	if not ds:
		frappe.throw("Chưa có ảnh nào. Chụp hoặc chọn ảnh giấy bếp.")
	if len(ds) > ANH_TOI_DA:
		frappe.throw("Mỗi lần đọc tối đa %d ảnh. Chia làm nhiều lần." % ANH_TOI_DA)
	ra, co = [], set()
	for u in ds:
		f = frappe.db.get_value("File", {"file_url": u, "owner": frappe.session.user}, "name")
		if not f:
			frappe.throw("Không thấy ảnh vừa chụp trên máy chủ. Chụp lại.")
		b = frappe.get_doc("File", f).get_content(encodings=[])
		b = b.encode("latin-1") if isinstance(b, str) else (b or b"")
		loai = dsc.loai_anh(b)
		if not loai or len(b) > BYTE_TOI_DA:
			frappe.throw("Hệ thống chỉ đọc được ảnh chụp dưới 4 MB. Chụp lại bằng máy ảnh.")
		k = "giay:" + hashlib.sha256(b).hexdigest()[:16]
		if k not in co:
			co.add(k)
			ra.append((b, loai, k))
	return ra


def _luot():
	k = "vgb:doc_giay_bep:%s" % nowdate()[:7]
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) <= TRAN_THANG


def _goi_ai(anh, banh):
	from vagabond import doc_so_cong_thuc as dsc, mo_hinh_ai, tro_ly_loi

	khoa = dsc._khoa()
	try:
		import requests
	except ImportError:
		requests = None
	if not khoa or not requests:
		frappe.throw("Hệ thống chưa bật phần đọc ảnh. Gõ tay số như thường.")
	if not _luot():
		frappe.throw("Đã dùng đủ %d lượt đọc giấy bếp trong tháng. Gõ tay số như thường." % TRAN_THANG)
	import base64

	noi = [{"type": "image", "source": {"type": "base64", "media_type": l, "data": base64.b64encode(b).decode()}} for b, l, k in anh]
	bang = "\n".join("%d | %s | %s" % (i, b["ma"], b["ten"].replace("|", " ")) for i, b in enumerate(banh, 1))
	noi.append({"type": "text", "text": T.HOI % (bang, len(anh))})
	try:
		r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH,
			lambda m: mo_hinh_ai.than_yeu_cau(m, T.HE_THONG, noi, 6000, 0), 80, viec=VIEC_AI)
	except requests.exceptions.RequestException:
		frappe.throw("Phần đọc ảnh đang bận. Chụp lại sau, hoặc gõ tay số.")
	if r.status_code >= 400:
		try:
			than = r.json()
		except Exception:
			than = getattr(r, "text", "")[:2000]
		frappe.throw(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
	v = dsc.lay_json(mo_hinh_ai.doc_chu(r.json()))
	if v is None:
		frappe.throw("Hệ thống chưa đọc được giấy này. Chụp lại thẳng và đủ sáng, hoặc gõ tay số.")
	return v


def _moc_dem(ma):
	"""Dòng nhật ký Bếp gõ BTP sẵn lần cuối của mã. Gọi SAU khi đã khoá dòng BTP; đọc có khoá để thấy cả lần đếm vừa lưu
	trong lúc chờ khoá (đọc thường chỉ thấy số lúc bắt đầu lượt)."""
	return frappe.db.get_value(btp.DT_NK, {"ma_hang": ma, "truong": "so_btp", "ly_do": "nhap_tay"}, "name", order_by="creation desc", for_update=True) or ""


def _tu_nhom_bep(x):
	from vagabond import giay_bep_zalo

	return giay_bep_zalo.co_phieu(x)


def _dem_tay(ma):
	"""{mã: (ngày, tên dòng nhật ký) Bếp gõ BTP sẵn lần cuối}."""
	ra = {}
	for r in frappe.get_all(btp.DT_NK, filters={"ma_hang": ["in", ma], "truong": "so_btp", "ly_do": "nhap_tay"},
			fields=["name", "ma_hang", "luc"], order_by="creation desc", limit_page_length=0, ignore_permissions=True) if ma else []:
		if r.luc:
			ra.setdefault(r.ma_hang, (getdate(get_datetime(r.luc)), r.name))
	return ra


def _da_cong(ma, khoa):
	"""Đọc có khoá, cùng lý do với _moc_dem: hai người ghi cùng một phiếu thì người sau phải thấy lượt người trước."""
	return bool(frappe.db.get_value(btp.DT_NK, {"ma_hang": ma, "ly_do": T.LY_DO, "nguon": khoa}, "name", for_update=True))


@frappe.whitelist(methods=["POST"])
def doc(ngay=None, anh=None):
	"""Đọc ảnh giấy bếp, trả danh sách đề nghị. KHÔNG ghi số nào."""
	duoc = _duoc()
	if not (duoc["sx"] or duoc["btp"]):
		frappe.throw("Phần này dành cho Bếp và Sales.", frappe.PermissionError)
	ngay, nay = getdate(ngay), getdate()
	kb = _bang(ngay)
	tu = {d.ma_hang: d for d in frappe.get_single("BTP Banh O").dong if d.ma_hang}
	tren = {d.ma_hang: d for d in kb.dong if d.ma_hang}
	banh = [{"ma": m, "ten": (tren.get(m) or tu.get(m)).get("ten_banh") or m} for m in sorted(set(tren) | set(tu))]
	if not banh:
		frappe.throw("Bảng của ngày này chưa có món nào.")
	tep = _anh(anh)
	kq = T.ghep(_goi_ai(tep, banh), banh, [k for _b, _l, k in tep], ngay, nay)
	T.nhac_trung_trong_luot(kq["dong"])
	dong, du = _soat(kq, ngay, nay, duoc)
	return {"ngay": str(ngay), "dong": dong, "la": kq["la"], "khac": kq["khac"], "du": du}


def _soat(kq, ngay, nay, duoc):
	"""So các dòng đọc được với số ĐANG có trên bảng. Trả (dòng để hiện, số món đã đúng)."""
	# Máy đọc ảnh mất cả phút: lấy lại số trên bảng. Mốc đếm tay đọc TRƯỚC số BTP để không bao giờ mới hơn số đang hiện.
	dem = _dem_tay([x["ma"] for x in kq["dong"] if x["o"] == "btp"])
	tu = {d.ma_hang: d for d in frappe.get_single("BTP Banh O").dong if d.ma_hang}
	tren = {d.ma_hang: d for d in _bang(ngay).dong if d.ma_hang}
	dong, du = [], 0
	for x in kq["dong"]:
		d = tren.get(x["ma"])
		if x["o"] == "sx":
			y = T.soat_sx(x, cint(d.get("sx")) if d else 0, cint(d.get("huy")) if d else 0)
		elif x["ma"] not in tu:
			kq["la"].append({"ten": "%s (chưa có trên bảng BTP)" % x["viet"], "so": x["so"]})
			continue
		else:
			giong = frappe.db.exists(btp.DT_NK, {"ma_hang": x["ma"], "ly_do": T.LY_DO, "chenh": x["so"], "creation": [">=", add_days(nay, -3)]})
			luc, moc = dem.get(x["ma"]) or (None, "")
			y = T.soat_btp(dict(x, moc=moc), cint(tu[x["ma"]].so_btp), luc, _da_cong(x["ma"], x["khoa"]), bool(giong), nay)
		if y is None:
			du += 1
			continue
		y["hinh"] = (d.get("hinh") if d else "") or (tu[x["ma"]].get("hinh") if x["ma"] in tu else "") or ""
		y["ngay"] = str(x["ngay"] or "")
		y["duoc"] = duoc[x["o"]]
		dong.append(y)
	return dong, du


@frappe.whitelist(methods=["POST"])
def ghi(ngay=None, dong=None):
	"""Ghi các món đã tích. Món nào bảng vừa đổi hay phiếu đã cộng thì bỏ qua và báo lại, không đè."""
	try:
		ds = T.doc_dong_ghi(_json(dong))
	except ValueError as e:
		frappe.throw(str(e))
	ngay = getdate(ngay)
	sx, me = [x for x in ds if x["o"] == "sx"], [x for x in ds if x["o"] == "btp"]
	if sx:
		quyen_kiem_banh.chan_neu_khong_duoc()
	if me and not btp._duoc_sua_btp() and not (quyen_kiem_banh.phien_sua_bep_lam() and all(_tu_nhom_bep(x) for x in me)):
		frappe.throw("Cột BTP sẵn do Bếp ghi. Nhờ Bếp chụp phiếu cân mẻ.", frappe.PermissionError)
	doc = _bang(ngay, khoa=True)
	bo, xong, da = [], 0, []
	theo = {d.ma_hang: d for d in doc.dong}
	doi = 0
	for x in sx:
		d = theo.get(x["ma"])
		if d is None and not x["so"] + x["hong"]:
			bo.append({"ma": x["ma"], "chu": "Bảng chưa có món này, số 0 không cần ghi"})
			continue
		if d is None:
			# Bánh có vỏ trên bảng BTP nhưng hôm nay chưa có dòng: thêm dòng như nút Thêm mã.
			t = btp._khoa_dong(x["ma"])
			if t is None:
				bo.append({"ma": x["ma"], "chu": "Chưa có trên bảng, bấm Thêm mã rồi chụp lại"})
				continue
			d = doc.append("dong", kiem_banh.dong_moi(ma_hang=x["ma"], ten_banh=t.ten_banh, hinh=frappe.db.get_value("BTP Banh O Dong", t.name, "hinh") or ""))
		if cint(d.get("sx")) != x["hien"]:
			bo.append({"ma": x["ma"], "chu": "Có người vừa đổi thành %d, giữ số đó" % cint(d.get("sx"))})
			continue
		if x["hong"] and not x["hien"]:
			# Huỷ đang có số thì có thể đã gồm cái hỏng này (ghi, sửa về 0, ghi lại): giữ nguyên, để người xem.
			if cint(d.get("huy")):
				bo.append({"ma": x["ma"], "chu": "Đã ghi Bếp làm. Ô Huỷ giữ %d, chưa cộng %d cái hỏng, xem lại ô Huỷ" % (cint(d.get("huy")), x["hong"])})
			else:
				d.set("huy", x["hong"])
		d.set("sx", x["so"] + x["hong"])
		doi += 1
		da.append(x)
	if doi:
		doc.save()
		xong += doi
	for x in sorted(me, key=lambda y: (y["ma"], y["khoa"])):
		d = btp._khoa_dong(x["ma"])
		if d is None:
			bo.append({"ma": x["ma"], "chu": "Không còn trên bảng BTP"})
			continue
		if _da_cong(x["ma"], x["khoa"]):
			bo.append({"ma": x["ma"], "chu": "Phiếu này đã cộng rồi"})
			da.append(x)
			continue
		if _moc_dem(x["ma"]) != x["moc"]:
			bo.append({"ma": x["ma"], "chu": "Bếp vừa đếm lại tủ thành %d, có thể đã gồm phiếu này. Chụp lại để xem số mới" % cint(d.so_btp)})
			continue
		btp._ghi_o(d, {"so_btp": cint(d.so_btp) + x["so"]}, T.LY_DO, nguon=x["khoa"])
		xong += 1
		da.append(x)
	if any(x["phieu"] for x in da):
		from vagabond import giay_bep_zalo

		giay_bep_zalo.danh_dau(da)
	frappe.db.commit()
	return {"xong": xong, "bo": bo}
