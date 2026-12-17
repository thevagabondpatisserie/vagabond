"""v889 ca TÍCH HỢP cho sổ Thiết bị và bảo trì bản ảnh tem, bộ phận Nhân sự (PR #846).

Hỏi điều bản giả không trả lời được: ô Bộ phận dùng (Link Department) có nhận bộ phận Nhân sự
thật không, tin máy hỏng có đi đúng nhóm theo bộ phận, tủ còn hàng có dòng chuyển hàng, còn bảo
hành có dòng gọi hãng, hỏng ba lần ra Hay hỏng; bản vá v889 gọi thật nang() trên máy của ca có
chữ cũ; đọc tem gọi thật doc_tem với ảnh public của ca (AI thay bằng câu trả lời giả, không gọi
ra ngoài). Bộ phận, điểm, ảnh, máy đều GIẢ; mọi thứ lùi về điểm lưu (nen.py).
"""

import io
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_tri_838 import DIEM, bo_phan_ca


@ca("v889 thật: máy gắn bộ phận Nhân sự, tin hỏng theo nhóm bộ phận kèm chuyển hàng và bảo hành, ba lần hỏng là Hay hỏng; mã bộ phận lạ bị chặn; máy thật giữ nguyên")
def _may_bo_phan():
	from vagabond import bao_tri as bt

	may_that = sorted(frappe.get_all(bt.DT_MAY, pluck="name", limit_page_length=0))
	tin = []

	def ghi_tin(loai, chu_de, tieu, dong, link=None, khoa=None, nguon=None, ma_tin=None, **k):
		tin.append((ma_tin, list(dong)))

	bp = bo_phan_ca()
	with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None), \
			patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", side_effect=ghi_tin):
		a = bt.luu_may(du_lieu={"ten_may": "Tủ đông kiểm 889", "loai": "Tủ đông", "diem": "KIEM838", "bo_phan_dung": bp["bep"],
			"hang": "Hãng giả", "model": "MG-889", "so_seri": "SR-GIA-889", "bao_hanh_toi": add_days(nowdate(), 30),
			"anh_tem": "/files/kiem889-tem.jpg"})
		la("máy lưu bộ phận Nhân sự, nhóm tin Bếp, nhóm máy tủ", (a["bo_phan_dung"], a["nhom_tin"], a["nhom"], a["ten_bo_phan"]),
			(bp["bep"], "Bếp", "Tủ lạnh, tủ đông", frappe.db.get_value("Department", bp["bep"], "department_name")))
		la("chi tiết có bước vệ sinh, còn bảo hành", (bool(bt.chi_tiet(a["name"]).get("buoc")), bt.chi_tiet(a["name"]).get("con_bao_hanh")), (True, True))
		m = bt.luu_may(du_lieu={"ten_may": "Máy đánh trứng kiểm 889", "loai": "Máy đánh trứng giả 889", "nhom": "Máy bếp", "diem": "KIEM838",
			"bo_phan_dung": bp["quay"]})
		la("loại mới Kho gõ kèm nhóm", (m["loai"], m["nhom"], m["nhom_tin"]), ("Máy đánh trứng giả 889", "Máy bếp", "Bán hàng"))
		dung("loại mới hiện lại trong nhóm ở lần chọn sau", "Máy đánh trứng giả 889" in
			[l for n in bt.cai_dat()["nhom"] if n["ten"] == "Máy bếp" for l in n["loai"]])
		loi = ""
		try:
			bt.luu_may(du_lieu={"ten_may": "Máy sai bộ phận", "loai": "Tủ đông", "diem": "KIEM838", "bo_phan_dung": "Cửa hàng"})
		except frappe.ValidationError as e:
			loi = str(e)
		dung("chữ cũ Cửa hàng không lưu được", "bộ phận" in loi)

		bt.ghi(a["name"], "Báo hỏng", {"loi": ["Không lạnh"], "con_hang": bt.CON_HANG})
		la("tin tới Kho và nhóm Bếp", sorted(x[0] for x in tin), ["bep_bao_tri", "kho_bao_tri"])
		dong = tin[0][1]
		dung("có dòng chuyển hàng", any("chuyển hàng sang tủ khác" in x for x in dong))
		dung("có dòng còn bảo hành kèm số seri", any("Còn bảo hành" in x and "SR-GIA-889" in x for x in dong))
		la("nhật ký ghi cần chuyển hàng", frappe.db.get_value(bt.DT_GHI, {"thiet_bi": a["name"], "loai_ghi": "Báo hỏng"}, "can_chuyen_hang"), 1)
		bt.ghi(a["name"], "Đã sửa", {"so_tien": 0})
		# Ca bấm liền tay: bỏ chặn bấm hai lần trong 2 phút để có ba lần hỏng thật.
		with patch.object(bt, "_ghi_trung", return_value=None):
			for _i in range(2):
				bt.ghi(a["name"], "Báo hỏng", {"loi": ["Không lạnh"]})
				bt.ghi(a["name"], "Đã sửa", {"so_tien": 0})
		d = bt.chi_tiet(a["name"])
		la("ba lần hỏng trong 90 ngày là Hay hỏng", (d["lan_hong_90"], d["hay_hong"]), (3, 1))
		ten = [a["name"], m["name"]]
	la("máy thật giữ nguyên", sorted(x for x in frappe.get_all(bt.DT_MAY, pluck="name", limit_page_length=0) if x not in ten), may_that)


@ca("v889 thật: bản vá nang() chép chữ cũ sang bo_phan_cu, chọn Department trùng đúng một tên, chạy lại không đổi; máy thật không bị đụng")
def _ban_va_889():
	from vagabond import bao_tri as bt
	from vagabond.patches import v889_bao_tri_bo_phan as vb

	that = {r.name: (r.bo_phan_dung, r.bo_phan_cu) for r in frappe.get_all(bt.DT_MAY, fields=["name", "bo_phan_dung", "bo_phan_cu"],
		limit_page_length=0)}
	tag = uuid.uuid4().hex[:6].upper()
	ten = []
	for i, cu in enumerate(("Cửa hàng", "Bếp", "Kho")):
		d = frappe.get_doc({"doctype": bt.DT_MAY, "ten_may": "Máy cũ kiểm 889 %d" % i, "loai": "Tủ đông", "diem": "KIEM838",
			"chu_ky_ngay": 30})
		d.name = "KIEM889-%s-%d" % (tag, i)
		d.db_insert()
		frappe.db.sql("update `tab%s` set bo_phan_dung=%%s where name=%%s" % bt.DT_MAY, (cu, d.name))
		ten.append(d.name)
	ds = [{"ma": "KHO-GIA-889", "ten": "Kho"}]
	with patch("vagabond.bo_phan_chung.ds_bo_phan", return_value=ds):
		la("nâng 3 máy của ca", vb.nang(ten_may=ten), 3)
		la("chạy lại không đổi", vb.nang(ten_may=ten), 0)
		la("danh sách rỗng không đụng gì", vb.nang(ten_may=[]), 0)
	sau = [tuple(frappe.db.get_value(bt.DT_MAY, n, ["bo_phan_dung", "bo_phan_cu"])) for n in ten]
	la("chữ cũ sang bo_phan_cu; Kho trùng một Department, còn lại để trống", sau,
		[(None, "Cửa hàng"), (None, "Bếp"), ("KHO-GIA-889", "Kho")])
	with patch.object(vb, "nang", side_effect=RuntimeError("giả lỗi")):
		la("execute() hỏng không chặn lượt cập nhật", vb.execute(), 0)
	la("máy thật giữ nguyên", {r.name: (r.bo_phan_dung, r.bo_phan_cu) for r in frappe.get_all(bt.DT_MAY,
		filters={"name": ["not in", ten]}, fields=["name", "bo_phan_dung", "bo_phan_cu"], limit_page_length=0)}, that)


def _jpg():
	from PIL import Image
	b = io.BytesIO()
	Image.new("RGB", (60, 40), (250, 250, 250)).save(b, "JPEG")
	return b.getvalue()


@ca("v889 thật: doc_tem đọc ảnh public của ca, gọi mô hình đọc ảnh chung, lọc câu trả lời; ảnh không có trên máy chủ bị chặn")
def _doc_tem():
	from vagabond import bao_tri as bt
	from vagabond import mo_hinh_ai

	f = frappe.get_doc({"doctype": "File", "file_name": "kiem889-tem-%s.jpg" % uuid.uuid4().hex[:6], "is_private": 0, "content": _jpg()})
	f.insert(ignore_permissions=True)
	nen._DA_TAO.append(("File", f.name))
	goi = []

	class _R:
		status_code = 200

		def json(self):
			return {"content": [{"type": "text", "text": json.dumps({"hang": "Hãng tem giả", "model": "MG-T", "so_seri": "<x>SR-1",
				"bao_hanh_toi": "2099-01-01"})}]}

	def gia_goi(req, khoa, mo_hinh, than, cho, viec=None):
		goi.append((mo_hinh, viec, cho))
		return _R(), mo_hinh

	with patch.object(mo_hinh_ai, "goi", side_effect=gia_goi), patch("vagabond.doc_so_cong_thuc._khoa", return_value="khoa-gia"), \
			patch.object(bt, "_luot_tem", return_value=True), patch.object(bt, "_kiem_sua", return_value=None):
		r = bt.doc_tem(f.file_url)
		la("ô đọc được, bảo hành quá xa bị bỏ, chữ lạ bị bỏ", r, {"hang": "Hãng tem giả", "model": "MG-T", "so_seri": "xSR-1"})
		la("gọi mô hình đọc ảnh chung, đúng tên việc", goi, [(mo_hinh_ai.MO_HINH_DOC_ANH, bt.VIEC_AI_TEM, 45)])
		loi = ""
		try:
			bt.doc_tem("/files/kiem889-khong-co-%s.jpg" % uuid.uuid4().hex[:6])
		except frappe.ValidationError as e:
			loi = str(e)
		dung("ảnh không có trên máy chủ bị chặn", "Không thấy ảnh tem" in loi)
		la("không gọi AI lần hai", len(goi), 1)
