# -*- coding: utf-8 -*-
"""v811 (#774 mục 7.2, 7.3): Trợ lý trả lời khách học giọng văn từ Sales thật.

- Câu mẫu: Sales bấm "Lưu làm câu mẫu" trên tin đã gửi; máy rút câu Sales từ các hội thoại cũ
  (đa dạng theo loại chat, không chỉ đơn chốt được, anh Việt 14/12); câu Sales sửa từ bản trợ lý
  tự thành câu mẫu chờ duyệt. Chỉ câu ĐÃ DUYỆT mới vào tư liệu của trợ lý. Người duyệt: quản lý
  Sales hoặc Giám đốc (anh Việt 14/12: một người duyệt là đủ).
- Đánh giá nhanh câu trợ lý: Tốt, Chưa tốt kèm lý do.
- Báo cáo 14 ngày: tỉ lệ Sales gửi nguyên văn, sửa, bỏ theo chủ đề; chủ đề đạt thì đề xuất mở tự gửi,
  người duyệt bấm mở (ô "Chủ đề tự gửi thêm").

Mọi chữ lưu đều qua tro_ly_tu_lieu_thuan.che (che số điện thoại, số tài khoản, email). Dữ liệu chỉ
nằm trên site, không vào repo.
"""

import json

import frappe
from frappe.utils import add_days, cint, now_datetime

from vagabond import chat_rieng
from vagabond import form_qc_ten as FQ
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import tro_ly_tu_lieu_thuan as T

from vagabond.bo_loc_luu import dieu_kien, tri_sach

DT = "Vagabond Cau Mau Tro Ly"
TRANG_THAI = ("Chờ duyệt", "Đã duyệt", "Bỏ")
DAI_TOI_THIEU, DAI_TOI_DA = 20, 500
LY_DO_CHUA_TOT = ("Sai giá", "Giọng cứng", "Thiếu ý", "Dài quá", "Sai món", "Khác")
TRAN_RUT = 200
MOI_HOI_THOAI = 2
NGAY_BAO_CAO = 14
SO_NGAY = (7, 30, 0)


def kiem_ban_ghi(d):
	"""validate của Vagabond Cau Mau Tro Ly: che chữ ở mọi đường ghi; chỉ vai duyệt mới làm câu
	thành Đã duyệt hay sửa câu đã duyệt (Codex #778: Sales không tự duyệt qua Desk, API)."""
	d.cau = T.che(d.cau or "").strip()
	d.cau_khach = T.che(d.cau_khach or "")[:300]
	cu = None if d.is_new() else d.get_doc_before_save()
	if T.can_quyen_duyet(cu is None, cu.trang_thai if cu else None, cu.cau if cu else None, d.trang_thai, d.cau) \
			and not hop_thu._co(hop_thu.VAI_CAI):
		frappe.throw("Chỉ quản lý Sales hoặc Giám đốc được duyệt câu mẫu.", frappe.PermissionError)


def _kiem_duyet():
	if not hop_thu._co(hop_thu.VAI_CAI):
		frappe.throw("Chỉ quản lý Sales hoặc Giám đốc được duyệt câu mẫu và mở chủ đề tự gửi.", frappe.PermissionError)


def _khach_truoc(tin):
	"""Câu khách ngay trước tin Sales (cùng hội thoại), đã che. Trợ lý đọc câu này nên bỏ qua phiếu form quảng cáo."""
	r = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": tin.hoi_thoai, "chieu": "Vào", "luc": ["<=", tin.luc]},
		fields=["noi_dung", "ma_tin"], or_filters=FQ.LOC_KHONG_PHIEU, order_by="luc desc", limit_page_length=1)
	r = FQ.bo_phieu(r)
	return T.che(r[0].noi_dung)[:300] if r else ""


def _chu_de_cua(tin):
	if tin.get("chu_de"):
		return tin.chu_de
	loai = frappe.db.get_value(hop_thu.DT_HT, tin.hoi_thoai, "loai_chat")
	return t.chu_de_tu_loai(loai) or "khac"


def _tao(tin, cau, nguon):
	if not hop_thu.tro_ly_doc(tin.hoi_thoai):
		return None  # câu mẫu ai cũng đọc được, không lấy từ chat riêng; chat Sonneto là giọng của thương hiệu khác
	cau = T.che(cau).strip()
	if not (DAI_TOI_THIEU <= len(cau) <= DAI_TOI_DA):
		return None
	if frappe.db.exists(DT, {"tin": tin.name}) or frappe.db.exists(DT, {"cau": cau}):
		return None
	d = frappe.get_doc({"doctype": DT, "chu_de": _chu_de_cua(tin), "cau": cau, "cau_khach": _khach_truoc(tin),
		"nguon": nguon, "trang_thai": "Chờ duyệt", "hoi_thoai": tin.hoi_thoai, "tin": tin.name})
	d.insert(ignore_permissions=True)
	return d.name


@frappe.whitelist(methods=["POST"])
def luu_cau_mau(tin=None):
	"""Nút "Lưu làm câu mẫu" trên tin tiệm đã gửi khách: thành câu mẫu chờ duyệt."""
	hop_thu._kiem()
	chat_rieng.kiem_tin(tin)
	x = frappe.db.get_value(hop_thu.DT_TIN, str(tin or ""), ["name", "hoi_thoai", "chieu", "noi_dung", "luc", "trang_thai",
		"chu_de"], as_dict=True)
	if not x or x.chieu != "Ra" or x.trang_thai != "Đã gửi":
		frappe.throw("Chỉ lưu được tin tiệm đã gửi khách.")
	if chat_rieng.chu_cua(x.hoi_thoai) is not None:
		frappe.throw("Tin ở chat riêng không lưu làm câu mẫu được vì câu mẫu ai cũng xem được.")
	if not hop_thu.tro_ly_doc(x.hoi_thoai):
		frappe.throw("Tin ở chat Sonneto không lưu làm câu mẫu vì câu mẫu dùng cho khách The Vagabond.")
	ten = _tao(x, x.noi_dung, "Sales gửi")
	if not ten:
		frappe.throw("Câu này đã có trong câu mẫu, hoặc quá ngắn hay quá dài (từ %d tới %d ký tự)." % (DAI_TOI_THIEU, DAI_TOI_DA))
	frappe.db.commit()
	return {"ok": 1, "ten": ten}


@frappe.whitelist(methods=["POST"])
def danh_gia(tin=None, muc=None, ly_do=None):
	"""Đánh giá nhanh câu trợ lý soạn: muc 'tot' | 'chua_tot' (kèm lý do)."""
	hop_thu._kiem()
	chat_rieng.kiem_tin(tin)
	x = frappe.db.get_value(hop_thu.DT_TIN, str(tin or ""), ["name", "chu_de"], as_dict=True)
	if not x or not x.chu_de:
		frappe.throw("Chỉ đánh giá được câu trợ lý soạn.")
	if muc not in ("tot", "chua_tot"):
		frappe.throw("Chọn Tốt hoặc Chưa tốt.")
	ly = str(ly_do or "") if muc == "chua_tot" else ""
	if ly and ly not in LY_DO_CHUA_TOT:
		frappe.throw("Lý do không hợp lệ.")
	frappe.db.set_value(hop_thu.DT_TIN, x.name, "danh_gia", (muc + (":" + ly if ly else ""))[:60], update_modified=False)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist()
def ds_cau_mau(trang_thai=None, chu_de=None, tim=None, so_ngay=None):
	"""Màn Câu mẫu trợ lý: danh sách theo trạng thái, chủ đề, khoảng ngày, ô tìm; chip có đếm."""
	hop_thu._kiem()
	from vagabond import dem_nhom

	tt = dieu_kien(tri_sach(trang_thai, TRANG_THAI) or "Chờ duyệt")
	nd = cint(so_ngay) if cint(so_ngay) in SO_NGAY else 0
	moc = {"modified": [">=", add_days(now_datetime(), -nd)]} if nd else {}
	loc = dict(moc, trang_thai=tt)
	if chu_de:
		loc["chu_de"] = dieu_kien(chu_de)
	if tim:
		loc["cau"] = ["like", "%%%s%%" % str(tim)[:60]]
	dem_tt = dem_nhom.dem_theo(DT, "trang_thai", dict(moc))
	dem_cd = dem_nhom.dem_theo(DT, "chu_de", dict(moc, trang_thai=tt))
	ds = frappe.get_all(DT, filters=loc, fields=["name", "chu_de", "cau", "cau_khach", "khi_nao", "nguon", "trang_thai", "duyet_boi",
		"modified"], order_by="modified desc", limit_page_length=100)
	for x in ds:
		x["modified"] = str(x.modified)
		x["ten_chu_de"] = t.TEN_CHU_DE.get(x.chu_de, x.chu_de or "Chung")
	return {"ds": ds, "dem": {k: dem_tt.get(k, 0) for k in TRANG_THAI},
		"chu_de": [{"ma": k, "ten": t.TEN_CHU_DE.get(k, k or "Chung"), "so": v} for k, v in sorted(dem_cd.items(), key=lambda x: -x[1])],
		"duoc_duyet": 1 if hop_thu._co(hop_thu.VAI_CAI) else 0}


@frappe.whitelist(methods=["POST"])
def duyet_cau_mau(ten=None, trang_thai=None, cau=None):
	"""Duyệt, bỏ hoặc sửa chữ câu mẫu (quản lý Sales, Giám đốc)."""
	_kiem_duyet()
	if trang_thai not in TRANG_THAI:
		frappe.throw("Trạng thái không hợp lệ.")
	d = frappe.get_doc(DT, str(ten or ""))
	if cau is not None:
		c = T.ngoac_vuong(T.che(cau).strip())
		thap = T.DAI_TU_THEM[0] if d.nguon == T.NGUON_TU_THEM else DAI_TOI_THIEU
		if not (thap <= len(c) <= DAI_TOI_DA):
			frappe.throw("Câu mẫu từ %d tới %d ký tự." % (thap, DAI_TOI_DA))
		d.cau = c
	d.trang_thai = trang_thai
	d.duyet_boi = frappe.session.user
	d.duyet_luc = now_datetime()
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def them_cau_mau(chu=None, khi_nao=None):
	"""Nút Thêm câu mẫu: dán nhiều câu, mỗi dòng một câu. Quản lý Sales, Giám đốc thêm là dùng ngay; Sales thêm thì chờ duyệt."""
	hop_thu._kiem()
	cau, loi = T.tach_cau_them(T.che(chu))
	if loi:
		frappe.throw("Mỗi câu từ %d tới %d ký tự, chưa lưu câu nào. Xem lại: %s" % (T.DAI_TU_THEM + (frappe.utils.escape_html(loi[0][:80]),)))
	if not cau:
		frappe.throw("Chưa có câu nào. Mỗi dòng ghi một câu.")
	duyet = hop_thu._co(hop_thu.VAI_CAI)
	them = [x for x in cau if _them_mot(x, "", khi_nao, duyet)]
	frappe.db.commit()
	return {"ok": 1, "them": len(them), "da_co": len(cau) - len(them), "duyet": 1 if duyet else 0}


def _them_mot(cau, chu_de, khi_nao, duyet):
	"""Ghi một câu tự thêm. None: câu y hệt đang dùng hay đang chờ. Câu từng bị bỏ thì được thêm lại."""
	if frappe.db.exists(DT, {"cau": cau, "nguon": T.NGUON_TU_THEM, "trang_thai": ["!=", "Bỏ"]}):
		return None
	d = frappe.get_doc({"doctype": DT, "chu_de": chu_de or "", "khi_nao": T.ngoac_vuong(T.che(khi_nao or "").strip())[:120], "cau": cau,
		"nguon": T.NGUON_TU_THEM, "trang_thai": "Đã duyệt" if duyet else "Chờ duyệt"})
	if duyet:
		d.duyet_boi, d.duyet_luc = frappe.session.user, now_datetime()
	return d.insert(ignore_permissions=True).name


# ---------------------------------------------------------------- rút câu mẫu từ hội thoại cũ
@frappe.whitelist(methods=["POST"])
def rut_cau_mau(so=None):
	"""Nút "Rút câu mẫu từ hội thoại cũ": xếp việc nền, không chờ."""
	_kiem_duyet()
	so = max(1, min(cint(so) or TRAN_RUT, TRAN_RUT))
	frappe.enqueue("vagabond.tro_ly_hoc.rut", queue="long", so=so, job_id="tro_ly_rut_cau_mau", deduplicate=True,
		enqueue_after_commit=True)
	return {"ok": 1, "da_xep": 1}


def rut(so=TRAN_RUT):
	"""Việc nền: rút câu Sales từ tối đa `so` hội thoại cũ, chọn ĐỀU theo loại chat (Khiếu nại, Hỏi
	mua, Chốt đơn, Hỏi thông tin, Khác) để không chỉ học đơn chốt được. Mỗi hội thoại tối đa
	MOI_HOI_THOAI câu. Câu thành câu mẫu chờ duyệt. Trả số câu đã tạo."""
	from vagabond import goi_y_sales_thuan as G

	theo = {}
	for loai in G.LOAI_CHAT + ("",):
		theo[loai] = frappe.get_all(hop_thu.DT_HT, filters={"loai_chat": loai or ["is", "not set"], "kenh": ["not in", (chat_rieng.RIENG,) + hop_thu.SO.KENH]}, pluck="name",
			order_by="tin_cuoi_luc desc", limit_page_length=so)
	chon, i = [], 0
	while len(chon) < so and any(i < len(v) for v in theo.values()):
		for v in theo.values():
			if i < len(v) and len(chon) < so:
				chon.append(v[i])
		i += 1
	tao = 0
	for ht in chon:
		ds = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "trang_thai": "Đã gửi",
			"nguon": ["in", ["Sales", "Trang hoặc Pancake"]], "loai": "Chữ"},
			fields=["name", "hoi_thoai", "noi_dung", "luc", "chu_de"], order_by="luc desc", limit_page_length=20)
		n = 0
		for x in ds:
			if n >= MOI_HOI_THOAI:
				break
			if _tao(x, x.noi_dung, "Rút từ hội thoại"):
				n += 1
				tao += 1
		frappe.db.commit()
	return tao


def gom_cau_sua():
	"""Lịch mỗi ngày: câu trợ lý mà Sales sửa rồi gửi thành câu mẫu chờ duyệt (bản của Sales)."""
	if frappe.flags.get("vagabond_kiem_that"):
		return 0
	tao = 0
	for x in frappe.get_all(hop_thu.DT_TIN, filters={"ban_tro_ly": ["is", "set"], "trang_thai": "Đã gửi",
			"nhac_lai": ["is", "not set"], "modified": [">=", add_days(now_datetime(), -2)]},
			fields=["name", "hoi_thoai", "noi_dung", "luc", "chu_de", "ban_tro_ly"], limit_page_length=500):
		if not T.giong_nhau(x.ban_tro_ly, x.noi_dung) and _tao(x, x.noi_dung, "Sales sửa"):
			tao += 1
	frappe.db.commit()
	return tao


# ---------------------------------------------------------------- báo cáo, mở chủ đề
def _dong_bao_cao(ngay=NGAY_BAO_CAO):
	ra = []
	for x in frappe.get_all(hop_thu.DT_TIN, filters={"chu_de": ["is", "set"], "luc": [">=", add_days(now_datetime(), -ngay)],
			"trang_thai": ["in", ["Đã gửi", "Đã bỏ"]], "nguon": ["in", ["Trợ lý", "Sales"]]},
			fields=["chu_de", "trang_thai", "ban_tro_ly", "noi_dung", "nguoi"], limit_page_length=5000):
		ket = T.ket_cau(x.trang_thai, x.nguoi, x.ban_tro_ly, x.noi_dung)
		if ket:
			ra.append({"chu_de": x.chu_de, "ket": ket})
	return ra


@frappe.whitelist()
def bao_cao():
	"""Màn Cài đặt trợ lý, mục Học từ Sales: 14 ngày gần nhất theo chủ đề, chủ đề đề xuất mở."""
	hop_thu._kiem()
	c = hop_thu.cd()
	bc = T.bao_cao_tuan(_dong_bao_cao())
	da_mo = t.doc_chu_de_them(c.get("chu_de_tu_gui_them"))
	return {"ngay": NGAY_BAO_CAO, "dong": [dict(o, ma=k, ten=t.TEN_CHU_DE.get(k, k)) for k, o in sorted(bc.items())],
		"de_xuat": [{"ma": k, "ten": t.TEN_CHU_DE[k]} for k in T.de_xuat_mo(bc, da_mo)],
		"da_mo": [{"ma": k, "ten": t.TEN_CHU_DE[k]} for k in da_mo],
		"mo_duoc": [{"ma": k, "ten": t.TEN_CHU_DE[k]} for k in t.CHU_DE_MO_DUOC],
		"duoc_duyet": 1 if hop_thu._co(hop_thu.VAI_CAI) else 0}


@frappe.whitelist(methods=["POST"])
def dat_chu_de_tu_gui(chu_de=None, mo=None):
	"""Mở hoặc đóng tự gửi một chủ đề mới ở chế độ Duyệt tin quan trọng (quản lý Sales, Giám đốc)."""
	_kiem_duyet()
	if chu_de not in t.CHU_DE_MO_DUOC:
		frappe.throw("Chủ đề này không mở tự gửi được.")
	c = hop_thu.cd()
	ds = t.doc_chu_de_them(c.get("chu_de_tu_gui_them"))
	if cint(mo) and chu_de not in ds:
		ds.append(chu_de)
	if not cint(mo):
		ds = [x for x in ds if x != chu_de]
	frappe.db.set_single_value(hop_thu.DT_CD, "chu_de_tu_gui_them", json.dumps(ds))
	frappe.db.commit()
	return {"ok": 1, "da_mo": ds}
