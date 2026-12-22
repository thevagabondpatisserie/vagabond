"""v954 Kế hoạch marketing: ca tích hợp THẬT trên ERPNext.

Hỏi điều bản giả không trả lời được: lập kế hoạch sinh đủ việc trong bảng con, người được giao mà
không có vai Marketing chỉ thấy đúng kế hoạch của mình, giám đốc duyệt ngân sách, tăng ngân sách
phải duyệt lại, khoản chi không sinh bút toán, brief viết từ kế hoạch nối về đúng việc, nhắc hạn.

Dữ liệu giả của riêng ca. Tin Zalo thay bằng hàm ghi lại; hàm lịch nhận danh sách kế hoạch của ca.
"""

import json
import unittest.mock as um

import frappe

from vagabond import brief_thiet_ke as B
from vagabond import ke_hoach_marketing as K
from vagabond import y_tuong_marketing as Y
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _nguoi, _o, _the_gioi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _o_kh(w, **x):
	return json.dumps(dict({"mau": "letang", "ten": "Kế hoạch giả %s" % w["tag"], "ngay": frappe.utils.add_days(frappe.utils.nowdate(), 40), "ngan_sach": 0}, **x))


def _lap(w, khoa="khoa-kh-1", ai="mkt", **x):
	with _Doi(w[ai]):
		d = K.tao(_o_kh(w, **x), w["ds"], khoa)
	if not d.get("da_co"):
		nen._DA_TAO.append((K.DT, d["name"]))
	return d


def _dem_that(tag):
	return frappe.db.sql("select count(*), coalesce(sum(ban_luu), 0) from `tab%s` where ten not like %%s" % K.DT, ("%" + tag + "%",))[0]


@ca("v954 lập kế hoạch: đủ việc theo mẫu, bấm hai lần một kế hoạch, người được giao chỉ thấy của mình, brief nối về việc, nhắc hạn")
def _lap_va_lam():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))
	hn = frappe.utils.nowdate()
	with um.patch("vagabond.kenh_zalo.bao", ghi):
		with _Doi(w["ds"]):
			_nem("người không soạn bài không lập được", lambda: K.tao(_o_kh(w), w["ds"], "khoa-kh-0"), frappe.PermissionError)
			_nem("không xem lịch dịp", K.lich, frappe.PermissionError)
			dung("chưa được giao thì chưa có ô", not K.co_ke_hoach())
		d = _lap(w)
		ma = d["name"]
		la("không ngân sách chạy ngay, đủ 10 việc giao đúng người", (d["trang_thai"], len(d["viec"]), {v["nguoi"] for v in d["viec"]}), (K.TT_CHAY, 10, {w["ds"]}))
		la("một tin giao việc", tin, [("mkt_ke_hoach", [[w["ds"]]])])
		la("bấm hai lần vẫn một kế hoạch", _lap(w)["name"], ma)
		_nem("ghi thẳng lên phiếu bị chặn", lambda: frappe.get_doc(K.DT, ma).save(ignore_permissions=True), Exception)
		with _Doi(w["mkt"]):
			dung("lịch dịp nối kế hoạch cùng ngày", K.lich()["ds"])
			ds = K.danh_sach("mo", "letang", tim=w["tag"])
			la("danh sách đếm việc", [(r["name"], r["so_viec"], r["so_xong"], r["so_tre"]) for r in ds["ds"]], [(ma, 10, 0, 0)])
			la("chip đếm", (ds["dem_tt"]["mo"], ds["dem_tt"]["tre"], ds["dem_mau"]["letang"]), (1, 0, 1))
		with _Doi(w["khac"]):
			_nem("người khác không mở được", lambda: K.chi_tiet(ma), frappe.PermissionError)
			la("người khác không thấy trong danh sách", K.danh_sach("tat_ca", tim=w["tag"])["ds"], [])
		v0 = d["viec"][0]["ma"]
		with _Doi(w["ds"]):
			dung("được giao thì có ô", K.co_ke_hoach())
			la("thấy đúng kế hoạch của mình", [r["name"] for r in K.danh_sach("mo", tim=w["tag"])["ds"]], [ma])
			la("đánh dấu việc của mình", [v["xong"] for v in K.danh_dau(ma, v0, 1)["viec"]][0], 1)
			_nem("không sửa được việc", lambda: K.luu_viec(ma, v0, "Đổi tên", hn, w["ds"]), frappe.PermissionError)
		# Trễ hạn: Việc cần làm và tin nhắc.
		with _Doi(w["mkt"]):
			d = K.luu_viec(ma, "", "Việc giả tới hạn", hn, w["ds"])
			d = K.luu_viec(ma, "", "Việc giả tới hạn", hn, w["ds"])
			la("thêm việc hai lần vẫn một", len(d["viec"]), 11)
		la("Việc cần làm gom theo kế hoạch", [(x["ma"], x["nhom"]) for x in K.viec(w["ds"], ["Employee"])], [(ma, "Việc marketing tới hạn")])
		tin.clear()
		la("nhắc một người một tin", (K.nhac_han([ma]), tin), (1, [("mkt_ke_hoach", [[w["ds"]]])]))
		dung("còn việc thì tin còn gửi", K.con_mo("viec:" + w["ds"]))
		# Brief viết từ kế hoạch.
		with _Doi(w["mkt"]):
			vb = [v for v in d["viec"] if v["loai"] == K.V_BRIEF][0]["ma"]
			b = B.tao(_o(w["tag"]), w["ds"], "[]", "khoa-brief-954", "%s|%s" % (ma, vb))
			nen._DA_TAO.append((B.DT, b["name"]))
			v = [x for x in K.chi_tiet(ma)["viec"] if x["ma"] == vb][0]
			la("việc nối brief và xong", (v["brief"], v["xong"], v["tt_brief"]), (b["name"], 1, B.TT_CHO_NHAN))
			# Codex #940: form thứ hai của cùng việc (khoá khác) nhận lại brief đã gửi, designer không nhận thêm tin.
			so_tin, so_brief = len(tin), frappe.db.count(B.DT, {"nguoi_lam": w["ds"]})
			b2 = B.tao(_o(w["tag"], ten="Bản hai %s" % w["tag"]), w["ds"], "[]", "khoa-brief-954-b", "%s|%s" % (ma, vb))
			la("việc đã có brief thì trả đúng brief đó", (b2["name"], b2.get("viec_da_co"), len(tin), frappe.db.count(B.DT, {"nguoi_lam": w["ds"]})), (b["name"], 1, so_tin, so_brief))
			vd = [x for x in d["viec"] if x["loai"] == K.V_BAI][0]["ma"]
			bai = K.tao_bai(ma, vd)["bai_moi"]
			nen._DA_TAO.append(("Vagabond Bai Dang", bai))
			la("bấm Viết bài lần hai ra đúng bài đó", K.tao_bai(ma, vd)["bai_moi"], bai)
			cu = {x["ma"]: (x["han"], x["xong"]) for x in K.chi_tiet(ma)["viec"]}
			d = K.chi_tiet(ma)
			d = K.sua(ma, d["ban_luu"], _o_kh(w, ngay=frappe.utils.add_days(hn, 45)))
			la("dời Ngày chính: việc chưa xong dời 5 ngày, việc xong đứng yên", {x["ma"]: x["han"] for x in d["viec"]},
				{m: (h if x else str(frappe.utils.add_days(h, 5))) for m, (h, x) in cu.items()})
			la("bản cũ không ghi đè", K.sua(ma, 0, _o_kh(w, ten="Đè %s" % w["tag"])).get("xung_dot"), 1)
			for x in d["viec"]:
				d = K.danh_dau(ma, x["ma"], 1)
			la("xong hết thì Đã xong", d["trang_thai"], K.TT_XONG)
		la("hết việc thì thôi nhắc", K.nhac_han([ma]), 0)
	la("kế hoạch thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v954 ngân sách: giám đốc duyệt, trả lại, tăng thì duyệt lại; khoản chi không ghi sổ, bấm hai lần một khoản")
def _ngan_sach():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))
	with um.patch("vagabond.kenh_zalo.bao", ghi):
		d = _lap(w, ngan_sach="5.000.000")
		ma = d["name"]
		la("có ngân sách thì chờ giám đốc", (d["trang_thai"], d["ngan_sach"]), (K.TT_GD, 5000000))
		la("báo giám đốc", (tin[0][0], w["gd"] in tin[0][1][0]), ("bgd_ke_hoach_cho_duyet", True))
		dung("Việc cần làm của giám đốc", ma in json.dumps(K.viec(w["gd"], ["Giám đốc"]), default=str))
		with _Doi(w["mkt"]):
			_nem("chưa duyệt chưa ghi chi", lambda: K.ghi_chi(ma, 100000, "Giả"), frappe.PermissionError)
			_nem("Marketing không tự duyệt", lambda: K.duyet(ma, d["ban_luu"]), frappe.PermissionError)
		tin.clear()
		with _Doi(w["gd"]):
			la("duyệt theo bản cũ thì phải xem lại", K.duyet(ma, 0).get("xung_dot"), 1)
			d = K.tra_lai(ma, d["ban_luu"], "Giảm bớt")
		la("trả lại báo người lập", (d["trang_thai"], tin), (K.TT_TRA, [("mkt_ke_hoach", [[w["mkt"]]])]))
		dung("Việc cần làm của người lập", ma in json.dumps(K.viec(w["mkt"], ["Marketing"]), default=str))
		with _Doi(w["mkt"]):
			d = K.sua(ma, d["ban_luu"], _o_kh(w, ngan_sach=4000000))
			la("gửi lại", (d["trang_thai"], d["ly_do_tra"]), (K.TT_GD, ""))
		with _Doi(w["gd"]):
			d = K.duyet(ma, d["ban_luu"])
			la("đã duyệt", (d["trang_thai"], bool(d["ten_duyet"])), (K.TT_CHAY, True))
		with _Doi(w["mkt"]):
			d = K.ghi_chi(ma, "1.500.000", "Thuê chụp giả", None, "khoa-chi-1")
			d = K.ghi_chi(ma, "1.500.000", "Thuê chụp giả", None, "khoa-chi-1")
			la("một khoản, đúng tổng", (len(d["chi"]), d["da_chi"]), (1, 1500000))
			_nem("đã chi thì không bỏ ngân sách", lambda: K.sua(ma, d["ban_luu"], _o_kh(w, ngan_sach=0)), frappe.ValidationError)
			d = K.sua(ma, d["ban_luu"], _o_kh(w, ngan_sach=3000000))
			la("giảm không phải duyệt lại", d["trang_thai"], K.TT_CHAY)
		mkt2 = _nguoi(w["tag"], "marketing-hai", ["Marketing"])
		with _Doi(mkt2):
			_nem("không bỏ khoản chi người khác ghi", lambda: K.xoa_chi(ma, d["chi"][0]["ma"]), frappe.PermissionError)
		with _Doi(w["mkt"]):
			d = K.xoa_chi(ma, d["chi"][0]["ma"])
			la("bỏ khoản chi của mình", d["da_chi"], 0)
			d = K.sua(ma, d["ban_luu"], _o_kh(w, ngan_sach=9000000))
			la("tăng phải duyệt lại", d["trang_thai"], K.TT_GD)
			tin.clear()
			d = K.huy(ma, "Lập nhầm")
			la("huỷ báo người đang có việc", (d["trang_thai"], tin), (K.TT_HUY, [("mkt_ke_hoach", [[w["ds"]]])]))
		d = _lap(w, "khoa-kh-gd", "gd", ngan_sach=2000000)
		la("giám đốc tự lập thì duyệt luôn", d["trang_thai"], K.TT_CHAY)
	la("người của ca không sinh bút toán nào", frappe.db.count("GL Entry", {"owner": ["in", [w["mkt"], w["gd"], w["ds"]]]}), 0)
	la("kế hoạch thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v954 ý tưởng: lưu hai lần một ý, viết bài nối về đúng ý, bấm lại mở bài nháp cũ, quyền bỏ ý")
def _y_tuong():
	w = _the_gioi()
	ten = "Ý giả %s" % w["tag"]
	with _Doi(w["ds"]):
		_nem("người không soạn bài không xem được", Y.danh_sach, frappe.PermissionError)
	mkt2 = _nguoi(w["tag"], "marketing-ba", ["Marketing"])
	with _Doi(w["mkt"]):
		Y.luu(ten, "Cách làm giả", "khoa-y-954")
		d = [x for x in Y.luu(ten, "Cách làm giả", "khoa-y-954")["luu"] if x["ten"] == ten]
		la("một ý, chưa có bài, bỏ được", [(x["viet"], x["bo"]) for x in d], [("", 1)])
		ma = d[0]["k"]
		nen._DA_TAO.append((Y.DT, ma))
		_nem("ghi thẳng bị chặn", lambda: frappe.get_doc(Y.DT, ma).save(ignore_permissions=True), Exception)
		a = Y.viet_bai(ma)
		nen._DA_TAO.append(("Vagabond Bai Dang", a["bai"]))
		la("bài điền sẵn ý, nối về ý", list(frappe.db.get_value("Vagabond Bai Dang", a["bai"], ["y_chinh", "y_tuong", "trang_thai"])), [ten + "\nCách làm giả", ma, "Nháp"])
		la("bấm lại mở bài nháp cũ", Y.viet_bai(ma), {"bai": a["bai"], "da_co": 1})
		la("ý hiện ngày có bài", [x["viet"] for x in Y.danh_sach()["luu"] if x["k"] == ma], [frappe.utils.nowdate()])
		k = Y.danh_sach()["nam"][0]["y"][0]["k"]
		c = Y.viet_bai(k)
		nen._DA_TAO.append(("Vagabond Bai Dang", c["bai"]))
		la("ý quanh năm", frappe.db.get_value("Vagabond Bai Dang", c["bai"], "y_tuong"), k)
		_nem("ý lạ", lambda: Y.viet_bai("khong-co"), frappe.ValidationError)
	with _Doi(mkt2):
		_nem("không bỏ ý của người khác", lambda: Y.bo(ma), frappe.PermissionError)
	with _Doi(w["gd"]):
		la("giám đốc bỏ được", [x for x in Y.bo(ma)["luu"] if x["k"] == ma], [])


@ca("v954 gợi ý chữ lên hình: đúng quyền, giữ lượt tháng dưới tên người bấm, chỉ gửi ô của brief, AI hỏng thì câu dễ hiểu")
def _chu():
	from vagabond import bai_dang as bd
	from vagabond import chu_len_hinh as C
	from vagabond import mo_hinh_ai
	w, gui, tra = _the_gioi(), [], {"chu": json.dumps({"bo": [{"chinh": "Dòng giả", "phu": "", "keu_goi": ""}], "hoi": []})}

	class _R:
		status_code = 200

		def json(self):
			return {"content": [{"type": "text", "text": tra["chu"]}]}

	def goi(rq, khoa, mo_hinh, than, cho, viec="", **k):
		gui.append((viec, than(mo_hinh)))
		return _R(), mo_hinh
	dl = json.dumps({"loai": "Mạng xã hội", "ten": "Bài giả %s" % w["tag"], "co": ["post"], "muc_dich": "Thử"})
	with um.patch("vagabond.tuyen_dung_ai._khoa_mo_hinh", lambda: ("khoa-gia", "claude-sonnet-5-6")), um.patch.object(mo_hinh_ai, "goi", goi), um.patch.object(frappe.db, "commit", lambda *a, **k: None):
		with _Doi(w["ds"]):
			_nem("Designer không gọi", lambda: C.goi_y(dl), frappe.PermissionError)
		with _Doi(w["mkt"]):
			_nem("thiếu ô thì không tốn lượt", lambda: C.goi_y("{}"), frappe.ValidationError)
			la("chưa gọi lần nào", len(gui), 0)
			la("ra bộ chữ", C.goi_y(dl), {"bo": [{"chinh": "Dòng giả", "phu": "", "keu_goi": ""}], "hoi": []})
			la("tên việc AI để tính tiền", gui[0][0], "chu_len_hinh")
			dung("gửi đúng brief kèm khổ", w["tag"] in json.dumps(gui[0][1], ensure_ascii=False) and "1080 x 1350" in json.dumps(gui[0][1], ensure_ascii=False))
			la("một lượt dưới tên người bấm", frappe.db.count("Comment", {"reference_doctype": "User", "reference_name": w["mkt"], "subject": bd.DAU_LUOT_AI}), 1)
			tra["chu"] = "xin lỗi"
			_nem("AI trả lời hỏng thì báo", lambda: C.goi_y(dl), frappe.ValidationError)
	frappe.db.delete("Comment", {"reference_doctype": "User", "reference_name": w["mkt"], "subject": bd.DAU_LUOT_AI})


@ca("v954 bản vá execute() tích tin kế hoạch marketing cho nhóm giả có mốc, chạy lại không đổi, nhóm thật không bị đụng")
def _ban_va():
	from vagabond import kenh_zalo
	from vagabond.patches import v954_tin_ke_hoach as v
	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	moc_mkt, moc_gd = (kenh_zalo.TIN_MOC[m] for m in v.TIN_MOI)
	ten = []
	for i, tn in enumerate((moc_mkt, moc_gd, "kt_kiem_ke_lech")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", idx=900 + i, ten_nhom="Nhóm kiểm 954 số %d" % i, tin_nhan=tn, bat=0, **loc))
		d.name = "KIEM954-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with um.patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("hai nhóm có mốc được tích", v.execute(), 2)
		la("chạy lại không đổi", v.execute(), 0)
	la("tích đúng tin", [frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten],
		["%s, mkt_ke_hoach" % moc_mkt, "%s, bgd_ke_hoach_cho_duyet" % moc_gd, "kt_kiem_ke_lech"])
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]), fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
