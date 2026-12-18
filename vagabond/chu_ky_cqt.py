# -*- coding: utf-8 -*-
"""Chữ ký số cơ quan thuế trên hoá đơn mua: đọc XML, kéo XML từ M-Invoice (v768).

Vì sao có tệp này
-----------------
Kế toán báo 10/12/2026: hoá đơn đầu vào trên ERP "chưa có chữ ký số của cơ
quan thuế". Đo trên site cùng ngày: mọi XML máy đã đính từ hộp thư hoadon@
đều đủ (có mã thì có chữ ký CQT), nhưng khoảng hai phần ba hoá đơn mua từ
13/11 KHÔNG có XML nào, chỉ có PDF. PDF là bản thể hiện, không mang chữ ký.
Nhà cung cấp hay chỉ gửi đường dẫn tra cứu, hoặc chỉ gửi PDF.

Anh Việt chọn 10/12/2026: máy tự tải XML từ M-Invoice cho hoá đơn mua còn
thiếu, và mỗi hoá đơn mua có ô Chữ ký CQT để kế toán thấy ngay tờ nào đủ.
M-Invoice lấy hoá đơn đầu vào từ cổng hoá đơn điện tử của Tổng cục Thuế nên
bản XML ở đó mang mã và chữ ký của cơ quan thuế.

Luật hoá đơn (Nghị định 123, Thông tư 78)
-----------------------------------------
- Ký hiệu bắt đầu bằng C là hoá đơn có mã của cơ quan thuế: XML hợp lệ có
  thẻ MCCQT và chữ ký trong DSCKS/CQT.
- Ký hiệu bắt đầu bằng K là hoá đơn không có mã: không có chữ ký CQT, vẫn
  hợp lệ. Không được báo thiếu.
- Ký tự thứ tư là M là hoá đơn khởi tạo từ máy tính tiền: có mã CQT nhưng
  không có chữ ký CQT, vẫn hợp lệ.

Luật của mô đun
---------------
- Chỉ ĐÍNH THÊM tệp và ghi ô Chữ ký CQT. Không sửa số tiền, không ghi sổ,
  không đụng chứng từ đã ghi sổ.
- XML kéo về phải khớp đúng hoá đơn M-Invoice (MST người bán, số, ký hiệu)
  và người mua là công ty, sai thì không đính.
- XML là chứng từ gốc, đính vào hoá đơn mua, không vào hoá đơn M-Invoice:
  nhịp dọn PDF sau 60 ngày (minvoice_tep.don_dep_pdf) không được chạm tới.
- Một hoá đơn kéo hỏng đủ LOI_TOI_DA lần thì thôi, để không chặn tờ mới.

Phần THUẦN đứng trước, phần chạm hệ sau.
"""

import io
import json
import zipfile

TRUONG = "vgb_chu_ky_cqt"
TRUONG_LAN = "vgb_xml_lan_keo"
CK_CO = "Có chữ ký CQT"
CK_MTT = "Máy tính tiền, có mã CQT"
CK_KHONG_MA = "Không mã, không cần ký CQT"
CK_THIEU = "Thiếu chữ ký CQT"
CK_CHUA = "Chưa có XML"
# Ba trạng thái đủ chứng từ: máy không kéo thêm.
CK_DAT = (CK_CO, CK_MTT, CK_KHONG_MA)
# Thứ hạng để chọn XML tốt nhất khi một hoá đơn có nhiều tệp.
_HANG = {CK_CHUA: 0, CK_THIEU: 1, CK_KHONG_MA: 2, CK_MTT: 2, CK_CO: 3}
LOI_TOI_DA = 5
MOI_NHIP = 30
# v904 (site 18/12/2026): đường tải XML của M-Invoice trả HTTP 400 cho MỌI tờ (4.104 tờ hỏng đủ
# 5 lần, chưa tờ nào tải được), mỗi lần một dòng Error Log: 1.899 dòng/24 giờ. Nay một nhịp
# gặp DUNG_SAU_HONG lần tải hỏng liền mà chưa tờ nào tải được thì dừng nhịp, và lỗi tải chỉ
# ghi MỘT dòng giãn GIO_BAO_TAI_HONG giờ thay vì mỗi tờ một dòng.
DUNG_SAU_HONG = 3
# 12 giờ (không 24): dòng giãn phải luôn nằm trong cửa sổ 24 giờ màn Hôm nay đọc, để sự cố
# còn mở khi M-Invoice vẫn từ chối (Codex #869).
GIO_BAO_TAI_HONG = 12
TIEU_DE_TAI_HONG = "chu_ky_cqt: M-Invoice từ chối tải XML"
DUOI_MINV = "-MINV.xml"
TOI_DA_TEP = 8 * 1024 * 1024
KHOA = "vgb_chu_ky_cqt"
VAI_KEO = {"System Manager", "Accounts Manager", "Accounts User"}

TRUONG_MOI = {
	"Purchase Invoice": [
		{
			"fieldname": TRUONG,
			"label": "Chữ ký CQT",
			"fieldtype": "Data",
			"insert_after": "bill_date",
			"read_only": 1,
			"no_copy": 1,
			"allow_on_submit": 1,
			"in_standard_filter": 1,
			"description": "Máy đọc từ XML hoá đơn đã đính. Hoá đơn không mã (ký hiệu K) và máy tính tiền theo luật không có chữ ký CQT.",
		},
		{
			"fieldname": TRUONG_LAN,
			"label": "Số lần kéo XML hỏng",
			"fieldtype": "Int",
			"insert_after": TRUONG,
			"read_only": 1,
			"hidden": 1,
			"no_copy": 1,
			"allow_on_submit": 1,
		},
	],
}


# ================================================================== THUẦN

def _ten(tag):
	return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def ky_hieu_goc(kh):
	"""C26TAA từ 1C26TAA (mẫu số đứng đầu), viết hoa. THUẦN."""
	kh = str(kh or "").strip().upper()
	if len(kh) == 7 and kh[0].isdigit():
		kh = kh[1:]
	return kh


def doc_chu_ky(b):
	"""Đọc XML hoá đơn: các trường khớp của hoa_don_thu.doc_xml cộng mã CQT và
	chữ ký. Trả dict hoặc None nếu không phải hoá đơn. THUẦN.

	Thông tư 78: HDon/MCCQT là mã của cơ quan thuế; HDon/DSCKS/NBan và
	HDon/DSCKS/CQT chứa chữ ký số (thẻ Signature) của người bán và của CQT."""
	import xml.etree.ElementTree as ET

	from vagabond.hoa_don_thu import doc_xml

	x = doc_xml(b)
	if not x:
		return None
	goc = ET.fromstring(b)
	mccqt = ""
	ky = {"CQT": False, "NBan": False}
	for e in goc.iter():
		ten = _ten(e.tag)
		if ten == "MCCQT" and not mccqt:
			mccqt = (e.text or "").strip()
		elif ten == "DSCKS":
			for c in e:
				k = _ten(c.tag)
				if k in ky and any(_ten(s.tag) == "Signature" for s in c.iter()):
					ky[k] = True
	x.update({"mccqt": mccqt, "ky_cqt": ky["CQT"], "ky_nban": ky["NBan"]})
	return x


def trang_thai_xml(x):
	"""Trạng thái chữ ký của một XML đã đọc (doc_chu_ky). THUẦN."""
	if not x:
		return CK_CHUA
	kh = ky_hieu_goc(x.get("ky_hieu"))
	if kh.startswith("K"):
		return CK_KHONG_MA
	if kh.startswith("C") and kh[3:4] == "M":
		return CK_MTT if x.get("mccqt") else CK_THIEU
	return CK_CO if (x.get("mccqt") and x.get("ky_cqt")) else CK_THIEU


def tot_nhat(cac_tt):
	"""Trạng thái tốt nhất trong nhiều tệp của một hoá đơn. THUẦN."""
	tot = CK_CHUA
	for t in cac_tt or ():
		if _HANG.get(t, 0) > _HANG[tot]:
			tot = t
	return tot


def tot_hon(moi, cu):
	return _HANG.get(moi, 0) > _HANG.get(cu or CK_CHUA, 0)


def khop_hd(x, hd, mst_cong_ty):
	"""None khi XML đúng hoá đơn M-Invoice `hd` (mst_doi_tac, so_hd, ky_hieu) và
	người mua là công ty; sai thì câu lý do. THUẦN."""
	from vagabond.hoa_don_thu import khop_ky_hieu, mst_goc, nguoi_mua_sai, so_nguyen

	if not x:
		return "Tệp M-Invoice trả về không phải XML hoá đơn."
	if mst_goc(x.get("mst_ban")) != mst_goc(hd.get("mst_doi_tac")):
		return "XML ghi MST người bán khác hoá đơn M-Invoice."
	if so_nguyen(x.get("so")) != so_nguyen(hd.get("so_hd")):
		return "XML ghi số hoá đơn khác hoá đơn M-Invoice."
	if not khop_ky_hieu(x.get("ky_hieu"), hd.get("ky_hieu")):
		return "XML ghi ký hiệu khác hoá đơn M-Invoice."
	# Đường tải mới kiểm CHẶT hơn luồng email (Codex #705): XML không ghi MST
	# người mua, hay chưa khai MST công ty, thì chưa xác nhận được là của công ty.
	ct = {mst_goc(m) for m in mst_cong_ty or () if mst_goc(m)}
	if not ct:
		return "Chưa khai mã số thuế của công ty (Company, ô Tax ID) nên máy chưa xác nhận được người mua."
	if not mst_goc(x.get("mst_mua")):
		return "XML không ghi MST người mua; máy không đính, kế toán xem rồi đính tay nếu đúng."
	return nguoi_mua_sai(x.get("mst_mua"), mst_cong_ty)


def boc_xml(ruot):
	"""Byte XML từ phản hồi M-Invoice: XML trần, gói zip, hay JSON bọc base64. THUẦN."""
	import base64

	if not isinstance(ruot, (bytes, bytearray)) or not ruot:
		return None
	ruot = bytes(ruot)
	if ruot[:2] == b"PK":
		try:
			with zipfile.ZipFile(io.BytesIO(ruot)) as z:
				for i in z.infolist():
					if i.filename.lower().endswith(".xml") and i.file_size <= TOI_DA_TEP:
						return z.read(i.filename)
		except Exception:
			return None
		return None
	tran = ruot.lstrip(b"\xef\xbb\xbf \r\n\t")
	if tran[:1] == b"<":
		return ruot
	try:
		from vagabond.minvoice_tep import boc_b64_trong_json

		du = json.loads(ruot)
		v = boc_b64_trong_json(du) if isinstance(du, dict) else ""
		if v:
			giai = base64.b64decode(v)
			return boc_xml(giai) if giai[:1] != b"%" else None
	except Exception:
		return None
	return None


def ten_tep_minv(ten_xml, da_co):
	"""Tên tệp XML kéo từ M-Invoice: tên chuẩn XMLHD-..., trùng tên tệp đã có (XML
	thiếu chữ ký từ email) thì thêm đuôi -MINV, vẫn trùng thì -MINV2, -MINV3...
	Luôn ra một tên chưa có, để tệp mới chắc chắn được lưu (Codex #705). THUẦN."""
	da_co = set(da_co or ())
	if ten_xml not in da_co:
		return ten_xml
	ten, n = ten_xml[:-4] + DUOI_MINV, 1
	while ten in da_co:
		n += 1
		ten = ten_xml[:-4] + DUOI_MINV[:-4] + str(n) + ".xml"
	return ten


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402


def _frappe():
	import frappe

	return frappe


def _tep_xml(pi):
	"""Nội dung các XML hoá đơn đang đính trên một hoá đơn mua."""
	from vagabond.hoa_don_thu import TIEN_TO_XML

	frappe = _frappe()
	ra = []
	for f in frappe.get_all("File", filters={"attached_to_doctype": "Purchase Invoice", "attached_to_name": pi},
			fields=["name", "file_name"], limit_page_length=50):
		ten = str(f.get("file_name") or "")
		if not ten.lower().endswith(".xml"):
			continue
		try:
			ra.append((ten, frappe.get_doc("File", f["name"]).get_content()))
		except Exception:
			frappe.log_error(frappe.get_traceback(), "chu_ky_cqt: đọc tệp %s" % ten)
	ra.sort(key=lambda t: 0 if t[0].startswith(TIEN_TO_XML) else 1)
	return ra


def _ghi(pi, gia_tri):
	frappe = _frappe()
	frappe.db.set_value("Purchase Invoice", pi, gia_tri, update_modified=False)


def danh_gia(pi):
	"""Đọc mọi XML đang đính trên hoá đơn mua, ghi ô Chữ ký CQT. Trả trạng thái."""
	tt = tot_nhat(trang_thai_xml(doc_chu_ky(b)) for _, b in _tep_xml(pi))
	_ghi(pi, {TRUONG: tt})
	return tt


def _tai_xml(hid):
	"""Gọi M-Invoice lấy XML một hoá đơn. Trả (bytes, vết lỗi).

	Đường lấy từ bundle trang quản lý qlhd (static downloadXml, đo 10/12/2026):
	GET <entity>/<id>/download/invoice.xml, cùng họ với đường PDF trong
	minvoice_tep._tai_pdf_tho."""
	try:
		import requests
	except ImportError:
		return None, "Máy chủ thiếu thư viện requests"
	from vagabond.minvoice_dong_bo import _cai_dat

	cd = _cai_dat()
	duong = cd["base"] + "/erp/qlhd-api/invoices/%s/download/invoice.xml" % hid
	try:
		r = requests.get(duong, headers={"apiToken": cd["token"]}, timeout=40)
	except Exception as e:
		return None, "%s -> %s" % (duong, str(e)[:160])
	if r.status_code != 200:
		return None, "%s -> HTTP %s [%s]" % (duong, r.status_code, r.content[:160])
	b = boc_xml(r.content)
	if not b:
		return None, "%s -> 200 nhưng không phải XML (%s...)" % (duong, r.content[:80])
	return b, ""


def xu_ly(pi, mi):
	"""Một hoá đơn mua: đánh giá XML đang có; chưa đủ thì kéo XML từ M-Invoice,
	kiểm đúng hoá đơn rồi đính. Trả dict {tt, keo, vet, tai_hong}. Hỏng thì nâng số lần.

	tai_hong (v904): M-Invoice không trả được XML. Lỗi này KHÔNG ghi Error Log từng tờ;
	quet() gom thành một dòng giãn. Lỗi khác (sai hoá đơn, thiếu chữ ký) vẫn ghi từng tờ."""
	from vagabond.hoa_don_thu import DT_HD, _dinh, _mst_cong_ty, ten_xml

	frappe = _frappe()
	tt = danh_gia(pi)
	if tt in CK_DAT or not mi:
		return {"tt": tt, "keo": 0, "vet": "", "tai_hong": False}
	hd = frappe.db.get_value(DT_HD, mi, ["name", "ky_hieu", "so_hd", "mst_doi_tac"], as_dict=True)
	vet, tai_hong = "", False
	if not hd:
		vet = "Không có hoá đơn M-Invoice %s trong hệ." % mi
	else:
		b, vet = _tai_xml(mi)
		tai_hong = not b
		if b:
			x = doc_chu_ky(b)
			vet = khop_hd(x, hd, _mst_cong_ty()) or ""
			if not vet:
				moi = trang_thai_xml(x)
				if tot_hon(moi, tt):
					da_co = [t for t, _ in _tep_xml(pi)]
					_dinh(b, ten_tep_minv(ten_xml(hd.ky_hieu or x.get("ky_hieu"), hd.so_hd or x.get("so")), da_co),
						"Purchase Invoice", pi)
					# Trạng thái đọc lại từ TỆP ĐANG ĐÍNH, không lấy theo bản vừa tải:
					# tệp không lưu được thì ô không được báo đủ (Codex #705).
					tt = danh_gia(pi)
				if tt in CK_DAT:
					_ghi(pi, {TRUONG: tt, TRUONG_LAN: 0})
					return {"tt": tt, "keo": 1, "vet": "", "tai_hong": False}
				# Bản M-Invoice cũng thiếu chữ ký CQT (hay tải được mà không lưu được
				# tệp): vẫn tính một lần hỏng, để tờ này thôi chiếm chỗ của tờ mới sau
				# LOI_TOI_DA lượt (sổ mẫu lỗi loại 2).
				vet = ("Tải được XML từ M-Invoice nhưng chưa lưu được tệp vào hoá đơn mua; bấm lại sau." if moi in CK_DAT
					else "Bản XML trên M-Invoice cũng chưa có mã hoặc chữ ký CQT; xin nhà cung cấp bản XML đã có mã CQT.")
	lan = int(frappe.db.get_value("Purchase Invoice", pi, TRUONG_LAN) or 0) + 1
	_ghi(pi, {TRUONG: tt, TRUONG_LAN: lan})
	if not tai_hong:
		frappe.log_error(title="chu_ky_cqt: kéo XML %s (%s) lần %d" % (pi, mi, lan), message=vet)
	return {"tt": tt, "keo": 0, "vet": vet, "tai_hong": tai_hong}


def nen_dung(hong_lien, da_keo, nguong=DUNG_SAU_HONG):
	"""THUẦN: nhịp có nên dừng gọi M-Invoice chưa. Dừng khi đã hỏng tải `nguong` lần liền
	mà trong nhịp chưa tờ nào kéo được (đường tải đang hỏng chung, gọi tiếp chỉ thêm lỗi)."""
	return not da_keo and hong_lien >= nguong


def loi_bao_tai_hong(so_to, vi_du, dung_som):
	"""THUẦN: lời Error Log gom cho lỗi tải XML của một nhịp."""
	chu = ("M-Invoice không trả được XML cho %d hoá đơn mua trong nhịp này. Ví dụ: %s. "
		"Hoá đơn có XML gửi qua email vẫn được đính bình thường. Dòng này ghi tối đa một lần "
		"mỗi %d giờ." % (so_to, (vi_du or "")[:300], GIO_BAO_TAI_HONG))
	if dung_som:
		chu += " Nhịp dừng sau %d lần hỏng liền, nhịp sau thử lại." % DUNG_SAU_HONG
	return chu


def _co_truong():
	frappe = _frappe()
	try:
		return frappe.get_meta("Purchase Invoice").has_field(TRUONG)
	except Exception:
		return False


def ung_vien(gioi_han=MOI_NHIP, chi_ten=None):
	"""Hoá đơn mua có mã M-Invoice mà ô Chữ ký CQT chưa đủ và chưa hỏng đủ số lần,
	cộng tờ không nối M-Invoice chưa kiểm lần nào (chỉ đánh giá XML đang đính,
	Codex #705). Mới nhất trước; tờ hỏng đủ LOI_TOI_DA lần bị loại ngay trong câu
	đọc, tờ không nối M-Invoice kiểm một lần rồi thôi, nên không chặn tờ mới
	(sổ mẫu lỗi loại 2). XML đính tay về sau do hook File cập nhật."""
	frappe = _frappe()
	# chi_ten: ca bench truyền đúng danh sách tờ của ca, không đọc tờ thật (luật #592).
	loc_ten = " and name in %(chi_ten)s" if chi_ten else ""
	return frappe.db.sql(
		"""select name, custom_minvoice_id from `tabPurchase Invoice`
		where docstatus < 2{loc} and (
		  (ifnull(custom_minvoice_id, '') != ''
		    and ifnull(`{tt}`, '') not in %(dat)s
		    and ifnull(`{lan}`, 0) < %(toi_da)s)
		  or (ifnull(custom_minvoice_id, '') = '' and ifnull(`{tt}`, '') = ''))
		order by posting_date desc, name desc limit %(gioi_han)s""".format(tt=TRUONG, lan=TRUONG_LAN, loc=loc_ten),
		{"dat": list(CK_DAT), "toi_da": LOI_TOI_DA, "gioi_han": int(gioi_han), "chi_ten": list(chi_ten or ["-"])}, as_dict=True)


def quet():
	"""Nhịp 15 phút: kéo XML cho hoá đơn mua còn thiếu, ghi ô Chữ ký CQT."""
	frappe = _frappe()
	if not _co_truong():
		return 0
	r = frappe.db.sql("select get_lock(%s, 0)", (KHOA,))
	if not r or r[0][0] != 1:
		return 0
	n = 0
	try:
		try:
			from vagabond.minvoice_dong_bo import _cai_dat

			_cai_dat()
		except Exception:
			# Chưa có token M-Invoice: vẫn ghi trạng thái theo XML đã có.
			for d in ung_vien():
				danh_gia(d.name)
			frappe.db.commit()
			return 0
		hong_lien, hong, vi_du, dung_som = 0, 0, "", False
		for d in ung_vien():
			if nen_dung(hong_lien, n):
				dung_som = True
				break
			try:
				kq = xu_ly(d.name, d.custom_minvoice_id)
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="chu_ky_cqt: %s" % d.name, message=frappe.get_traceback())
				continue
			n += kq["keo"]
			if kq.get("tai_hong"):
				hong_lien, hong, vi_du = hong_lien + 1, hong + 1, vi_du or kq.get("vet") or ""
			else:
				hong_lien = 0
		if hong:
			from vagabond import loi_gian

			loi_gian.ghi(TIEU_DE_TAI_HONG, loi_bao_tai_hong(hong, vi_du, dung_som), gio=GIO_BAO_TAI_HONG, fr=frappe)
			frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	return n


def sau_dinh_email(pi):
	"""Gọi từ hoa_don_thu.khop sau khi đính XML email vào hoá đơn mua. Không bao giờ
	làm hỏng việc khớp: lỗi chỉ vào Error Log."""
	frappe = _frappe()
	if not pi or not _co_truong():
		return None
	try:
		return danh_gia(pi)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "chu_ky_cqt: đánh giá sau email %s" % pi)
		return None


def sau_dinh_tep(doc, method=None):
	"""Hook File.after_insert: XML vừa đính vào hoá đơn mua (tay, email hay máy) thì
	ghi lại ô Chữ ký CQT (Codex #705: XML đính tay không được phản ánh). Không bao
	giờ làm hỏng việc lưu tệp: lỗi chỉ vào Error Log."""
	try:
		if doc.get("attached_to_doctype") != "Purchase Invoice" or not doc.get("attached_to_name"):
			return
		if not str(doc.get("file_name") or "").lower().endswith(".xml"):
			return
	except Exception:
		return
	sau_dinh_email(doc.get("attached_to_name"))


@frappe.whitelist(methods=["POST"])
def tai_xml(ten):
	"""Nút "Tải XML từ M-Invoice" trên một hoá đơn mua (kế toán)."""
	if not (VAI_KEO & set(frappe.get_roles())):
		frappe.throw("Chỉ kế toán hoặc quản trị hệ thống tải XML hoá đơn từ M-Invoice.")
	if not _co_truong():
		frappe.throw("Site chưa có ô Chữ ký CQT trên hoá đơn mua. Nhờ quản trị chạy Migrate rồi bấm lại.")
	mi = frappe.db.get_value("Purchase Invoice", ten, "custom_minvoice_id")
	if mi is None and not frappe.db.exists("Purchase Invoice", ten):
		frappe.throw("Không có hoá đơn mua %s." % ten)
	if not mi:
		# Không nối M-Invoice: vẫn đọc XML đang đính (đính tay), chỉ không tải được.
		tt = danh_gia(ten)
		frappe.db.commit()
		return {"ok": 1 if tt in CK_DAT else 0, "tt": tt, "keo": 0,
			"loi": "" if tt in CK_DAT else "Hoá đơn mua %s không nối với hoá đơn M-Invoice nào, nên máy không tải được XML. Đính XML tay." % ten}
	r = frappe.db.sql("select get_lock(%s, 10)", (KHOA,))
	if not r or r[0][0] != 1:
		frappe.throw("Máy đang tải XML cho hoá đơn khác, bấm lại sau một phút.")
	try:
		kq = xu_ly(ten, mi)
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	return {"ok": 1 if not kq["vet"] else 0, "tt": kq["tt"], "keo": kq["keo"],
		"loi": ("Chưa tải được XML: " + kq["vet"][:300]) if kq["vet"] else ""}
