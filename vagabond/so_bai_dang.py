"""v1250 Số của từng bài đăng: lượt xem, tương tác, đơn web (anh Việt 30/12/2026: làm phần máy tự chạy được).

Mỗi sáng hệ thống đọc số các bài lên kênh trong 30 ngày rồi ghi vào chính dòng kênh của bài. Đơn web đếm
theo dấu trong link của bài (nguon_den.dau_cua), nên bài nào ra đơn thì thấy ngay ở bài đó. Bài đăng tay
ngoài app không có mã bài thì chỉ đếm được đơn, không có lượt xem. Số chỉ để xem, không đổi bản lưu của
bài và không ghi sổ gì.
"""

import statistics
from datetime import timedelta

import frappe
from frappe.utils import cint, now_datetime

from vagabond import kenh_meta as M

SO_NGAY = 30
KHOA = "vgb_so_bai_dang"
CHUA_BIET = -1  # kênh không cho số này: khác với 0 là có đọc mà chưa ai xem
DU_BAI = 5  # dưới số bài này thì chưa kết luận gì về một kênh
# Mỗi kênh một danh sách chỉ số lượt xem, thử lần lượt: Meta đổi tên chỉ số vài năm một lần.
CHI_SO_XEM = {"fb": ("post_media_view", "post_impressions"), "ig": ("views", "reach")}
TUONG_TAC_TH = ("likes", "replies", "reposts", "quotes", "shares")
DON_BO = ("Dang gui", "Da huy")


def doc_chi_so(tra):
	"""THUẦN: {tên chỉ số: số} từ trả lời insights của Meta (values[0].value hoặc total_value.value)."""
	ra = {}
	for d in (tra or {}).get("data") or []:
		v = (d.get("total_value") or {}).get("value")
		if v is None and d.get("values"):
			v = (d["values"][-1] or {}).get("value")
		if isinstance(v, dict):
			v = sum(x for x in v.values() if isinstance(x, (int, float)))
		if isinstance(v, (int, float)):
			ra[d.get("name")] = int(v)
	return ra


def tuong_tac_bai(kenh, tra):
	"""THUẦN: tổng tương tác từ chính bài (cảm xúc, bình luận, chia sẻ)."""
	if kenh == "ig":
		return cint(tra.get("like_count")) + cint(tra.get("comments_count"))
	tong = lambda o: cint(((tra.get(o) or {}).get("summary") or {}).get("total_count"))
	return tong("reactions") + tong("comments") + cint((tra.get("shares") or {}).get("count"))


def chu_so(so_xem, tuong_tac, so_don, tien_don, do_luc):
	"""THUẦN: dòng chữ số của bài trên màn, trống khi chưa đọc lần nào."""
	if not do_luc:
		return ""
	n = lambda x: "{:,}".format(int(x or 0)).replace(",", ".")
	ra = []
	if so_xem is not None and int(so_xem) >= 0:
		ra.append(n(so_xem) + " lượt xem")
	if tuong_tac is not None and int(tuong_tac) >= 0:
		ra.append(n(tuong_tac) + " tương tác")
	if int(so_don or 0):
		ra.append("%s đơn web, %s đ" % (n(so_don), n(tien_don)))
	return " · ".join(ra)


def kenh_manh(dong):
	"""THUẦN: (mã kênh nhiều lượt xem nhất, số bài, lượt xem ở giữa) khi mọi kênh đem so đều đủ bài; không
	thì None. Lấy số ở giữa chứ không lấy trung bình, kẻo một bài chạy quảng cáo kéo lệch cả kênh."""
	theo = {}
	for d in dong or []:
		if d.get("so_xem") is not None and int(d["so_xem"]) >= 0:
			theo.setdefault(d["k"], []).append(int(d["so_xem"]))
	if len(theo) < 2 or any(len(v) < DU_BAI for v in theo.values()):
		return None
	k = max(sorted(theo), key=lambda x: statistics.median(theo[x]))
	return k, len(theo[k]), int(statistics.median(theo[k]))


# ------------------------------------------------------------ chạm hệ


def _doc_so(kenh, tok, ma_bai, story):
	"""{so_xem, so_tuong_tac} của một bài. Lượt xem đọc hỏng vì chỉ số lạ thì vẫn giữ tương tác."""
	from vagabond import mxh

	loi = M.cau_loi(M.TEN[kenh], "đọc số của bài")
	if kenh == "th":
		s = doc_chi_so(M.goi(kenh, tok, ma_bai + "/insights", loi, {"metric": "views," + ",".join(TUONG_TAC_TH)}))
		return {"so_xem": s.get("views", CHUA_BIET), "so_tuong_tac": sum(s.get(x, 0) for x in TUONG_TAC_TH)}
	ra = {"so_xem": CHUA_BIET, "so_tuong_tac": CHUA_BIET}
	if not story:
		o = "like_count,comments_count" if kenh == "ig" else "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0),shares"
		ra["so_tuong_tac"] = tuong_tac_bai(kenh, M.goi(kenh, tok, ma_bai, loi, {"fields": o}))
	for ten in CHI_SO_XEM[kenh]:
		try:
			s = doc_chi_so(M.goi(kenh, tok, ma_bai + "/insights", loi, {"metric": ten}))
		except mxh.LoiDang as e:
			if e.ma != 100:  # 100: Meta không nhận tên chỉ số, thử tên sau
				raise
			continue
		if ten in s:
			ra["so_xem"] = s[ten]
			break
	return ra


def _don_theo_dau(cac_dau):
	"""{dấu: (số đơn, tiền bánh)} của đơn web còn hiệu lực."""
	if not cac_dau:
		return {}
	return {r[0]: (int(r[1]), int(r[2] or 0)) for r in frappe.db.sql(
		"select dau_bai, count(*), sum(tien_banh) from `tabVagabond Don Web` where dau_bai in %s and trang_thai not in %s group by dau_bai",
		(tuple(cac_dau), DON_BO))}


def _dong(bay_gio, chi=None):
	"""Các dòng kênh đã đăng trong 30 ngày. chi: ca bench chỉ đọc đúng bài của ca."""
	return frappe.db.sql("""select r.name, r.parent, r.ma_kenh k, r.ma_bai, r.do_luc, b.kieu, b.chu_de
		from `tabVagabond Bai Dang Kenh` r join `tabVagabond Bai Dang` b on b.name = r.parent
		where r.trang_thai = 'Đã đăng' and r.dang_luc >= %s""" + (" and b.name in %s" if chi is not None else "") + " order by r.dang_luc desc",
		(bay_gio - timedelta(days=SO_NGAY),) + ((tuple(chi) or ("",),) if chi is not None else ()), as_dict=True)


def doc_so(chi=None):
	"""Lịch mỗi sáng. Hai lượt chồng nhau thì lượt sau bỏ."""
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA)[0][0]:
		return {"bo": 1}
	try:
		return _doc_het(chi)
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA)


def _doc_het(chi=None):
	from vagabond import bai_dang, mxh, nguon_den

	bay_gio = now_datetime()
	dong = _dong(bay_gio, chi)
	dau = {d.name: nguon_den.dau_cua(d.k, d.parent) for d in dong}
	don = _don_theo_dau([x for x in dau.values() if x])
	nguon, hong, n = {}, {}, 0
	for d in dong:
		so = don.get(dau[d.name], (0, 0))
		ghi = {"so_don": so[0], "tien_don": so[1], "do_luc": bay_gio, "do_loi": ""}
		if not d.do_luc:  # chưa đo lần nào: ô số đang 0 sẵn, đọc hỏng mà để vậy thì thành "không ai xem"
			ghi.update({"so_xem": CHUA_BIET, "so_tuong_tac": CHUA_BIET})
		if d.k in M.KENH and d.ma_bai:
			o = (d.k, bai_dang.hieu_chu_de(d.chu_de))
			if o not in nguon and o not in hong:
				try:
					nguon[o] = M.nguon(*o)
				except mxh.LoiDang as e:
					hong[o] = e.chu
			if o in hong:
				ghi["do_loi"] = hong[o]
			elif nguon[o]:
				try:
					ghi.update(_doc_so(d.k, nguon[o]["tok"], d.ma_bai, d.kieu == bai_dang.KIEU_STORY))
				except mxh.LoiDang as e:
					ghi["do_loi"] = e.chu
					if M.thieu_quyen(e):
						hong[o] = e.chu  # cả kênh thiếu quyền, khỏi gọi từng bài
				except Exception:
					ghi["do_loi"] = "Hệ thống chưa đọc được số của bài này."
					frappe.log_error(title="Bài đăng: đọc số của bài", message=frappe.get_traceback())
		else:
			ghi.update({"so_xem": CHUA_BIET, "so_tuong_tac": CHUA_BIET})
		# Đọc hỏng thì giữ số lần trước, chỉ ghi lý do. Không đẩy mốc sửa, không đổi bản lưu của bài.
		frappe.db.set_value("Vagabond Bai Dang Kenh", d.name, ghi, update_modified=False)
		frappe.db.commit()
		n += 1
	return {"dong": n, "loi": sorted(set(hong.values()))}


def doc_so_nen():
	frappe.enqueue("vagabond.so_bai_dang.doc_so", queue="long", timeout=1200, job_id="vgb-so-bai-dang", deduplicate=True)


def dong_da_do(hieu="vagabond"):
	"""Dòng kênh đã có số trong 30 ngày của một thương hiệu, cho đề xuất tuần."""
	from vagabond import bai_dang

	ds = frappe.db.sql("""select r.ma_kenh k, r.so_xem, r.so_don, b.chu_de from `tabVagabond Bai Dang Kenh` r join `tabVagabond Bai Dang` b on b.name = r.parent
		where r.trang_thai = 'Đã đăng' and r.do_luc is not null and b.kieu != %s and r.dang_luc >= %s""",
		(bai_dang.KIEU_STORY, now_datetime() - timedelta(days=SO_NGAY)), as_dict=True)
	return [d for d in ds if bai_dang.hieu_chu_de(d.chu_de) == hieu]
