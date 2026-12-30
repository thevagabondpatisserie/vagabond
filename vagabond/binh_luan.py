"""v1250 Bình luận Facebook, Instagram, Threads về app: hệ thống đọc, soạn sẵn, trả lời (anh Việt 30/12/2026).

Trước đây bình luận của khách không vào đâu trong ERP, ai mở kênh mới thấy. Nay 15 phút đọc một lần, AI soạn
sẵn câu theo dữ liệu đang có trên web, hiện trong Madeleine (Chat tư vấn khách). Giám đốc bật Tự gửi cho
kênh nào thì câu có dữ liệu chắc của kênh đó tự lên, câu còn lại vẫn chờ người.

Luật Codex rà 30/12/2026: bình luận có bản ghi và đường gửi riêng, KHÔNG đi qua hop_thu_khach, nên trả lời
công khai không bao giờ làm một tin nhắn riêng đang chờ thành đã trả lời. Mỗi mã bình luận một bản ghi. Gửi
thì đọc lại kênh trước, khoá dòng, ghi Đang gửi rồi mới gọi; mất mạng lúc gửi thì đọc lại trên kênh, không
tự gửi lần hai.
"""

import json

import frappe
from frappe.utils import add_to_date, cint, now_datetime

from vagabond import binh_luan_thuan as T
from vagabond import kenh_meta as M
from vagabond.bo_loc_luu import khop_loc, tri, tri_sach

DT = "Vagabond Binh Luan"
CAI_DAT = "Vagabond Settings"
O_TT = "binh_luan_tt"
O_MUC = "binh_luan_muc"
KHOA_QUET = "vgb_binh_luan"
SO_NGAY = 30  # đọc bình luận dưới các bài trong 30 ngày
NGAY_TH = 7  # Threads không cho biết số bình luận nên lượt nhanh chỉ mở bài trong 7 ngày
TRANG_MAN = 30
SOAN_MOI_LUOT = 10
GUI_MOI_LUOT = 15
PHUT_BAO = 30  # chờ máy hay người trực đáp trước rồi mới nhắc
KHOANG = {"3_ngay": 3, "7_ngay": 7, "30_ngay": 30}

VAI = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Marketing", "Giám đốc", "AP Giám đốc")
VAI_MUC = ("System Manager", "Giám đốc", "AP Giám đốc")
VAI_BAO = ("Marketing", "Sales Manager")

TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": O_TT, "fieldtype": "Long Text", "insert_after": "mkt_de_xuat_tuan", "read_only": 1, "hidden": 1,
			"label": "Lượt đọc bình luận mạng xã hội cuối (hệ thống ghi)"},
		{"fieldname": O_MUC, "fieldtype": "Long Text", "insert_after": O_TT, "read_only": 1, "hidden": 1,
			"label": "Mức trả lời bình luận từng kênh (đổi ở màn Bình luận)"},
	],
}

COT = ["name", "trang_thai", "loai", "kenh", "ma", "goc", "ma_bai", "chu_bai", "ten", "noi_dung", "luc", "link", "link_bai", "nhap", "nhap_boi", "giu_vi",
	"tra_loi", "tra_loi_luc", "ma_tra_loi", "nguoi_gui", "gui_luc", "loi"]
XOA = {"ten": "", "noi_dung": "", "nhap": ""}


def _kiem():
	if not set(frappe.get_roles()) & set(VAI):
		frappe.throw("Bạn chưa có quyền xem bình luận mạng xã hội.", frappe.PermissionError)


def _doc_o(o):
	"""Đọc thẳng bảng, không qua bộ nhớ đệm: vừa tắt Tự gửi thì lượt đang chạy phải thấy ngay."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (CAI_DAT, o))
	try:
		d = json.loads((r and r[0][0]) or "{}")
	except ValueError:
		d = {}
	return d if isinstance(d, dict) else {}


def _ghi_o(o, d):
	frappe.db.set_single_value(CAI_DAT, o, json.dumps(d, ensure_ascii=False), update_modified=False)


def muc_kenh(kenh):
	d = _doc_o(O_MUC).get(kenh) or {}
	return d if d.get("muc") in T.MUC else {"muc": T.SOAN}


def _chu(dt):
	return str(dt)[:19] if dt else ""


def _loi(kenh, viec):
	return M.cau_loi(M.TEN[kenh], viec)


# ---------------------------------------------------------------- đọc kênh


def _bai(kenh, tk, bay_gio):
	"""Bài của tiệm trong 30 ngày: [{ma, chu, link, luc, so}]. so: số bình luận kênh báo, None khi kênh không báo."""
	han = str(add_to_date(bay_gio, days=-SO_NGAY))[:19]
	duong, o, luc, chu, link = {
		"fb": ("%s/published_posts" % tk["id"], "id,message,permalink_url,created_time,comments.summary(total_count).filter(stream).limit(0)", "created_time", "message", "permalink_url"),
		"ig": ("%s/media" % tk["id"], "id,caption,permalink,timestamp,comments_count", "timestamp", "caption", "permalink"),
		"th": ("me/threads", "id,text,permalink,timestamp", "timestamp", "text", "permalink")}[kenh]
	ds = M.het_trang(kenh, tk["tok"], duong, _loi(kenh, "đọc bài đăng"), {"fields": o}, dung=lambda d: (T.gio_vn(d.get(luc)) or "9") < han)
	so = {"fb": lambda d: ((d.get("comments") or {}).get("summary") or {}).get("total_count"), "ig": lambda d: d.get("comments_count"), "th": lambda d: None}[kenh]
	return [{"ma": str(d["id"]), "chu": T.sach(d.get(chu)), "link": T._https(d.get(link)), "luc": T.gio_vn(d.get(luc)) or "", "so": so(d)} for d in ds]


def _doc_bl(kenh, tk, bai):
	"""Mọi bình luận dưới một bài, cả câu đáp, về dạng chung."""
	loi, tok = _loi(kenh, "đọc bình luận"), tk["tok"]
	if kenh == "fb":
		return [T.tu_fb(d, tk["id"]) for d in M.het_trang(kenh, tok, bai["ma"] + "/comments", loi,
			{"filter": "stream", "order": "chronological", "fields": "id,message,created_time,from{id,name},parent{id},permalink_url"})]
	if kenh == "th":
		return T.tu_th(M.het_trang(kenh, tok, bai["ma"] + "/conversation", loi,
			{"fields": "id,text,username,permalink,timestamp,replied_to,is_reply_owned_by_me", "reverse": "false"}), bai["ma"])
	o, ra = "id,text,timestamp,username,from{id,username}", []
	for d in M.het_trang(kenh, tok, bai["ma"] + "/comments", loi, {"fields": "%s,replies.limit(50){%s}" % (o, o)}):
		ra.append(T.tu_ig(d, tk["ten"], link=bai["link"]))
		con = d.get("replies") or {}
		dap = M.het_trang(kenh, tok, "%s/replies" % d["id"], loi, {"fields": o}) if (con.get("paging") or {}).get("next") else con.get("data") or []
		ra += [T.tu_ig(x, tk["ten"], goc=d["id"], link=bai["link"]) for x in dap]
	return ra


def _ghi_bai(kenh, bai, ds, luc_doc):
	"""Ghi bình luận dưới một bài vừa đọc đủ. Trả số dòng đổi."""
	cu = {r.ma: r for r in frappe.db.sql("select name, ma, trang_thai, noi_dung, ten, tra_loi, ma_tra_loi, nhap, nhap_boi, gui_luc, doc_luc from `tab%s` where kenh=%%s and ma_bai=%%s for update" % DT,
		(kenh, bai["ma"]), as_dict=True)}
	# Câu gửi từ app thì biết chắc đáp ai, khỏi đoán theo nhánh.
	cua_app = {r.ma_tra_loi: r.ma for r in cu.values() if r.ma_tra_loi}
	for d in ds:
		if d["toi"] and d["ma"] in cua_app:
			d["dap"] = cua_app[d["ma"]]
	dap, thay, n = T.xep_tra_loi(ds), set(), 0
	for d in ds:
		if d["toi"] or not d["luc"]:
			continue
		thay.add(d["ma"])
		r, tl = cu.get(d["ma"]), dap.get(d["ma"])
		xong = {"trang_thai": T.XONG, "tra_loi": tl["chu"], "tra_loi_luc": tl["luc"], "ma_tra_loi": tl["ma"], "nhap": "", "loi": ""} if tl else {}
		if not r:
			doc = frappe.new_doc(DT)
			doc.update(dict({"khoa": "%s:%s" % (kenh, d["ma"]), "kenh": kenh, "ma": d["ma"], "goc": d["goc"], "ma_bai": bai["ma"], "chu_bai": bai["chu"][:3000], "link_bai": bai["link"],
				"ten": d["ten"], "noi_dung": d["chu"], "luc": d["luc"], "link": d["link"], "loai": T.phan_loai(d["chu"]), "trang_thai": T.trang_thai_moi(d), "doc_luc": luc_doc}, **xong))
			doc.flags.vgb_binh_luan = True
			doc.insert(ignore_permissions=True)
			n += 1
			continue
		doi = {}
		if r.trang_thai == T.GO:
			doi.update({"trang_thai": T.XONG if r.tra_loi else T.trang_thai_moi(d), "ten": d["ten"], "noi_dung": d["chu"]})
		elif (r.noi_dung or "") != d["chu"]:
			doi.update({"noi_dung": d["chu"], "loai": T.phan_loai(d["chu"])})
			if r.nhap_boi in (T.MAY, T.MAY_NGUOI, T.HONG):
				doi.update({"nhap": "", "nhap_boi": "", "giu_vi": ""})  # câu máy viết cho lời cũ không còn đúng
		if xong and r.trang_thai in (T.CHUA, T.DANG, T.KHONG, T.GO):
			doi.update(xong)
		elif r.trang_thai == T.DANG and r.gui_luc and _chu(r.gui_luc) < _chu(add_to_date(luc_doc, minutes=-T.PHUT_KET)):
			# Đọc lại kênh mà vẫn không thấy câu đã gửi: trả về cho người bấm gửi, hệ thống không tự gửi lần hai.
			doi.update({"trang_thai": T.CHUA, "nhap": r.tra_loi or "", "nhap_boi": T.MAY_NGUOI, "tra_loi": "", "loi": "Lần gửi trước mất kết nối và câu chưa lên kênh. Đọc lại rồi bấm Gửi."})
		if doi or _chu(r.doc_luc) < _chu(add_to_date(luc_doc, hours=-6)):
			frappe.db.set_value(DT, r.name, dict(doi, doc_luc=luc_doc), update_modified=bool(doi))
			n += int(bool(doi))
	for ma, r in cu.items():
		if ma not in thay and r.trang_thai != T.GO and _chu(r.doc_luc) < _chu(add_to_date(luc_doc, hours=-20)):
			frappe.db.set_value(DT, r.name, dict(XOA, trang_thai=T.GO))  # khách xoá hay ẩn: không giữ lời của khách nữa
			n += 1
	return n


def _quet_kenh(kenh, dem, du, bay_gio, chi=None):
	"""Một kênh. dem: {mã bài: số bình luận lần đọc trước}. Trả ({mã bài: số}, câu báo). Lỗi thì ném LoiDang."""
	tk = M.nguon(kenh)
	if not tk:
		return {}, "Chưa nối %s." % M.TEN[kenh]
	from vagabond import mxh

	hong = ""
	dang = set(frappe.get_all(DT, filters=dict(_loc_ca(chi), kenh=kenh, trang_thai=T.DANG), pluck="ma_bai", limit_page_length=0))
	# Khách xoá bình luận cuối thì kênh báo 0: lượt đầy đủ vẫn đọc lại bài còn dòng chưa gỡ, kẻo giữ mãi lời khách đã xoá.
	con = set(frappe.get_all(DT, filters=dict(_loc_ca(chi), kenh=kenh, trang_thai=["!=", T.GO]), pluck="ma_bai", limit_page_length=0)) if du else set()
	moi, gan = {}, str(add_to_date(bay_gio, days=-NGAY_TH))[:19]
	for b in _bai(kenh, tk, bay_gio):
		can = du or b["ma"] in dang or (b["luc"] >= gan if b["so"] is None else dem.get(b["ma"]) != b["so"])
		if can and (b["so"] is None or b["so"] or dem.get(b["ma"]) or b["ma"] in con):
			luc = now_datetime()
			try:
				_ghi_bai(kenh, b, _doc_bl(kenh, tk, b), luc)
				frappe.db.commit()
			except mxh.LoiDang as e:
				if M.thieu_quyen(e) or e.ma in mxh.LOI_NHIP:
					raise
				frappe.db.rollback()
				hong = e.chu  # một bài hỏng không giữ chân các bài khác; giữ số cũ để lượt sau đọc lại
				if b["ma"] in dem:
					moi[b["ma"]] = dem[b["ma"]]
				continue
		if b["so"] is not None:
			moi[b["ma"]] = b["so"]
	return moi, hong


# ---------------------------------------------------------------- lượt quét


def quet_nen():
	frappe.enqueue("vagabond.binh_luan.quet", queue="long", timeout=1200, job_id="vgb-binh-luan", deduplicate=True)


def quet():
	if not frappe.db.get_value("DocType", DT, "name"):
		return {"bo": 1}
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo": 1}
	try:
		return _quet()
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


def _quet():
	from vagabond import mxh

	bay_gio = now_datetime()
	tt = _doc_o(O_TT)
	du = tt.get("day_du") != str(bay_gio)[:10]
	dem, loi, chay = tt.get("dem") or {}, {}, []
	for k in M.KENH:
		if muc_kenh(k)["muc"] == T.TAT:
			dem.pop(k, None)
			continue
		try:
			dem[k], cau = _quet_kenh(k, dem.get(k) or {}, du, bay_gio)
			chay.append(k)
			if cau:
				loi[k] = cau
		except mxh.LoiDang as e:
			frappe.db.rollback()
			loi[k] = e.chu
		except Exception:
			frappe.db.rollback()
			loi[k] = "%s: hệ thống chưa đọc được bình luận, quản trị hệ thống xem nhật ký lỗi." % M.TEN[k]
			frappe.log_error(title="Bình luận mạng xã hội: đọc %s" % M.TEN[k], message=frappe.get_traceback())
	tt.update({"luc": _chu(bay_gio), "loi": loi, "dem": dem})
	if du and chay:
		tt["day_du"] = str(bay_gio)[:10]
	_ghi_o(O_TT, tt)
	frappe.db.commit()
	if du:
		_don(bay_gio)
	return {"kenh": chay, "loi": loi, "soan": _soan_san(bay_gio), "gui": _tu_gui(bay_gio), "bao": _bao(bay_gio)}


def _loc_ca(chi):
	return {} if chi is None else {"name": ["in", chi or ["__khong__"]]}


def _don(bay_gio, chi=None):
	"""Quá 90 ngày thì bỏ tên và lời của khách, chỉ còn số đếm."""
	for ten in frappe.get_all(DT, filters=dict(_loc_ca(chi), luc=["<", add_to_date(bay_gio, days=-T.NGAY_GIU)]), or_filters={o: ["!=", ""] for o in XOA}, pluck="name", limit_page_length=0):
		frappe.db.set_value(DT, ten, XOA, update_modified=False)
	frappe.db.commit()


# ---------------------------------------------------------------- soạn


def tu_lieu():
	"""(chữ tư liệu, [(tên món, giá)]) cho AI: tiệm, giờ mở cửa, cách đặt, bánh đang bán, bánh của mùa có mô tả, bảo
	quản, dị ứng. Mọi dòng lấy từ dữ liệu đang chạy trên web, không có danh sách viết tay."""
	from vagabond import in_san_web as W, kiem_banh, llms_web, mua_vu, noi_dung_web

	ton, mua = kiem_banh.co_the_ban_hom_nay(), mua_vu.hang_theo_mua() or {}
	chu = [llms_web.llms_txt(noi_dung_web.cong_khai(), ton, mua, now_datetime(), duong_mon=W._duong_mon)]
	mon = [(c.get("k"), s.get("p")) for c in W.danh_muc(ton).get("cakes") or [] for s in c.get("sizes") or [] if s.get("p")]
	if mua.get("co"):
		if mua.get("den_ngay"):
			chu.append("Bánh của mùa nhận đặt tới hết %s/%s/%s." % (mua["den_ngay"][8:10], mua["den_ngay"][5:7], mua["den_ngay"][:4]))
		for g in W.nhom_mua(mua):
			d = ["### " + str(g.get("ten") or "")]
			for s in g.get("sizes") or []:
				if s.get("gia"):
					mon += [(g.get("ten"), s["gia"]), (s.get("ten"), s["gia"])]
					d.append("%s: %s" % (s.get("nhan") or s.get("ten") or g.get("ten"), W.tien_vn(s["gia"])))
			for o, nhan in (("mo_ta", ""), ("ruot", "Gồm: "), ("tang", "Thành phần: "), ("di_ung", "Dị ứng: "), ("bao_quan", "Bảo quản: ")):
				v = g.get(o)
				v = "; ".join(str(x.get("ten") if isinstance(x, dict) else x) for x in v) if isinstance(v, list) else str(v or "")
				if v.strip():
					d.append(nhan + W.cat_chu(v, 900))
			chu.append("\n".join(d))
	return "\n\n".join(chu), mon


def _soan(d, viec="tra_loi_binh_luan", tl=None):
	"""(câu, do ai, vì sao phải để người đọc)."""
	from vagabond import hop_thu_tro_ly
	from vagabond.lib import cfg

	chu_tl, mon = tl or tu_lieu()
	chu, chac = T.doc_cau(hop_thu_tro_ly._goi(cfg(), T.LUAT_TRA_BINH_LUAN, T.de_bai(M.TEN[d["kenh"]], d["noi_dung"], d.get("chu_bai"), chu_tl), viec=viec))
	if not chu:
		raise ValueError("AI trả câu trống")
	giu = T.vi_sao_giu(chu, chu_tl, d["noi_dung"], mon, d.get("chu_bai") or "") or ("" if chac else "Dữ liệu trên web chưa đủ để trả lời chắc")
	return chu, (T.MAY_NGUOI if giu else T.MAY), giu


def _kenh_bat():
	return [k for k in M.KENH if muc_kenh(k)["muc"] != T.TAT]


def _soan_san(bay_gio, chi=None):
	"""Soạn sẵn cho bình luận mới. Hỏng thì ghi lại để không gọi lại mỗi 15 phút; người bấm Soạn lại."""
	from vagabond.hop_thu_tro_ly import AiTamDung

	ds = frappe.get_all(DT, filters=dict(_loc_ca(chi), trang_thai=T.CHUA, kenh=["in", _kenh_bat() or ["-"]], luc=[">=", add_to_date(bay_gio, days=-T.NGAY_SOAN)], nhap_boi=["is", "not set"]),
		fields=COT, order_by="luc asc", limit_page_length=SOAN_MOI_LUOT)
	tl, n = tu_lieu() if ds else None, 0
	for d in ds:
		try:
			chu, boi, giu = _soan(d, tl=tl)
		except AiTamDung:
			break  # chạm trần chi: để nguyên, lượt sau thử lại
		except Exception:
			chu, boi, giu = "", T.HONG, ""
			frappe.log_error(title="Bình luận mạng xã hội: AI soạn câu trả lời", message=frappe.get_traceback())
		# Chỉ ghi khi ô còn trống và lời khách còn nguyên: trong lúc AI chạy người trực có thể đã gõ hay đã gửi.
		frappe.db.sql("update `tab%s` set nhap=%%s, nhap_boi=%%s, giu_vi=%%s where name=%%s and trang_thai=%%s and noi_dung=%%s and ifnull(nhap,'')='' and ifnull(nhap_boi,'')=''" % DT,
			(chu, boi, giu, d.name, T.CHUA, d.noi_dung))
		frappe.db.commit()
		n += 1
	return n


def _tu_gui(bay_gio, chi=None):
	"""Tự gửi câu đủ chắc ở kênh giám đốc đã bật. Kênh từ chối vì quyền hay nhịp gọi thì để lượt sau."""
	from vagabond import mxh

	n = 0
	for k in M.KENH:
		cd = muc_kenh(k)
		if cd["muc"] != T.GUI:
			continue
		for d in frappe.get_all(DT, filters=dict(_loc_ca(chi), kenh=k, trang_thai=T.CHUA, nhap_boi=T.MAY, luc=[">=", T.moc_tu_gui(cd, bay_gio)]), fields=COT, order_by="luc asc", limit_page_length=GUI_MOI_LUOT):
			if not T.can_tu_gui(d, cd, bay_gio):
				continue
			frappe.db.commit()
			try:
				n += int(bool(_gui_len(d.name, d.nhap, d.noi_dung, tu_dong=True).get("ok")))
			except mxh.LoiDang as e:
				if M.thieu_quyen(e) or not e.ro or e.ma in mxh.LOI_NHIP:
					break
				# Kênh chê chính câu này: để người sửa, không gửi lại mỗi 15 phút.
				frappe.db.sql("update `tab%s` set nhap_boi=%%s, giu_vi=%%s where name=%%s and trang_thai=%%s" % DT, (T.MAY_NGUOI, "Kênh chưa nhận câu này", d.name, T.CHUA))
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="Bình luận mạng xã hội: tự trả lời", message=frappe.get_traceback())
				break
	return n


def _bao(bay_gio, chi=None):
	"""MỘT chuông gom cho cả lượt: câu chê và câu hỏi quá nửa giờ chưa ai đáp. Mỗi bình luận chỉ nhắc một lần."""
	from vagabond import thong_bao

	ds = frappe.get_all(DT, filters=dict(_loc_ca(chi), trang_thai=T.CHUA, da_bao=0, loai=["in", [T.L_CHE, T.L_HOI, T.L_RIENG]],
		luc=["between", [add_to_date(bay_gio, days=-T.NGAY_SOAN), add_to_date(bay_gio, minutes=-PHUT_BAO)]]), fields=["name", "loai", "luc", "noi_dung"], limit_page_length=0)
	if not ds:
		return 0
	frappe.db.sql("update `tab%s` set da_bao=1 where name in %%s" % DT, (tuple(d.name for d in ds),))
	frappe.db.commit()  # ghi trước khi bắn: thà lỡ một chuông còn hơn rung lặp mỗi 15 phút
	tieu, than = T.chu_bao(ds)
	thong_bao.bao_cho_vai(VAI_BAO, tieu, than, "/bep/chat-tu-van-khach?mo=" + (ds[0].name if len(ds) == 1 else "binh-luan"), "binh-luan")
	return len(ds)


# ---------------------------------------------------------------- gửi


def _len_kenh(d, tk, chu):
	"""Đăng câu trả lời, trả mã câu vừa lên. Bước công bố mất mạng thì LoiDang ro=False."""
	from vagabond import mxh

	k, tok, loi = d["kenh"], tk["tok"], _loi(d["kenh"], "trả lời bình luận")
	if k == "fb":
		return str(M.goi(k, tok, d["goc"] + "/comments", loi, pt="POST", data={"message": chu}, cong_bo=True).get("id") or "")
	if k == "ig":
		return str(M.goi(k, tok, d["goc"] + "/replies", loi, pt="POST", data={"message": chu}, cong_bo=True).get("id") or "")
	c = M.goi(k, tok, "me/threads", loi, pt="POST", data={"media_type": "TEXT", "text": chu, "reply_to_id": d["ma"]}).get("id")
	mxh._cho_xong(mxh.THREADS, c, tok, "status", "FINISHED", ("ERROR", "EXPIRED"), "Threads")
	return str(M.goi(k, tok, "me/threads_publish", loi, pt="POST", data={"creation_id": c}, cong_bo=True).get("id") or "")


def _doc_lai_bai(d, tk):
	"""Đọc lại bình luận của đúng bài này ngay trước khi gửi: khách đã xoá, đã sửa, hay người của tiệm vừa đáp trên kênh."""
	b = {"ma": d["ma_bai"], "chu": d["chu_bai"] or "", "link": d["link_bai"] or ""}
	ds = _doc_bl(d["kenh"], tk, b)
	co = any(x["ma"] == d["ma"] for x in ds)
	_ghi_bai(d["kenh"], b, ds, now_datetime())
	frappe.db.commit()
	return co


def _gui_len(ten, chu, thay, tu_dong=False):
	"""Đường DUY NHẤT đưa câu trả lời lên kênh. thay: lời khách mà người bấm đang nhìn. Hỏng thì ném LoiDang."""
	from vagabond import mxh

	d = _mot(ten)
	k = d.kenh
	tk = M.nguon(k)
	if not tk:
		raise mxh.LoiDang("Chưa nối %s. Quản trị hệ thống nối ở Cài đặt lõi và API, mục Đăng bài mạng xã hội." % M.TEN[k])
	con = _doc_lai_bai(d, tk)
	# Khoá dòng rồi mới xét: hai người bấm cùng lúc thì người sau thấy Đang gửi hoặc Đã trả lời.
	d = frappe.db.get_value(DT, ten, COT, as_dict=True, for_update=True)
	if not con:
		frappe.db.set_value(DT, ten, dict(XOA, trang_thai=T.GO))
		frappe.db.commit()
		return {"ok": 0, "bao": "Khách đã xoá bình luận này trên %s." % M.TEN[k], "dong": _dong(_mot(ten))}
	if d.trang_thai not in (T.CHUA, T.KHONG):
		frappe.db.commit()
		return {"ok": 0, "da_co": 1, "bao": "Câu này đang được gửi, chờ vài phút rồi mở lại." if d.trang_thai == T.DANG else "Bình luận này đã có người trả lời trên %s." % M.TEN[k], "dong": _dong(_mot(ten))}
	if (d.noi_dung or "") != (thay or ""):
		frappe.db.commit()
		return {"ok": 0, "da_co": 1, "bao": "Khách vừa sửa bình luận. Đọc lại rồi gửi.", "dong": _dong(_mot(ten))}
	if tu_dong and (d.nhap != chu or not T.can_tu_gui(d, muc_kenh(k), now_datetime())):
		frappe.db.commit()
		return {"ok": 0, "bo": 1}
	if d.goc != d.ma and k == "ig" and d.ten and not chu.startswith("@"):
		chu = "@%s %s" % (d.ten, chu)
	luc = now_datetime()
	frappe.db.set_value(DT, ten, {"trang_thai": T.DANG, "tra_loi": chu, "gui_luc": luc, "loi": "", "nguoi_gui": "" if tu_dong else frappe.session.user})
	frappe.db.commit()  # chốt Đang gửi trước khi gọi kênh: máy chủ sập giữa chừng thì lượt sau vẫn biết để đọc lại
	try:
		ma = _len_kenh(d, tk, chu)
	except mxh.LoiDang as e:
		if e.ro:
			frappe.db.set_value(DT, ten, {"trang_thai": T.CHUA, "tra_loi": "", "nhap": chu, "loi": e.chu})
			frappe.db.commit()
			raise
		raise mxh.LoiDang("Mất kết nối lúc gửi. Hệ thống sẽ đọc lại %s xem câu đã lên chưa, đừng gửi lại lúc này." % M.TEN[k], ro=False)
	frappe.db.set_value(DT, ten, {"trang_thai": T.XONG, "ma_tra_loi": ma, "tra_loi_luc": now_datetime(), "nhap": "", "nhap_boi": T.MAY_GUI if tu_dong else _ten_toi()})
	frappe.db.commit()
	return {"ok": 1, "bao": "Đã trả lời trên %s." % M.TEN[k], "dong": _dong(_mot(ten))}


# ---------------------------------------------------------------- màn


def _ten_toi():
	return (frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user)[:140]


def _mot(ten):
	d = frappe.db.get_value(DT, str(ten or ""), COT, as_dict=True)
	if not d:
		frappe.throw("Không thấy bình luận này. Tải lại màn Bình luận.")
	return d


def _dong(d):
	d = dict(d)
	for o in ("luc", "tra_loi_luc", "gui_luc"):
		d[o] = _chu(d.get(o))
	d["mau"] = T.MAU.get(d["trang_thai"], "x")
	d["sdt"] = int(T.co_sdt(d.get("noi_dung")))
	d["may_gui"] = int(d.get("nhap_boi") == T.MAY_GUI)
	d["nguoi_gui"] = (frappe.db.get_value("User", d["nguoi_gui"], "full_name") or "") if d.get("nguoi_gui") else ""
	d["chu_bai"] = " ".join(str(d.get("chu_bai") or "").split())[:160]
	for o in ("ma", "goc", "ma_bai", "ma_tra_loi"):
		d.pop(o, None)
	return d


@frappe.whitelist()
def danh_sach(tt=T.CHUA, kenh="", loai="", khoang="7_ngay", tim="", bat_dau=0):
	_kiem()
	return _danh_sach(tt, kenh, loai, khoang, tim, bat_dau)


def _danh_sach(tt=T.CHUA, kenh="", loai="", khoang="7_ngay", tim="", bat_dau=0, chi=None):
	"""chi: ca bench chỉ đọc đúng bản ghi của ca."""
	dk, gt = ["luc >= %(tu)s"], {"tu": add_to_date(now_datetime(), days=-KHOANG.get(khoang, 7))}
	if str(tim or "").strip():
		dk.append("(ten like %(tim)s or noi_dung like %(tim)s or chu_bai like %(tim)s)")
		gt["tim"] = "%" + str(tim).strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
	if chi is not None:
		dk.append("name in %(chi)s")
		gt["chi"] = tuple(chi) or ("__khong__",)
	nhom = frappe.db.sql("select trang_thai, kenh, loai, count(*) so from `tab%s` where %s group by trang_thai, kenh, loai" % (DT, " and ".join(dk)), gt, as_dict=True)
	loc = {"trang_thai": tri_sach(tt, T.TRANG_THAI), "kenh": tri_sach(kenh, M.KENH), "loai": tri_sach(loai, T.LOAI)}

	def dem(o, v):
		return sum(int(x.so) for x in nhom if x.get(o) == v and all(khop_loc(loc[p], x.get(p)) for p in loc if p != o))
	tong = sum(int(x.so) for x in nhom if all(khop_loc(loc[p], x.get(p)) for p in loc))
	gt.update({"bd": max(0, cint(bat_dau)), "sl": TRANG_MAN})
	for o in loc:
		tru, chon = tri(loc[o])
		if chon:
			dk.append("ifnull(%s, '') %s %%(%s)s" % (o, "not in" if tru else "in", o))
			gt[o] = tuple(chon)
	ds = frappe.db.sql("select %s from `tab%s` where %s order by luc desc, name desc limit %%(bd)s, %%(sl)s" % (", ".join(COT), DT, " and ".join(dk)), gt, as_dict=True)
	tr = _doc_o(O_TT)
	return {"dong": [_dong(d) for d in ds], "tong": tong, "con_nua": max(0, tong - gt["bd"] - len(ds)),
		"dem_tt": [{"t": t, "so": dem("trang_thai", t)} for t in T.TRANG_THAI], "dem_kenh": [{"t": k, "ten": M.TEN[k], "so": dem("kenh", k)} for k in M.KENH],
		"dem_loai": [{"t": x, "so": dem("loai", x)} for x in T.LOAI], "luc": tr.get("luc") or "", "loi": [x for x in (tr.get("loi") or {}).values() if x],
		"muc": [dict({"k": k, "ten": M.TEN[k]}, **{o: muc_kenh(k).get(o) or "" for o in ("muc", "boi", "luc")}) for k in M.KENH], "doi_muc": int(bool(set(frappe.get_roles()) & set(VAI_MUC)))}


@frappe.whitelist()
def dem():
	"""Số bình luận 7 ngày chờ trả lời, cho nút trong Madeleine."""
	_kiem()
	return {"so": frappe.db.count(DT, {"trang_thai": T.CHUA, "luc": [">=", add_to_date(now_datetime(), days=-7)]})}


@frappe.whitelist()
def xem(ten):
	_kiem()
	return _dong(_mot(ten))


@frappe.whitelist(methods=["POST"])
def soan(ten):
	"""Nút Soạn lại: AI viết câu mới, không gửi gì."""
	_kiem()
	from vagabond.hop_thu_tro_ly import AiTamDung

	d = _mot(ten)
	if d.trang_thai not in (T.CHUA, T.KHONG):
		frappe.throw("Bình luận này không còn chờ trả lời.")
	# Ghi dấu có người nhận trước khi AI chạy: lượt nền không tự gửi trong lúc người đang làm.
	frappe.db.sql("update `tab%s` set nhap_boi=%%s where name=%%s and trang_thai in (%%s, %%s)" % DT, (T.BAM, d.name, T.CHUA, T.KHONG))
	frappe.db.commit()
	try:
		chu, _boi, giu = _soan(d, "soan_binh_luan")
	except AiTamDung as e:
		frappe.throw(str(e))
	except Exception:
		frappe.log_error(title="Bình luận mạng xã hội: AI soạn câu trả lời", message=frappe.get_traceback())
		frappe.throw("AI chưa soạn được câu này. Bấm Soạn lại sau ít phút hoặc tự gõ câu trả lời.")
	nay = frappe.db.get_value(DT, d.name, COT, as_dict=True, for_update=True)
	if any((nay[o] or "") != (d[o] or "") for o in ("nhap", "trang_thai", "noi_dung")):
		return {"giu": 1, "bao": "Bình luận này vừa có thay đổi, câu AI chưa được dùng.", "dong": _dong(nay)}
	frappe.db.set_value(DT, d.name, {"nhap": chu, "nhap_boi": T.BAM, "giu_vi": giu})
	return {"dong": _dong(_mot(ten))}


@frappe.whitelist(methods=["POST"])
def luu_nhap(ten, chu=""):
	"""Giữ câu đang gõ dở. Câu đã gửi đi rồi thì không giữ thành câu dở nữa."""
	_kiem()
	frappe.db.sql("update `tab%s` set nhap=%%s, nhap_boi=%%s where name=%%s and trang_thai in (%%s, %%s) and ifnull(nhap,'') != %%s" % DT,
		(T.sach_cau(chu)[:4000], _ten_toi(), str(ten or ""), T.CHUA, T.KHONG, T.sach_cau(chu)[:4000]))
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def gui(ten, chu, thay=""):
	"""Người bấm Gửi: câu lên kênh, ai cũng thấy."""
	_kiem()
	from vagabond import mxh

	d, chu = _mot(ten), T.sach_cau(chu)
	loi = T.loi_cau(chu, d.kenh)
	if loi:
		frappe.throw(loi)
	try:
		return _gui_len(d.name, chu, thay)
	except mxh.LoiDang as e:
		frappe.throw(e.chu)


@frappe.whitelist(methods=["POST"])
def khong_can(ten, mo_lai=0):
	"""Đánh dấu không cần trả lời, hoặc mở lại. Không đụng gì trên kênh."""
	_kiem()
	tu, den = (T.KHONG, T.CHUA) if cint(mo_lai) else (T.CHUA, T.KHONG)
	frappe.db.sql("update `tab%s` set trang_thai=%%s, nguoi_gui=%%s, modified=%%s where name=%%s and trang_thai=%%s" % DT, (den, frappe.session.user, now_datetime(), str(ten or ""), tu))
	return {"dong": _dong(_mot(ten))}


@frappe.whitelist(methods=["POST"])
def dat_muc(kenh, muc):
	"""Giám đốc hay quản trị chọn Tắt, Chỉ soạn, Tự gửi cho một kênh. Ghi ai đổi, lúc nào."""
	_kiem()
	if not set(frappe.get_roles()) & set(VAI_MUC):
		frappe.throw("Chỉ giám đốc hoặc quản trị hệ thống được đổi mức trả lời bình luận.", frappe.PermissionError)
	if kenh not in M.KENH or muc not in T.MUC:
		frappe.throw("Chọn kênh và mức trên màn.")
	frappe.db.sql("select name from `tabUser` where name='Administrator' for update")  # hai người đổi hai kênh cùng lúc không đè nhau
	d = _doc_o(O_MUC)
	d[kenh] = T.doi_muc(d.get(kenh), muc, now_datetime(), _ten_toi())
	_ghi_o(O_MUC, d)
	return dict({"k": kenh, "ten": M.TEN[kenh]}, **{o: d[kenh].get(o) or "" for o in ("muc", "boi", "luc")})
