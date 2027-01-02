# -*- coding: utf-8 -*-
"""v1311 Kho story trong màn Bài đăng mạng xã hội (anh Việt chọn 31/12/2026).

Vì sao có tệp này
-----------------
Story mất sau 24 giờ, hình đẹp đăng một lần rồi nằm trong OneDrive không ai nhớ.
Anh Việt 30/12: "Hay làm 1 kho ảnh story nhỉ. Sau này xào lại cũng được." Đề xuất
de-xuat-kho-story-30-12-2026.md, làm bốn phần, KHÔNG thêm màn mới:

  - story đã lên kênh nằm lại ở Bản thảo, chủ đề Story, thẻ Đã đăng;
  - mỗi story ghi món trong hình và hạn dùng lại (hình in ngày, ưu đãi thì có hạn);
  - Dùng lại tạo một bản nháp MỚI có hình riêng, vẫn phải duyệt; bấm hai lần chỉ ra một bản;
  - Đăng tay để gắn sticker: hệ thống không tự đăng, tới giờ nhắn Marketing kèm link cần gắn.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau. Bài lưu qua bai_dang._luu.
"""

from datetime import datetime

DT_MON = "Vagabond Bai Dang Mon"
HAN_CHUA = "Chưa kiểm"
HAN_TOI = "Dùng tới ngày"
HAN_QUANH = "Dùng quanh năm"
HAN = (HAN_CHUA, HAN_TOI, HAN_QUANH)
TOI_DA_MON = 20
TRAN_LINK = 500

# ------------------------------------------------------------ phần thuần


def _ngay(s):
	try:
		return datetime.strptime(str(s or "")[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
	except ValueError:
		return ""


def tinh_han(kieu, ngay, hom_nay):
	"""THUẦN: hạn dùng lại của một story tính tới hom_nay (YYYY-MM-DD). "k" là khoá lọc:
	chua (chưa kiểm), con (còn dùng được, kể cả đúng ngày cuối), het (đã qua ngày cuối)."""
	n = _ngay(ngay)
	if kieu == HAN_QUANH:
		return {"kieu": HAN_QUANH, "ngay": "", "k": "con", "chu": "Dùng quanh năm"}
	if kieu == HAN_TOI and n:
		het = n < str(hom_nay)[:10]
		return {"kieu": HAN_TOI, "ngay": n, "k": "het" if het else "con",
			"chu": ("Hết hạn %s/%s/%s" if het else "Dùng tới %s/%s/%s") % (n[8:10], n[5:7], n[:4])}
	return {"kieu": HAN_CHUA, "ngay": "", "k": "chua", "chu": "Chưa kiểm hạn"}


def chuan_han(kieu, ngay):
	"""THUẦN: (kiểu, ngày) để ghi; None là không hợp lệ."""
	if kieu not in HAN:
		return None
	if kieu != HAN_TOI:
		return kieu, None
	n = _ngay(ngay)
	return (kieu, n) if n else None


def nhac_han(han, ngay_dang):
	"""THUẦN: câu nhắc khi ngày đăng nằm sau hạn dùng lại; không vượt thì None. Chỉ nhắc, không chặn."""
	n = (han or {}).get("ngay")
	if not n or str(ngay_dang)[:10] <= n:
		return None
	return {"muc": "nhac", "chu": "Hình này chỉ dùng tới %s/%s/%s" % (n[8:10], n[5:7], n[:4]),
		"goi_y": "Hình có thể ghi ngày hoặc ưu đãi đã hết. Xem lại chữ trên hình, hoặc đổi hạn dùng.", "nut": ["han", "Đổi hạn"]}


def goc_cua(ma, nguon):
	"""THUẦN: mã bài gốc của một họ story dùng lại."""
	return nguon or ma


def gom_ho(dong):
	"""THUẦN: các lần đăng của cùng một hình gom về MỘT dòng: bản đăng gần nhất, kèm số lần
	đăng. dong: [{"name", "nguon", "luc"}], trả mới nhất trước."""
	ho = {}
	for d in dong or []:
		ho.setdefault(goc_cua(d["name"], d.get("nguon")), []).append(d)
	ra = []
	for ds in ho.values():
		moi = max(ds, key=lambda d: (str(d.get("luc") or ""), d["name"]))
		ra.append(dict(moi, so_lan=len(ds)))
	return sorted(ra, key=lambda d: (str(d.get("luc") or ""), d["name"]), reverse=True)


def dang_tay(doc):
	"""THUẦN: story này người soạn chọn đăng tay. Bài thường không có lựa chọn này."""
	return doc.get("kieu") == "Story" and bool(int(doc.get("dang_tay") or 0))


# ------------------------------------------------------------ chạm hệ

import frappe


def _bd():
	from vagabond import bai_dang
	return bai_dang


def _mon_theo_ma(ds_ma):
	"""{mã: {"ma", "ten", "anh", "ngung"}} đủ cả món đã ngừng bán, vì hình cũ vẫn mang món đó."""
	ma = sorted({x for x in ds_ma or [] if x})
	if not ma:
		return {}
	from vagabond import chon_mon
	anh = chon_mon.anh_theo_ma(ma)
	return {d.name: {"ma": d.name, "ten": d.item_name or d.name, "anh": anh.get(d.name) or "", "ngung": int(d.disabled or 0)}
		for d in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "item_name", "disabled"], limit_page_length=0)}


def ma_mon(doc):
	return [r.mon for r in doc.get("mon") or [] if r.mon]


def _ho_da_dang(goc):
	"""Các lần đã lên kênh của một họ story: [{"name", "luc"}], mới nhất trước."""
	bd = _bd()
	return frappe.db.sql("""select b.name, max(coalesce(k.dang_luc, b.duyet_luc)) as luc
		from `tab%s` b join `tab%s` k on k.parent = b.name and k.parenttype = %%s and k.trang_thai = %%s
		where b.name = %%s or b.nguon_story = %%s group by b.name order by luc desc""" % (bd.DT, bd.DT_KENH),
		(bd.DT, bd.K_XONG, goc, goc), as_dict=True)


def phan_bai(doc, hom_nay):
	"""Phần kho story của một bài cho màn soạn. Bài thường không có phần này."""
	bd = _bd()
	if (doc.kieu or bd.KIEU_BAI) != bd.KIEU_STORY:
		return {}
	ma = ma_mon(doc)
	theo = _mon_theo_ma(ma)
	da_len = any(r.trang_thai == bd.K_XONG for r in doc.get("kenh") or [])
	ra = {"mon": [theo.get(x) or {"ma": x, "ten": x, "anh": "", "ngung": 0} for x in ma],
		"khong_mon": int(doc.get("khong_gan_mon") or 0), "han": tinh_han(doc.get("han_kieu"), doc.get("han_ngay"), hom_nay),
		"dang_tay": int(dang_tay(doc)), "link_gan": doc.get("link_gan") or "", "dung_lai_duoc": int(da_len)}
	if doc.get("nguon_story"):
		truoc = [d for d in _ho_da_dang(doc.nguon_story) if d.name != doc.name]
		ra["lan_truoc"] = {"so": len(truoc), "ma": truoc[0].name if truoc else doc.nguon_story, "luc": str(truoc[0].luc or "")[:16] if truoc else ""}
	return ra


def link_mon(ds_ma):
	"""Link trang của món đầu tiên có trang trên web, để dán vào sticker Link. Đọc TRƯỚC khi
	khoá bài vì danh sách món web có lúc phải đọc qua mạng. Không có thì rỗng, người soạn tự dán."""
	if not ds_ma:
		return ""
	try:
		from vagabond import google_merchant as gm
		ds = gm.mon_dua_google()
		for ma in ds_ma:
			m = gm.tim(ds, ma)
			if m:
				return gm.duong_cua(m)[:TRAN_LINK]
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kho_story: đọc link trang món")
	return ""


def _mon_chon_duoc(ds_ma):
	"""Chỉ nhận mã có trong bộ chọn món (cùng điều kiện với chon_mon.nguon)."""
	from vagabond.chon_mon import NHOM_AN
	co = set(frappe.get_all("Item", filters={"name": ["in", list(ds_ma)], "disabled": 0, "is_sales_item": 1,
		"item_group": ["not in", NHOM_AN]}, pluck="name", limit_page_length=0))
	return [x for x in ds_ma if x in co]


@frappe.whitelist()
def ghi(ma=None, them=None, bo=None, khong_mon=None, han_kieu=None, han_ngay=None):
	"""Ghi món trong hình, hạn dùng lại. Sửa được cả khi story đã đăng (story cũ chưa khai).
	Là dấu để tìm lại, không đổi nội dung nên không tăng số lần lưu (như gắn sao). Món thêm
	và bớt từng mã, để hai người cùng khai không xoá món của nhau."""
	bd = _bd()
	bd._kiem_soan()
	them = [str(x) for x in (frappe.parse_json(them) if isinstance(them, str) else them) or [] if x]
	link = ""
	if them:
		thieu = [x for x in them if x not in _mon_chon_duoc(them)]
		if thieu:
			frappe.throw("Món %s không có trong danh mục đang bán. Chọn lại món." % ", ".join(thieu))
		o = frappe.db.get_value(bd.DT, ma, ["dang_tay", "link_gan"], as_dict=True) if ma else None
		if o and int(o.dang_tay or 0) and not o.link_gan:
			link = link_mon(them)
	doc = bd._doc_khoa(ma)
	if doc.kieu != bd.KIEU_STORY:
		frappe.throw("Món và hạn dùng lại chỉ ghi cho Story.")
	if doc.trang_thai == bd.TT_HUY:
		frappe.throw("Bài đã huỷ nên không ghi được.")
	co = ma_mon(doc)
	if bo:
		doc.set("mon", [r for r in doc.get("mon") or [] if r.mon != bo])
	for x in them:
		if x not in co:
			co.append(x)
			doc.append("mon", {"mon": x})
	if len(doc.get("mon") or []) > TOI_DA_MON:
		frappe.throw("Một story tối đa %d món." % TOI_DA_MON)
	if khong_mon is not None:
		doc.khong_gan_mon = 1 if int(khong_mon or 0) else 0
		if doc.khong_gan_mon:
			doc.set("mon", [])
	if doc.get("mon"):
		doc.khong_gan_mon = 0
	if han_kieu is not None:
		han = chuan_han(han_kieu, han_ngay)
		if han is None:
			frappe.throw("Chọn ngày cuối còn dùng được hình này.")
		doc.han_kieu, doc.han_ngay = han
	if link and doc.trang_thai in bd.TT_SUA_DUOC and not doc.get("link_gan"):
		doc.link_gan = link
	bd._luu(doc)
	return bd._cho_man(doc)


def _chep_hinh(goc, ma_moi):
	"""Chép hình sang bài mới thành bản ghi File RIÊNG, để bỏ hình ở bài này không mất hình
	bài kia. Trả các dòng ảnh cho bài mới."""
	bd = _bd()
	ra = []
	for a in sorted(goc.get("anh") or [], key=lambda x: x.idx):
		ten = frappe.db.get_value("File", {"file_url": a.file_url, "attached_to_doctype": bd.DT, "attached_to_name": goc.name}, "name") \
			or frappe.db.get_value("File", {"file_url": a.file_url}, "name")
		nd = None
		if ten:
			f0 = frappe.get_doc("File", ten)
			try:
				nd = f0.get_content()
			except Exception:
				nd = None
		if not nd:
			frappe.throw("Hình của story này không còn trên máy chủ. Bấm Bản thảo mới rồi tải hình lên lại.")
		f = frappe.get_doc({"doctype": "File", "file_name": f0.file_name, "content": nd, "is_private": 0,
			"attached_to_doctype": bd.DT, "attached_to_name": ma_moi})
		f.insert(ignore_permissions=True)
		ra.append({"file_url": f.file_url, "rong": a.rong, "cao": a.cao, "khung": a.khung, "ma_bam": f.content_hash or a.ma_bam})
	return ra


@frappe.whitelist()
def dung_lai(ma=None):
	"""Tạo bản nháp mới từ một story đã lên kênh. Chép hình, tên, món, hạn, chủ đề, thẻ, kênh,
	lựa chọn đăng tay và link; KHÔNG chép giờ hẹn, người duyệt, trạng thái kênh, sao. Khoá bài
	GỐC trước rồi mới tìm bản nháp đang mở của cùng hình: bấm hai lần hay hai người cùng bấm
	đều về một bản nháp."""
	bd = _bd()
	bd._kiem_soan()
	goc = goc_cua(ma, frappe.db.get_value(bd.DT, ma, "nguon_story") if ma else None)
	if goc != ma and frappe.db.exists(bd.DT, goc):
		bd._doc_khoa(goc)
	doc = bd._doc_khoa(ma)
	if doc.kieu != bd.KIEU_STORY or not any(r.trang_thai == bd.K_XONG for r in doc.get("kenh") or []):
		frappe.throw("Chỉ dùng lại được Story đã lên ít nhất một kênh.")
	dang_mo = frappe.db.sql("select name from `tab%s` where nguon_story = %%s and trang_thai in %%s order by creation desc limit 1 for update" % bd.DT,
		(goc, bd.TT_SUA_DUOC))
	if dang_mo:
		return dict(bd._cho_man(frappe.get_doc(bd.DT, dang_mo[0][0], for_update=True)), da_co=1)
	moi = frappe.get_doc({"doctype": bd.DT, "trang_thai": bd.TT_NHAP, "kieu": bd.KIEU_STORY, "ban_luu": 1,
		"tieu_de": doc.tieu_de, "tieu_de_tay": 1 if doc.tieu_de else 0, "kenh_chon": doc.kenh_chon,
		"chu_de": doc.chu_de if doc.chu_de and frappe.db.exists(bd.DT_CHU_DE, doc.chu_de) else None, "the_bai": doc.the_bai,
		"khong_gan_mon": doc.khong_gan_mon, "han_kieu": doc.han_kieu, "han_ngay": doc.han_ngay,
		"dang_tay": doc.dang_tay, "link_gan": doc.link_gan, "nguon_story": goc,
		"mon": [{"mon": x} for x in ma_mon(doc)]})
	moi.flags.vgb_bai_dang = True
	moi.insert(ignore_permissions=True)
	hinh = _chep_hinh(doc, moi.name)
	moi = frappe.get_doc(bd.DT, moi.name)
	for x in hinh:
		moi.append("anh", x)
	bd._luu(moi)
	return bd._cho_man(moi)


def ds_da_dang(hom_nay, chi=None):
	"""Mọi story đã lên ít nhất một kênh, mỗi hình một dòng, mới nhất trước. Đọc đủ, không
	LIMIT, vì chip lọc ghi số đếm. chi: danh sách mã bài được đọc (ca bench cách ly)."""
	bd = _bd()
	dk, gt = "", [bd.DT, bd.K_XONG, bd.KIEU_STORY]
	if chi is not None:
		dk = " and b.name in %s"
		gt.append(tuple(chi) or ("",))
	dong = frappe.db.sql("""select b.name, b.nguon_story as nguon, b.tieu_de, b.kenh_chon, b.thuong_hieu, b.han_kieu, b.han_ngay,
		b.khong_gan_mon, max(coalesce(k.dang_luc, b.duyet_luc)) as luc, group_concat(k.ma_kenh) as kenh_len,
		(select a.file_url from `tab%s` a where a.parent = b.name and a.parenttype = '%s' order by a.idx limit 1) as anh
		from `tab%s` b join `tab%s` k on k.parent = b.name and k.parenttype = %%s and k.trang_thai = %%s
		where b.kieu = %%s%s group by b.name""" % (bd.DT_ANH, bd.DT, bd.DT, bd.DT_KENH, dk), tuple(gt), as_dict=True)
	ho = gom_ho(dong)
	mon_bai = {}
	if ho:
		for r in frappe.db.sql("select parent, mon from `tab%s` where parenttype = %%s and parent in %%s order by idx" % DT_MON,
				(bd.DT, tuple(d["name"] for d in ho)), as_dict=True):
			mon_bai.setdefault(r.parent, []).append(r.mon)
	theo = _mon_theo_ma([x for ds in mon_bai.values() for x in ds])
	return [{"name": d["name"], "tieu_de": d.get("tieu_de") or "Story chưa đặt tên", "anh": d.get("anh") or "", "luc": str(d.get("luc") or "")[:16],
		"so_lan": d["so_lan"], "kenh": [{"k": k} for k in bd.THU_TU_KENH if k in str(d.get("kenh_len") or "").split(",")],
		"hieu": bd.chuan_hieu(d.get("thuong_hieu")), "han": tinh_han(d.get("han_kieu"), d.get("han_ngay"), hom_nay),
		"khong_mon": int(d.get("khong_gan_mon") or 0), "mon": [theo[x] for x in mon_bai.get(d["name"], []) if x in theo]} for d in ho]
