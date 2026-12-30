"""v1269 Brief quay video: ca tích hợp THẬT trên ERPNext.

Hỏi điều bản giả không trả lời được: hai ô mới có lưu và đọc lại đúng không, người quay không vai có ghi được
góc quay của brief mình (và chỉ của mình) không, người giao lưu từ form mở trước đó có làm mất dấu đã quay không,
và mặc định người vừa giao của video có tách khỏi thiết kế không. Dữ liệu giả, brief mang mã riêng của ca."""

import json
import unittest.mock as um

import frappe

from vagabond import brief_thiet_ke as B
from vagabond import kich_ban_video as K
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


@ca("v1269 brief quay video: giao đủ kịch bản, người quay ghi góc và tích cảnh, người giao lưu form cũ không làm mất, duyệt như cũ")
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


@ca("v1269 AI soạn cảnh: chỉ người soạn gọi được, đúng tên việc tính tiền, không lưu gì")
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
