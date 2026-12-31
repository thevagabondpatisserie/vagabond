"""v1288 Brief quay video: ca tích hợp THẬT trên ERPNext.

Hỏi điều bản giả không trả lời được: hai ô mới có lưu và đọc lại đúng không, người quay không vai có ghi được
góc quay của brief mình (và chỉ của mình) không, người giao lưu từ form mở trước đó có làm mất dấu đã quay không,
và mặc định người vừa giao của video có tách khỏi thiết kế không. Dữ liệu giả, brief mang mã riêng của ca."""

import json
import os
import unittest.mock as um

import frappe

from vagabond import brief_thiet_ke as B
from vagabond import kich_ban_video as K
from vagabond import video_brief as V
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _dem_that, _o, _the_gioi, _theo_vai_cua_ca
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem

KB = {"tham_khao": [{"link": "https://www.instagram.com/reel/GIA/?igsh=x", "hoc": ["Nhạc"], "ghi": "<b>nhịp & nhanh"}], "quay": {"noi": "Bếp giả"},
	"canh": [{"id": "a1", "hinh": "Cảnh giả một", "giay": 4}, {"id": "a2", "hinh": "Cảnh giả hai", "loi": "Lời giả"}]}


def _video(w, khoa, **x):
	with _Doi(w["mkt"]):
		d = B.tao(_o(w["tag"], **dict({"loai": B.L_VIDEO, "co": ["v916"], "chu_bat_buoc": "", "kenh": K.KENH_TED, "kich_ban": KB, "thoi_luong": "30"}, **x)), w["ds"], "[]", khoa)
	nen._DA_TAO.append((B.DT, d["name"]))
	return d


@ca("v1288 brief quay video: giao đủ kịch bản, người quay ghi góc và tích cảnh, người giao lưu form cũ không làm mất, duyệt như cũ")
def _video_ca():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda loai, kenh, td, dong, **k: tin.append((td.split(":")[0], k["nguoi_giu"], k["khoa"]))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d = _video(w, "khoa-gia-v1")
		ma = d["name"]
		la("lưu đủ, link gọn, chữ đặc biệt còn nguyên", (d["kenh"], d["kich_ban"]["tham_khao"][0]), (K.KENH_TED, {"link": "https://www.instagram.com/reel/GIA/", "hoc": ["Nhạc"], "ghi": "<b>nhịp & nhanh"}))
		la("đọc lại từ kho", K.day_du(frappe.db.get_value(B.DT, ma, "kich_ban"))["canh"][1]["loi"], "Lời giả")
		la("tin giao", tin, [("Brief quay video mới", [[w["ds"]]], tin[0][2])])
		with _Doi(w["mkt"]):
			_nem("người giao không tích thay", lambda: K.ghi_quay(ma, "xong", "a1", 1), frappe.PermissionError)
			dong = [x for x in B.danh_sach("mo", tim=w["tag"])["ds"] if x["name"] == ma][0]
			la("danh sách", (dong["kenh"], dong["giu"]), (K.KENH_TED, "Người quay"))
		with _Doi(w["khac"]):
			_nem("người khác không ghi được góc", lambda: K.ghi_quay(ma, "goc", "a1", "x"), frappe.PermissionError)
			_nem("người khác không gửi góc", lambda: K.gui_goc(ma), frappe.PermissionError)
		with _Doi(w["ds"]):
			_nem("chưa ghi góc thì chưa gửi", lambda: K.gui_goc(ma), frappe.ValidationError)
			_nem("người quay không sửa yêu cầu", lambda: B.sua(ma, d["ban_luu"], "{}"), frappe.PermissionError)
			la("Việc cần làm", [x["nhom"] for x in B.viec(w["ds"], ["Employee"], [ma])], ["Brief quay video mới"])
			d = B.nhan(ma)
			K.ghi_quay(ma, "xong", "a1", 1)
			K.ghi_quay(ma, "goc", "a2", "từ trên xuống")
			r = K.ghi_quay(ma, "them", "", "Cảnh người quay")
			la("không nâng bản lưu", r["ban_luu"], d["ban_luu"])
			tin.clear()
			K.gui_goc(ma)
			K.gui_goc(ma)
			la("báo người giao, bấm hai lần cùng một khoá tin", ([x[:2] for x in tin], len({x[2] for x in tin})), ([("Góc quay cần xem", [[w["mkt"]]])] * 2, 1))
		with _Doi(w["mkt"]):
			# Form mở từ trước khi người quay ghi, người giao đổi cảnh hai.
			moi = json.loads(json.dumps(KB))
			moi["canh"][1]["loi"] = "Lời mới"
			o = lambda kb: _o(w["tag"], loai=B.L_VIDEO, co=["v916"], chu_bat_buoc="", kenh=K.KENH_TED, kich_ban=kb, thoi_luong="30")
			tin.clear()
			s = B.sua(ma, d["ban_luu"], o(moi))
			dung("lưu được, không xung đột", not s.get("xung_dot"))
			la("dấu, góc, cảnh thêm còn; lời mới đã vào", ([(x["xong"], x["y_quay"], x["loi"]) for x in s["kich_ban"]["canh"]], [x["hinh"] for x in s["kich_ban"]["canh_them"]]),
				([(1, "", ""), (0, "từ trên xuống", "Lời mới")], ["Cảnh người quay"]))
			la("báo người quay đổi kịch bản", (tin[0][0], s["nhat_ky"][0]["chu"]), ("Brief vừa đổi yêu cầu", "Đổi: Kịch bản quay"))
			la("lưu y nguyên thì không báo", (B.sua(ma, s["ban_luu"], o(moi))["ban_luu"], len(tin)), (s["ban_luu"], 1))
			la("người vừa giao tách riêng", [B.cai_dat()[k] for k in ("nguoi_gan_video", "nguoi_gan")], [w["ds"], ""])
		with _Doi(w["ds"]):
			n = B.nop(ma, s["ban_luu"], "[]", "https://drive.example/video")
			_nem("đang chờ duyệt thì thôi ghi", lambda: K.ghi_quay(ma, "xong", "a2", 1), frappe.PermissionError)
		with _Doi(w["mkt"]):
			la("Marketing duyệt thì lên giám đốc", B.duyet(ma, n["ban_luu"])["trang_thai"], B.TT_GD)
		with _Doi(w["gd"]):
			la("giám đốc duyệt cuối", B.duyet(ma, frappe.db.get_value(B.DT, ma, "ban_luu"))["trang_thai"], B.TT_XONG)
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v1288 AI soạn cảnh: chỉ người soạn gọi được, đúng tên việc tính tiền, không lưu gì")
def _ai():
	from vagabond import mo_hinh_ai
	w, gui = _the_gioi(), []

	class _R:
		status_code = 200

		def json(self):
			return {"content": [{"type": "text", "text": json.dumps({"canh": [{"hinh": "Cảnh AI giả", "giay": 3}], "hoi": []})}]}

	def goi(rq, khoa, mo_hinh, than, cho, viec="", **k):
		gui.append((viec, json.dumps(than(mo_hinh), ensure_ascii=False)))
		return _R(), mo_hinh
	dl = json.dumps({"ten": "Reel giả %s" % w["tag"], "co": ["v916"], "kenh": K.KENH_TED, "kich_ban": KB})
	with um.patch("vagabond.tuyen_dung_ai._khoa_mo_hinh", lambda: ("khoa-gia", "claude-sonnet-5-6")), um.patch.object(mo_hinh_ai, "goi", goi), um.patch.object(frappe.db, "commit", lambda *a, **k: None):
		with _Doi(w["ds"]):
			_nem("người quay không gọi AI", lambda: K.goi_y(dl), frappe.PermissionError)
		with _Doi(w["mkt"]):
			_nem("thiếu ô thì không tốn lượt", lambda: K.goi_y("{}"), frappe.ValidationError)
			la("chưa gọi lần nào", len(gui), 0)
			la("ra cảnh", [x["hinh"] for x in K.goi_y(dl)["canh"]], ["Cảnh AI giả"])
	la("tên việc AI", gui[0][0], "kich_ban_video")
	dung("gửi đúng brief", w["tag"] in gui[0][1] and "Cảnh giả một" in gui[0][1])


def _tai(ma, khoa, b, khuc=8 * 1024 * 1024):
	"""Gửi một video theo từng khúc như điện thoại, trả câu trả lời cuối."""
	r = {"nhan": 0}
	while "ma" not in r:
		r = V.tai_khuc(ma, khoa, r["nhan"], len(b), b[r["nhan"]:r["nhan"] + khuc])
	return r


def _mp4(tag, so, byte):
	dau = b"\x00\x00\x00\x18ftypmp42" + ("%s-%d" % (tag, so)).encode()
	return dau + b"\x00" * (byte - len(dau))


@ca("v1288 video brief: nộp thẳng tệp trên 25 MB, đúng người xem được, góp ý theo giây, đêm xoá đúng bản hết việc")
def _video_nop():
	w, tin, dia = _the_gioi(), [], []
	that = _dem_that(w["tag"])
	so_tep_that = lambda: frappe.db.sql("select count(*), coalesce(sum(file_size), 0) from tabFile where owner not like %s", ("%" + w["tag"] + "%",))[0]
	tep_truoc = so_tep_that()
	ghi = lambda loai, kenh, td, dong, **k: tin.append((td.split(":")[0], k["nguoi_giu"]))
	con = lambda ma: [(t["vong"], t["da_xoa"]) for t in B.chi_tiet(ma)["tep"] if t["video"]]

	def nop(ma, so, byte=300000, ruot=None):
		r = _tai(ma, "%s%012d" % (w["tag"], so), _mp4(w["tag"], ruot or so, byte))
		nen._DA_TAO.append(("File", r["ma"]))
		dia.append(frappe.get_doc("File", r["ma"]).get_full_path())
		return r["ma"], B.nop(ma, B.chi_tiet(ma)["ban_luu"], json.dumps([r["ma"]]), "")
	try:
		with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w), um.patch("vagabond.duyet_hinh_chat.dang_chay", lambda: True):
			d = _video(w, "khoa-gia-v2")
			ma, kh = d["name"], w["tag"] + "0" * 12
			with _Doi(w["khac"]):
				_nem("người ngoài không tải lên được", lambda: V.tai_khuc(ma, kh, 0, 100, _mp4("x", 0, 100)), frappe.PermissionError)
			with _Doi(w["ds"]):
				B.nhan(ma)
				_nem("không phải video", lambda: V.tai_khuc(ma, kh, 0, 100, b"%PDF-" + b"0" * 95), frappe.ValidationError)
				_nem("quá 50 MB", lambda: V.tai_khuc(ma, kh, 0, V.TRAN + 1, _mp4("x", 0, 100)), frappe.ValidationError)
				with um.patch.object(V, "_dang_giu", lambda: V.TRAN_KHO):
					_nem("kho đầy", lambda: V.tai_khuc(ma, kh, 0, 100, _mp4("x", 0, 100)), frappe.ValidationError)
				f1, n = nop(ma, 1, 26 * 1024 * 1024)
				la("đủ byte, riêng tư, đúng tên", frappe.db.get_value("File", f1, ["file_size", "is_private", "attached_to_name"]), (26 * 1024 * 1024, 1, ma))
				dung("tên theo quy ước", frappe.db.get_value("File", f1, "file_name").startswith("video-brief-%s_ban-1_" % ma.lower()))
				with open(dia[0], "rb") as f:
					dung("ruột tệp y nguyên", f.read() == _mp4(w["tag"], 1, 26 * 1024 * 1024))
				dung("người quay xem được", frappe.has_permission("File", "read", doc=frappe.get_doc("File", f1), user=w["ds"]))
				_nem("đang chờ duyệt thì thôi tải thêm", lambda: V.tai_khuc(ma, kh, 0, 100, _mp4("x", 0, 100)), frappe.PermissionError)
			dung("người ngoài không xem được", not frappe.has_permission("File", "read", doc=frappe.get_doc("File", f1), user=w["khac"]))
			with _Doi(w["mkt"]):
				v1 = [t["ma"] for t in n["tep"] if t["video"]][0]
				g = B.gop_y(ma, 1, "0:12 cắt nhanh", v1)["gop_y"][0]
				la("góp ý nhớ đúng video", (g["tep"], g["chu"]), (v1, "0:12 cắt nhanh"))
				B.tra_lai(ma, B.chi_tiet(ma)["ban_luu"])
			with _Doi(w["ds"]):
				f2, _n = nop(ma, 2)
			with _Doi(w["mkt"]):
				B.tra_lai(ma, B.chi_tiet(ma)["ban_luu"], "Làm thêm bản nữa")
			with _Doi(w["ds"]):
				f3, _n = nop(ma, 3)
			nay = frappe.utils.now_datetime()
			la("bản 1 còn góp ý chưa sửa thì giữ", (V.don_dem(nay, [ma], []), con(ma)), (0, [(1, 0), (2, 0), (3, 0)]))
			frappe.db.set_value("Vagabond Brief Gop Y", g["ma"], "sua_vong", 2)
			la("góp ý sửa rồi thì xoá bản 1", (V.don_dem(nay, [ma], []), con(ma)), (1, [(1, 1), (2, 0), (3, 0)]))
			la("chỉ mất đúng tệp bản 1", [bool(frappe.db.exists("File", x)) for x in (f1, f2, f3)], [False, True, True])
			tin.clear()
			with _Doi(w["mkt"]):
				B.duyet(ma, B.chi_tiet(ma)["ban_luu"])
			la("giám đốc vẫn nhận báo dù đang có đường đưa hình vào chat", [x[1] for x in tin], [[[w["gd"]]]])
			with _Doi(w["gd"]):
				r = B.duyet(ma, B.chi_tiet(ma)["ban_luu"])
			la("báo ngày tự xoá", r["xoa_video"], str(frappe.utils.add_days(frappe.utils.nowdate(), V.GIU_SAU_DUYET)))
			la("sáu ngày còn, bảy ngày hết", (V.don_dem(frappe.utils.add_days(nay, 6), [ma], []), V.don_dem(frappe.utils.add_days(nay, 7), [ma], []), con(ma)), (0, 2, [(1, 1), (2, 1), (3, 1)]))
			with _Doi(w["ds"]):
				b = _mp4(w["tag"], 31, 5000)
				x = _tai(ma, "%s%012d" % (w["tag"], 31), b)
				dia.append(frappe.get_doc("File", x["ma"]).get_full_path())
				B.nop_goc(ma, B.chi_tiet(ma)["ban_luu"], json.dumps([x["ma"]]))
			la("v1309 video gốc nộp sau duyệt có hạn riêng", (V.don_dem(frappe.utils.add_days(nay, 6), [ma], []), V.don_dem(frappe.utils.add_days(nay, 8), [ma], []), frappe.db.exists("File", x["ma"])), (0, 1, None))
			with _Doi(w["ds"]), um.patch.object(B, "TOI_DA_GOC", 1):
				r = B.nop_goc(ma, B.chi_tiet(ma)["ban_luu"], "[]", "https://drive.example/goc")
				het = [t["ma"] for t in r["tep"] if t["loai"] == B.T_GOC and t["da_xoa"]]
				la("v1309 dòng video đã tự xoá không chiếm chỗ, vẫn bỏ được", (len(het), len([t for t in B.bo_goc(ma, het[0])["tep"] if t["loai"] == B.T_GOC])), (1, 1))
				_nem("v1309 đủ chỗ thì chặn", lambda: B.nop_goc(ma, B.chi_tiet(ma)["ban_luu"], "[]", "https://drive.example/nua"), frappe.ValidationError)
			la("góp ý còn nguyên", [x["chu"] for x in B.chi_tiet(ma)["gop_y"]], ["0:12 cắt nhanh"])
			la("chạy lại không xoá gì thêm", V.don_dem(frappe.utils.add_days(nay, 7), [ma], []), 0)
			# Bản 3 nộp lại đúng video bản 1: Frappe cho dùng chung tệp, dọn bản 1 không được làm mất video đang chờ duyệt.
			m3 = _video(w, "khoa-gia-v4")["name"]
			with _Doi(w["ds"]):
				B.nhan(m3)
			for so, ruot in ((21, 21), (22, 22), (23, 21)):
				with _Doi(w["ds"]):
					cuoi, _n = nop(m3, so, ruot=ruot)
				if so < 23:
					with _Doi(w["mkt"]):
						B.tra_lai(m3, B.chi_tiet(m3)["ban_luu"], "Làm lại")
			la("hai bản dùng chung tệp", dia[-1], dia[-3])
			la("dọn bản 1, bản đang chờ còn xem được", (V.don_dem(nay, [m3], []), con(m3), bool(frappe.db.exists("File", cuoi)), os.path.exists(dia[-1])),
				(1, [(1, 1), (2, 0), (3, 0)], True, True))
			# Tải lên mà không nộp; gửi lại khúc cuối không sinh tệp thứ hai.
			d2 = _video(w, "khoa-gia-v3")
			with _Doi(w["ds"]):
				B.nhan(d2["name"])
				b = _mp4(w["tag"], 9, 5000)
				x = _tai(d2["name"], kh, b)
				dia.append(frappe.get_doc("File", x["ma"]).get_full_path())
				la("trả lại đúng tệp cũ", V.tai_khuc(d2["name"], kh, 0, len(b), b)["ma"], x["ma"])
			la("chưa quá một ngày thì giữ", V.don_dem(nay, [], [x["ma"]]), 0)
			la("quá một ngày thì xoá", (V.don_dem(frappe.utils.add_days(nay, 2), [], [x["ma"]]), frappe.db.exists("File", x["ma"])), (1, None))
	finally:
		for p in dia:
			if os.path.exists(p):
				os.remove(p)
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)
	la("tệp thật giữ nguyên", so_tep_that(), tep_truoc)
