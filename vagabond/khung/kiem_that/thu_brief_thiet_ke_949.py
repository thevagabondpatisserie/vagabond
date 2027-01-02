"""v949 Brief thiết kế: ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần và màn. Tầng này hỏi điều bản giả không trả lời được: người làm
không có vai Marketing có mở, nhận, nộp được đúng brief của mình (và chỉ của mình) không,
tệp riêng tư có đọc được không, đổi người có gỡ quyền không, bấm hai lần có ra hai brief
không, giám đốc duyệt cuối bao bì, và bài đăng tạo từ brief có đủ ảnh.

Dữ liệu giả của riêng ca (tài khoản, nhân viên, brief mang mã ngẫu nhiên). Tin Zalo thay bằng
hàm ghi lại. Hàm lịch nhận danh sách brief của ca, không đọc brief thật.
"""

import contextlib
import io
import json
import random
import string
import unittest.mock as um

import frappe

from vagabond import brief_thiet_ke as B
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _nguoi(tag, ten, vai):
	"""Tài khoản và hồ sơ nhân viên giả, gắn nhau qua user_id."""
	email = "kt949-%s-%s@example.test" % (ten, tag)
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm Brief %s" % ten, "enabled": 1, "send_welcome_email": 0,
		"roles": [{"role": r} for r in ["Employee"] + vai]}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	cty = frappe.defaults.get_global_default("company") or frappe.get_all("Company", pluck="name", limit=1)[0]
	e = frappe.get_doc({"doctype": "Employee", "first_name": "Kiểm Brief %s %s" % (ten, tag), "gender": "Male",
		"date_of_birth": "2000-01-01", "date_of_joining": "2025-01-01", "company": cty, "status": "Active", "user_id": email})
	e.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Employee", e.name))
	return email


def _the_gioi():
	tag = "".join(random.choice(string.ascii_lowercase) for _ in range(6))
	return {"tag": tag, "mkt": _nguoi(tag, "marketing", ["Marketing"]), "ds": _nguoi(tag, "designer", []),
		"khac": _nguoi(tag, "nguoi-khac", []), "gd": _nguoi(tag, "giam-doc", ["Giám đốc"])}


@contextlib.contextmanager
def _theo_vai_cua_ca(w):
	"""Người theo vai, chỉ tìm trong tài khoản của ca: không đọc Marketing hay giám đốc khác trên site. Coi như ngày
	trong tuần để ca chạy thứ Bảy, Chủ nhật vẫn ra cùng kết quả (v1421)."""
	with um.patch.object(B, "trong_tuan", lambda d: True), um.patch("vagabond.giao_viec._nguoi_theo_vai", lambda vai: sorted(set(frappe.get_all("Has Role",
		filters={"parenttype": "User", "parent": ["in", [v for k, v in w.items() if k != "tag"]], "role": ["in", list(vai)]}, pluck="parent")))):
		yield


def _tep(tag, so, rieng=1):
	"""Tệp ảnh thật do người đang đăng nhập tải lên, chưa gắn vào đâu."""
	from PIL import Image
	b = io.BytesIO()
	Image.new("RGB", (1080, 1350), (so * 40 % 255, 90, 120)).save(b, "JPEG")
	f = frappe.get_doc({"doctype": "File", "file_name": "kt949-%s-%d.jpg" % (tag, so), "content": b.getvalue(), "is_private": rieng})
	f.insert(ignore_permissions=True)
	nen._DA_TAO.append(("File", f.name))
	return f.name


def _o(tag, **x):
	return json.dumps(dict({"loai": B.L_MXH, "ten": "Brief giả %s" % tag, "co": ["post"], "chu_bat_buoc": "Chữ giả",
		"han": frappe.utils.add_days(frappe.utils.nowdate(), 3)}, **x))


def _dem_that(tag):
	return frappe.db.sql("select count(*), coalesce(sum(ban_luu), 0) from `tab%s` where ten not like %%s" % B.DT, ("%" + tag + "%",))[0]


def _tao(w, tin, khoa="khoa-gia-1", **x):
	with _Doi(w["mkt"]):
		d = B.tao(_o(w["tag"], **x), w["ds"], json.dumps([_tep(w["tag"], 1)]), khoa)
	nen._DA_TAO.append((B.DT, d["name"]))
	return d


@ca("v964 nhân viên vào làm qua hồ sơ nhân sự (không gắn user_id) vẫn chọn và giao brief được; tắt tài khoản thì không")
def _qua_ho_so():
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi as _nguoi_hs
	w = _the_gioi()
	hs, nv, _bp, _ho = _nguoi_hs("BR" + w["tag"][:4], 1)
	nv_cu = frappe.db.get_value("Employee", {"user_id": w["khac"]}, "name")
	frappe.db.set_value("Employee", nv_cu, {"user_id": None, "status": "Inactive"})
	frappe.db.set_value("Employee", nv[0], "user_id", None)
	frappe.db.set_value(hs_m.DT, hs[0], "nguoi_dung", w["khac"])
	goc, da_doc = frappe.db.sql, []

	def ghi(*a, **k):
		kq = goc(*a, **k)
		da_doc.extend(r.get("user") for r in kq if isinstance(r, dict))
		return kq
	with um.patch.object(frappe.db, "sql", ghi):
		chon = [r["user"] for r in B._nguoi_chon([w["khac"], w["ds"]])]
		B._kiem_nguoi_lam(w["khac"])
	la("truy vấn chỉ đọc người được hỏi, không đọc người khác trong ca", set(da_doc) - {None}, {w["khac"], w["ds"]})
	la("có đúng một dòng, người gắn user_id vẫn có", (chon.count(w["khac"]), chon.count(w["ds"])), (1, 1))
	frappe.db.set_value("User", w["khac"], "enabled", 0)
	dung("tắt tài khoản", not B._nguoi_chon([w["khac"]]))


@ca("v949 brief mạng xã hội: giao, nhận, nộp, ghim góp ý, trả lại, nộp lại, duyệt, tạo bài đăng; designer không vai chỉ thấy brief của mình")
def _mang_xa_hoi():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		with _Doi(w["ds"]):
			_nem("designer không lập được brief", lambda: B.tao(_o(w["tag"]), w["ds"], "[]", "khoa-gia-0"), frappe.PermissionError)
			dung("chưa được giao thì chưa có ô Brief", not B.co_brief())
		d = _tao(w, tin)
		ma = d["name"]
		la("tin riêng cho designer", tin, [("mkt_brief", [[w["ds"]]])])
		with _Doi(w["mkt"]):
			la("bấm gửi hai lần vẫn một brief", B.tao(_o(w["tag"]), w["ds"], "[]", "khoa-gia-1")["name"], ma)
			_nem("Marketing không nhận việc thay", lambda: B.nhan(ma), frappe.PermissionError)
			_nem("ghi thẳng lên phiếu bị chặn", lambda: frappe.get_doc(B.DT, ma).save(ignore_permissions=True), Exception)
		with _Doi(w["khac"]):
			_nem("người khác không mở được", lambda: B.chi_tiet(ma), frappe.PermissionError)
			_nem("người khác không nộp được", lambda: B.nop(ma, d["ban_luu"], "[]", "https://drive.example/x"), frappe.PermissionError)
			dung("người khác không thấy trong danh sách", ma not in [r["name"] for r in B.danh_sach("tat_ca", tim=w["tag"])["ds"]])
			muon = _tep(w["tag"], 9)
		tep_mau = frappe.get_all("File", filters={"attached_to_doctype": B.DT, "attached_to_name": ma}, pluck="name")[0]
		dung("người khác không đọc được tệp riêng tư", not frappe.has_permission("File", "read", doc=frappe.get_doc("File", tep_mau), user=w["khac"]))
		with _Doi(w["ds"]):
			dung("designer có ô Brief", B.co_brief())
			dung("designer đọc được tệp riêng tư của brief", frappe.has_permission("File", "read", doc=frappe.get_doc("File", tep_mau), user=w["ds"]))
			la("danh sách chỉ có brief của mình", [r["name"] for r in B.danh_sach("mo", tim=w["tag"])["ds"]], [ma])
			la("Việc cần làm có brief mới", [(x["ma"], x["nhom"]) for x in B.viec(w["ds"], ["Employee"], [ma])], [(ma, "Brief thiết kế mới")])
			d = B.nhan(ma)
			la("đang làm", d["trang_thai"], B.TT_LAM)
			_nem("không mượn được tệp người khác", lambda: B.nop(ma, d["ban_luu"], json.dumps([muon])), frappe.ValidationError)
			cu = d["ban_luu"]
			tep_nop = _tep(w["tag"], 2)
			d = B.nop(ma, cu, json.dumps([tep_nop]))
			la("nộp bản 1", (d["trang_thai"], d["vong"]), (B.TT_DUYET, 1))
			la("bấm nộp lần hai không ra bản 2", (B.nop(ma, cu, "[]", "https://drive.example/x").get("xung_dot"), frappe.db.get_value(B.DT, ma, "vong")), (1, 1))
			_nem("designer không tự duyệt", lambda: B.duyet(ma, d["ban_luu"]), frappe.PermissionError)
		la("tin chờ duyệt tới người giao", tin[-1], ("mkt_brief", [[w["mkt"]]]))
		with _Doi(w["mkt"]):
			anh = [t for t in d["tep"] if t["vong"] == 1][0]["ma"]
			d = B.gop_y(ma, 1, "Sáng hơn", anh, 25, 50.5)
			d = B.gop_y(ma, 1, "Chữ to hơn")
			la("góp ý đánh số, có toạ độ", [(g["so"], g["x"], g["y"], bool(g["tep"])) for g in d["gop_y"]], [(1, 25.0, 50.5, True), (2, 0.0, 0.0, False)])
			d = B.tra_lai(ma, d["ban_luu"])
			la("cần sửa", d["trang_thai"], B.TT_SUA)
		with _Doi(w["ds"]):
			d = B.danh_dau(ma, d["gop_y"][0]["ma"], 1)
			d = B.nop(ma, d["ban_luu"], json.dumps([_tep(w["tag"], 3)]))
			la("bản 2, góp ý 1 sửa ở bản 2", (d["vong"], [g["sua_vong"] for g in d["gop_y"]]), (2, [2, 0]))
		with _Doi(w["mkt"]):
			d = B.gop_y(ma, 2, "Góp ý mới")
			la("số góp ý chạy liền qua các bản", [g["so"] for g in d["gop_y"]], [1, 2, 3])
			d = B.xoa_gop_y(ma, d["gop_y"][2]["ma"])
			la("bỏ góp ý của bản này", [g["so"] for g in d["gop_y"]], [1, 2])
			d = B.duyet(ma, d["ban_luu"])
			la("duyệt xong", (d["trang_thai"], d["quyen"]["tao_bai"]), (B.TT_XONG, True))
			d = B.tao_bai(ma)
			nen._DA_TAO.append(("Vagabond Bai Dang", d["bai_dang"]))
			bai = frappe.get_doc("Vagabond Bai Dang", d["bai_dang"])
			la("bài nháp có đúng ảnh bản cuối, đủ cỡ", [(a.rong, a.cao) for a in bai.anh], [(1080, 1350)])
			la("bấm tạo bài lần hai ra đúng bài đó", B.tao_bai(ma)["bai_dang"], bai.name)
		la("tệp gốc của brief vẫn riêng tư", frappe.db.get_value("File", tep_nop, "is_private"), 1)
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v1314 brief đã duyệt: designer nộp thêm ảnh gốc, bản duyệt không đổi, bài đăng lấy ảnh gốc, bỏ tệp nhầm không mất tệp bản duyệt")
def _anh_goc():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((a[2], k.get("nguoi_giu")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d = _tao(w, tin)
		ma = d["name"]
		with _Doi(w["ds"]):
			B.nhan(ma)
			duyet_file = _tep(w["tag"], 2)
			d = B.nop(ma, B.chi_tiet(ma)["ban_luu"], json.dumps([duyet_file]))
			la("đang chờ duyệt thì chưa nhận tệp gốc", (B.nop_goc(ma, d["ban_luu"], "[]", "https://drive.example/g").get("xung_dot"), len(B.chi_tiet(ma)["tep"])), (1, len(d["tep"])))
		with _Doi(w["mkt"]):
			d = B.duyet(ma, d["ban_luu"])
		moc = lambda: frappe.db.get_value(B.DT, ma, ["trang_thai", "vong", "nguoi_duyet", "duyet_luc"])
		luc, cu = moc(), d["ban_luu"]
		with _Doi(w["khac"]):
			_nem("người ngoài không nộp được", lambda: B.nop_goc(ma, cu, "[]", "https://drive.example/g"), frappe.PermissionError)
			muon = _tep(w["tag"], 9)
		tin.clear()
		with _Doi(w["ds"]):
			la("nộp bản mới vẫn khoá", (B.nop(ma, cu, "[]", "https://drive.example/g").get("xung_dot"), moc()), (1, luc))
			_nem("không mượn được tệp người khác", lambda: B.nop_goc(ma, cu, json.dumps([muon])), frappe.ValidationError)
			g1, g2, trung = _tep(w["tag"], 3), _tep(w["tag"], 4), _tep(w["tag"], 2)
			d = B.nop_goc(ma, cu, json.dumps([g1, g2, trung]))
			goc = [t for t in d["tep"] if t["loai"] == B.T_GOC]
			la("ba tệp gốc vào đúng bản, tệp duyệt còn nguyên", ([t["vong"] for t in goc], [t["ten"] for t in d["tep"] if t["loai"] == B.T_NOP]), ([1, 1, 1], [frappe.db.get_value("File", duyet_file, "file_name")]))
			la("trạng thái, bản, người duyệt, giờ duyệt không đổi", moc(), luc)
			la("bấm nộp lần hai không thêm tệp", (B.nop_goc(ma, cu, "[]", "https://drive.example/g").get("xung_dot"), len(B.chi_tiet(ma)["tep"])), (1, len(d["tep"])))
			la("báo người giao một lần", (len(tin), tin[0][1]), (1, [[w["mkt"]]]))
			url = frappe.db.get_value("File", duyet_file, "file_url")
			la("tệp thứ ba trùng ruột bản duyệt nên chung đường dẫn", goc[2]["url"], url)
			d = B.bo_goc(ma, goc[2]["ma"])
			dung("bỏ tệp trùng: tệp của bản duyệt vẫn mở được", frappe.get_doc("File", duyet_file).get_content())
			d = B.bo_goc(ma, goc[1]["ma"])
			la("bỏ tệp nhầm thì xoá hẳn", (frappe.db.exists("File", g2), len([t for t in d["tep"] if t["loai"] == B.T_GOC])), (None, 1))
			nop_ma = [t["ma"] for t in d["tep"] if t["loai"] == B.T_NOP][0]
			la("không bỏ được bản đã duyệt qua đường này", nop_ma in [t["ma"] for t in B.bo_goc(ma, nop_ma)["tep"]], True)
			dung("người giao đọc được tệp gốc riêng tư", frappe.has_permission("File", "read", doc=frappe.get_doc("File", g1), user=w["mkt"]))
		with _Doi(w["ds"]):
			B.nop_goc(ma, d["ban_luu"], json.dumps([_tep(w["tag"], 5)]))
		with _Doi(w["mkt"]):
			la("ảnh nhỏ ở danh sách vẫn là bản duyệt", [r["anh"] for r in B.danh_sach("tat_ca", tim=w["tag"])["ds"]], [url])
			with um.patch("vagabond.bai_dang.TOI_DA_ANH_BAI", 1):
				d = B.tao_bai(ma)
			nen._DA_TAO.append(("Vagabond Bai Dang", d["bai_dang"]))
			la("bài đăng lấy ảnh gốc vừa đủ chỗ, báo số còn lại", (d["anh_goc"], d["du_anh"], len(frappe.get_doc("Vagabond Bai Dang", d["bai_dang"]).anh)), (1, 1, 1))
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v949 bao bì qua giám đốc, đổi người gỡ quyền người cũ, tự duyệt bị chặn, nhắc hạn đúng người giữ")
def _bao_bi():
	w, tin = _the_gioi(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d = _tao(w, tin, loai=B.L_BAO_BI, dai="24", rong="24", cao="8,5")
		ma = d["name"]
		la("cỡ hộp số lẻ", d["kho_chu"], "Hộp 24 x 24 x 8,5 cm")
		with _Doi(w["ds"]):
			d = B.nhan(ma)
		tin.clear()
		with _Doi(w["mkt"]):
			la("bản cũ trên máy khác không ghi đè", B.sua(ma, 0, _o(w["tag"], loai=B.L_BAO_BI, dai=1, rong=1, cao=1), w["ds"]).get("xung_dot"), 1)
			d = B.sua(ma, d["ban_luu"], _o(w["tag"], loai=B.L_BAO_BI, dai="24", rong="24", cao="8,5"), w["mkt"])
			la("giao lại cho chính Marketing, về Chờ nhận", (d["trang_thai"], d["nguoi_lam"]), (B.TT_CHO_NHAN, w["mkt"]))
		with _Doi(w["ds"]):
			_nem("người cũ hết mở được", lambda: B.chi_tiet(ma), frappe.PermissionError)
			dung("người cũ hết quyền đọc phiếu", not frappe.has_permission(B.DT, "read", doc=ma, user=w["ds"]))
		with _Doi(w["mkt"]):
			d = B.nop(ma, B.nhan(ma)["ban_luu"], "[]", "https://drive.example/hop")
			_nem("người làm có vai Marketing không tự duyệt", lambda: B.duyet(ma, d["ban_luu"]), frappe.PermissionError)
		mkt2 = w["mkt2"] = _nguoi(w["tag"], "marketing-hai", ["Marketing"])
		tin.clear()
		with _Doi(mkt2):
			d = B.duyet(ma, d["ban_luu"])
			la("Marketing duyệt xong chờ giám đốc", d["trang_thai"], B.TT_GD)
			_nem("Marketing không duyệt thay giám đốc", lambda: B.duyet(ma, d["ban_luu"]), frappe.PermissionError)
		la("báo giám đốc", tin[-1], ("bgd_brief_cho_duyet", [[w["gd"]]]))
		dung("Việc cần làm của giám đốc có thiết kế này", ma in json.dumps(B.viec(w["gd"], ["Giám đốc"], [ma]), default=str))
		with _Doi(w["gd"]):
			d = B.duyet(ma, d["ban_luu"])
			la("giám đốc duyệt cuối", (d["trang_thai"], d["quyen"]["tao_bai"]), (B.TT_XONG, False))
		# Nhắc hạn: chỉ xét đúng brief của ca.
		d = _tao(w, tin, "khoa-gia-2")
		frappe.db.set_value(B.DT, d["name"], "han", frappe.utils.add_days(frappe.utils.nowdate(), -2), update_modified=False)
		tin.clear()
		la("nhắc một brief quá hạn", (B.nhac_han([d["name"], ma]), tin), (1, [("mkt_brief", [[w["ds"]]])]))
		# v1421: cuối tuần gửi brief thì người làm chưa bị báo, ngày trong tuần kế nhắc cả brief chưa tới hạn.
		tin.clear()
		with um.patch.object(B, "trong_tuan", lambda d: False):
			cho = _tao(w, tin, "khoa-gia-3")
			la("cuối tuần: brief có thật, chưa báo người làm, lượt nhắc sáng cũng bỏ qua", (cho["trang_thai"], cho["cho_thu_hai"], B.nhac_han([cho["name"]]), tin), (B.TT_CHO_NHAN, 1, 0, []))
		la("thứ Hai báo", (B.nhac_han([cho["name"]]), tin), (1, [("mkt_brief", [[w["ds"]]])]))
		with _Doi(w["mkt"]):
			la("huỷ có lý do", B.huy(d["name"], "Lập nhầm")["trang_thai"], B.TT_HUY)
		la("đã huỷ thì thôi nhắc", B.nhac_han([d["name"]]), 0)
		dung("tin chờ gửi của bước cũ bị bỏ", not B.con_mo("%s|%s" % (d["name"], B.TT_CHO_NHAN)))
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v949 bản vá execute() tích tin brief theo mốc cho nhóm giả, nhóm không mốc giữ nguyên, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va():
	from vagabond import kenh_zalo
	from vagabond.patches import v949_tin_brief as v
	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	moc_mkt, moc_gd = (kenh_zalo.TIN_MOC[m] for m in v.TIN_MOI)
	ten = []
	for i, tn in enumerate((moc_mkt, moc_gd, "kt_kiem_ke_lech")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", idx=900 + i, ten_nhom="Nhóm kiểm 949 số %d" % i, tin_nhan=tn, bat=0, **loc))
		d.name = "KIEM949-" + frappe.generate_hash(length=8)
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
	nhan = [frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten]
	la("tích đúng tin", nhan, ["%s, mkt_brief" % moc_mkt, "%s, bgd_brief_cho_duyet" % moc_gd, "kt_kiem_ke_lech"])
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]), fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
