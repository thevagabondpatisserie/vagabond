"""v889 ca TÍCH HỢP cho bàn giao tài sản (gộp PR #846).

Hỏi điều bản giả không trả lời được: doctype Vagabond Ban Giao Tai San qua đủ validation thật (Link
Employee, Link máy), chỉ tài khoản người nhận bấm Nhận được, chuyển người khác đóng dòng cũ là Đã
chuyển, thu về thiếu món là Trả thiếu và Kế toán xử lý, hồ sơ nhân sự và phiếu nghỉ việc đọc đúng
tài sản đang giữ, Việc cần làm có dòng Nhận tài sản. Người dùng, nhân viên, máy đều GIẢ của ca; mọi
thứ lùi về điểm lưu (nen.py). Không gửi email (cờ vagabond_kiem_that).
"""

import json
import uuid
from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_tri_838 import DIEM, bo_phan_ca


def _nguoi(tag, i):
	"""Một User + Employee giả của ca, gắn nhau qua user_id."""
	email = "kiem889-ts-%s-%d@example.test" % (tag, i)
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm Tài Sản %d" % i, "enabled": 1, "send_welcome_email": 0,
		"roles": [{"role": "Employee"}]}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	cty = frappe.defaults.get_global_default("company") or frappe.get_all("Company", pluck="name", limit=1)[0]
	e = frappe.get_doc({"doctype": "Employee", "first_name": "Nhân viên giả %s %d" % (tag, i), "gender": "Male",
		"date_of_birth": "2000-01-01", "date_of_joining": "2025-01-01", "company": cty, "status": "Active", "user_id": email})
	e.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Employee", e.name))
	return email, e.name


@ca("v889 thật: giao, chỉ đúng người bấm nhận, chuyển người khác đóng dòng cũ, thu về thiếu món, Kế toán xử lý; hồ sơ, nghỉ việc, Việc cần làm đọc đúng; dòng thật giữ nguyên")
def _vong_doi():
	from vagabond import bao_tri as bt
	from vagabond import tai_san_ban_giao as ts

	that = sorted(frappe.get_all(ts.DT, pluck="name", limit_page_length=0))
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:6]
	u1, nv1 = _nguoi(tag, 1)
	u2, nv2 = _nguoi(tag, 2)
	bp = bo_phan_ca()
	anh = "/files/kiem889-ts.jpg"
	try:
		with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None):
			m = bt.luu_may(du_lieu={"ten_may": "Máy ảnh kiểm 889", "loai": "Máy ảnh", "diem": "KIEM838", "bo_phan_dung": bp["quay"],
				"gia_tri": "38.000.000", "so_seri": "SR-GIA-TS"})
			la("máy văn phòng: nhóm, giá trị, không nhắc vệ sinh", (m["nhom"], float(m.get("gia_tri") or 0), m["chu_ky_ngay"]),
				("Thiết bị văn phòng", 38000000.0, 0))
			la("chi tiết máy gợi ý tem nhỏ", bt.chi_tiet(m["name"])["co_tem"], "nho")
			r = ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv1, "mon_kem": "Sạc\n2 pin", "anh_giao_1": anh, "tu": ""}))
			ma1 = r["cho"]["ma"]
			la("dòng Chờ nhận, giá trị lấy từ máy", (frappe.db.get_value(ts.DT, ma1, "trang_thai"), float(frappe.db.get_value(ts.DT, ma1, "gia_tri"))),
				(ts.CHO, 38000000.0))
			loi = ""
			try:
				ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "anh_giao_1": anh}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("đang chờ nhận thì không giao tiếp", "chờ" in loi)
			bi_chan = False
			try:
				ts.nhan(ma=ma1, dong_y=1)
			except frappe.PermissionError:
				bi_chan = True
			dung("quản trị không bấm nhận thay được", bi_chan)
			frappe.set_user(u1)
			viec = ts.viec(u1, set(frappe.get_roles()))
			la("Việc cần làm của người nhận", [(x["loai"], x["ma"], x["nhom"], x["may"]) for x in viec], [("tai_san", ma1, "Nhận tài sản", m["name"])])
			loi = ""
			try:
				ts.nhan(ma=ma1, dong_y=0)
			except frappe.ValidationError as e:
				loi = str(e)
			dung("chưa đồng ý thì không nhận", "cam kết" in loi)
			ts.nhan(ma=ma1, dong_y=1)
			d1 = frappe.db.get_value(ts.DT, ma1, ["trang_thai", "ma_kiem", "phien_ban_cam_ket"], as_dict=True)
			la("người nhận bấm: Đang giữ, có mã kiểm", (d1.trang_thai, len(d1.ma_kiem or ""), d1.phien_ban_cam_ket), (ts.GIU, 9, ts.PHIEN_BAN_CAM_KET))
			bb = ts.bien_ban(ma=ma1)["html"]
			dung("người nhận xem được biên bản", "biên bản bàn giao" in bb.lower() and "38.000.000" in bb)
			# Codex #846: biên bản chốt lúc nhận; Kho đổi số seri sau đó thì biên bản vẫn ghi số cũ.
			frappe.db.set_value(bt.DT_MAY, m["name"], "so_seri", "SR-GIA-DOI", update_modified=False)
			bb2 = ts.bien_ban(ma=ma1)["html"]
			dung("biên bản giữ số seri lúc ký", "SR-GIA-TS" in bb2 and "SR-GIA-DOI" not in bb2)
			# Người đang giữ tự chuyển cho người khác; người mới bấm nhận mới đổi người chịu trách nhiệm.
			loi = ""
			try:
				ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "anh_giao_1": anh, "tu": ""}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("màn mở lúc máy ở Kho, giờ đã có người giữ: chặn", "vừa đổi" in loi)
			r = ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "mon_kem": "Sạc\n2 pin", "anh_giao_1": anh, "tu": ma1}))
			ma2 = r["cho"]["ma"]
			frappe.set_user(u2)
			ts.nhan(ma=ma2, dong_y=1)
			frappe.set_user(goc)
			la("chuyển xong: dòng cũ Đã chuyển, dòng mới Đang giữ", (frappe.db.get_value(ts.DT, ma1, "trang_thai"), frappe.db.get_value(ts.DT, ma2, "trang_thai")),
				(ts.CHUYEN, ts.GIU))
			cua = ts.cua_nhan_vien(nv2)
			la("hồ sơ người mới: đang giữ, tổng giá trị", ([x["ma"] for x in cua["dang_giu"]], cua["tong_gia_tri"]), ([ma2], 38000000.0))
			la("hồ sơ người cũ: không còn giữ", ts.cua_nhan_vien(nv1)["dang_giu"], [])
			la("phiếu nghỉ việc đọc tài sản còn giữ", [x["ma"] for x in ts.con_giu_theo_nv([nv1, nv2]).get(nv2, [])], [ma2])
			la("sổ máy hiện người giữ", ts.dang_mo_theo_may([m["name"]])[m["name"]]["nhan_vien"], nv2)
			loi = ""
			try:
				ts.thu_ve(may=m["name"], du_lieu=frappe.as_json({"ma": ma1, "mon_co": ["2 pin"], "anh_tra": anh}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("Codex #846: màn Thu về mở lúc người cũ giữ thì không ghi vào người mới", "vừa đổi" in loi and
				frappe.db.get_value(ts.DT, ma2, "trang_thai") == ts.GIU)
			ts.thu_ve(may=m["name"], du_lieu=frappe.as_json({"ma": ma2, "mon_co": ["2 pin"], "anh_tra": anh}))
			d2 = frappe.db.get_value(ts.DT, ma2, ["trang_thai", "mon_thieu"], as_dict=True)
			la("thu về thiếu sạc: Trả thiếu", (d2.trang_thai, ts.doc_ds(d2.mon_thieu)), (ts.THIEU, ["Sạc"]))
			la("Kế toán, giám đốc có việc xử lý món thiếu", [x["ma"] for x in ts.viec(goc, {"Accounts Manager"}) if x["ma"] == ma2], [ma2])
			ts.xu_ly_thieu(ma=ma2, ghi_chu="Đã tìm thấy sạc, Kho nhận lại")
			la("xử lý xong hết việc", [x["ma"] for x in ts.viec(goc, {"Accounts Manager"}) if x["ma"] == ma2], [])
			la("máy về Kho", ts.dang_mo_theo_may([m["name"]]), {})
			bi_chan = False
			try:
				frappe.delete_doc(ts.DT, ma2, ignore_permissions=True)
			except frappe.ValidationError:
				bi_chan = True
			dung("Codex #846: không xoá được dòng bàn giao trên Desk", bi_chan and frappe.db.exists(ts.DT, ma2))
	finally:
		frappe.set_user(goc)
	moi = [x for x in frappe.get_all(ts.DT, pluck="name", limit_page_length=0) if x not in (ma1, ma2)]
	la("dòng bàn giao thật giữ nguyên", sorted(moi), that)


@ca("v1318 thật: Employee để trống user_id như trên app thì ô Người nhận vẫn có người theo hồ sơ nhân sự; tài khoản web tự nhận, xem được biên bản; người khoá tài khoản, đã nghỉ không chọn được; chuông chấm công và nhắc phiếu thưởng tìm đúng người")
def _khong_user_id():
	from vagabond import bao_cham_cong, bao_tri as bt, ho_so_nhan_su as hs_m, tai_san_ban_giao as ts, ttnb_thuong
	from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi as _ho_so
	from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk

	goc = frappe.session.user
	hs, nv, _bp, _ho = _ho_so("TS" + uuid.uuid4().hex[:5], 5)
	tk = [_tk("ts%d-1317" % i, []) for i in range(5)]
	# Hai nhân viên cuối dùng chung một tài khoản: việc giao cho ai trong hai người cũng phải nhận được.
	tk[4] = tk[3]
	for h, u in zip(hs, tk):
		frappe.db.set_value(hs_m.DT, h, "nguoi_dung", u)
	frappe.db.set_value("User", tk[0], "user_type", "Website User")
	frappe.db.set_value("User", tk[1], "enabled", 0)
	frappe.db.set_value("Employee", nv[2], "status", "Inactive")
	la("Nhân viên không gắn tài khoản, như trên app", [frappe.db.get_value("Employee", x, "user_id") for x in nv], [None] * 5)
	la("ô Người nhận", sorted(x["ma"] for x in ts.ds_nhan_vien() if x["ma"] in nv), sorted([nv[0], nv[3], nv[4]]))
	la("đứng tên tài khoản", [hs_m.nv_cua_tk(tk[0]), hs_m.nv_cua_tk(tk[1]), hs_m.nv_cua_tk(tk[2]), sorted(hs_m.nv_cua_tk(tk[3])), hs_m.nv_cua_tk("")],
		[[nv[0]], [], [], sorted(nv[3:]), []])

	def loi(ham, *a, **k):
		try:
			ham(*a, **k)
		except (frappe.ValidationError, frappe.PermissionError) as e:
			return str(e)
		return ""
	anh, bp = "/files/kiem1317-ts.jpg", bo_phan_ca()
	giao = lambda n, tu="": frappe.as_json({"nhan_vien": n, "mon_kem": "Adapter", "anh_giao_1": anh, "tu": tu})  # noqa: E731
	try:
		with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None):
			may = [bt.luu_may(du_lieu={"ten_may": "Cân kiểm 1317 %d" % i, "loai": "Cân điện tử", "diem": "KIEM838", "bo_phan_dung": bp["quay"],
				"gia_tri": "1.000.000"})["name"] for i in range(2)]
			dung("tài khoản khoá thì không giao", "đang bật" in loi(ts.ban_giao, may=may[0], du_lieu=giao(nv[1])))
			dung("người đã nghỉ thì không giao", "Không thấy nhân viên" in loi(ts.ban_giao, may=may[0], du_lieu=giao(nv[2])))
			ma = ts.ban_giao(may=may[0], du_lieu=giao(nv[0]))["cho"]["ma"]
			la("giao đúng tài khoản", frappe.db.get_value(ts.DT, ma, "nguoi_nhan"), tk[0])
			ma2 = ts.ban_giao(may=may[1], du_lieu=giao(nv[4]))["cho"]["ma"]
			frappe.set_user(tk[3])
			dung("người khác không nhận thay", "chính người được giao" in loi(ts.nhan, ma=ma, dong_y=1))
			la("chung tài khoản: thấy việc của cả hai", [x["ma"] for x in ts.cua_toi()["cho_nhan"]], [ma2])
			ts.nhan(ma=ma2, dong_y=1)
			frappe.set_user(tk[0])
			kq = ts.cua_toi()
			la("tài khoản web thấy đúng máy chờ mình", ([x["ma"] for x in kq["cho_nhan"]], kq["xem_may"]), ([ma], 0))
			ts.nhan(ma=ma, dong_y=1)
			dung("tự nhận, xem được biên bản", "biên bản bàn giao" in ts.bien_ban(ma=ma)["html"].lower())
			dung("không xem biên bản của người khác", "Chỉ người nhận" in loi(ts.bien_ban, ma=ma2))
			dung("tài khoản web không giao, không mở sổ máy", loi(ts.ds_nhan_vien) and loi(bt.chi_tiet, may[0]))
			frappe.set_user("Guest")
			dung("khách không vào được", loi(ts.cua_toi) and loi(ts.nhan, ma=ma, dong_y=1))
			frappe.set_user(goc)
			la("người giữ", [frappe.db.get_value(ts.DT, x, ["nhan_vien", "trang_thai"]) for x in (ma, ma2)], [(nv[0], ts.GIU), (nv[4], ts.GIU)])
			# Đổi tài khoản trên hồ sơ sau khi giao: tài khoản cũ không còn đứng tên thì không nhận được.
			ts.thu_ve(may=may[0], du_lieu=frappe.as_json({"ma": ma, "mon_co": ["Adapter"], "anh_tra": anh}))
			ma3 = ts.ban_giao(may=may[0], du_lieu=giao(nv[0]))["cho"]["ma"]
			frappe.db.set_value(hs_m.DT, hs[0], "nguoi_dung", None)
			frappe.set_user(tk[0])
			dung("tài khoản không còn đứng tên", loi(ts.nhan, ma=ma3, dong_y=1) and frappe.db.get_value(ts.DT, ma3, "trang_thai") == ts.CHO)
			# Tài khoản chung vẫn đứng tên người kia nhưng không còn đứng tên người được giao: cũng không nhận được.
			frappe.set_user(goc)
			ts.thu_ve(may=may[1], du_lieu=frappe.as_json({"ma": ma2, "mon_co": ["Adapter"], "anh_tra": anh}))
			ma4 = ts.ban_giao(may=may[1], du_lieu=giao(nv[4]))["cho"]["ma"]
			frappe.db.set_value(hs_m.DT, hs[4], "nguoi_dung", None)
			frappe.set_user(tk[3])
			dung("tài khoản chung thôi đứng tên người được giao", "không còn gắn" in loi(ts.nhan, ma=ma4, dong_y=1))
	finally:
		frappe.set_user(goc)
	dong = [frappe._dict(name="d", nhan_vien=nv[3], bo_phan="BP-GIA-1317", diem="")]
	with patch.object(bao_cham_cong, "_giam_doc", lambda: set()):
		la("chuông quên chấm tới đúng nhân viên", list(bao_cham_cong.chuong_theo_nguoi({}, dong, lambda rs: {"so": len(rs)}, lambda rs: {})), [tk[3]])
	phieu = frappe._dict(name="KIEM-1317", nguoi_tao=tk[3], ngay_su_kien="2001-03-05", cac_khoan=[frappe._dict(nhan_vien=nv[3], noi_dung="Người lập")])
	dung("phiếu thưởng nhắc người lập có tên trong danh sách", "Người lập phiếu có tên trong danh sách thưởng" in ttnb_thuong.nhac(phieu))
	phieu.nguoi_tao = goc
	dung("người khác lập thì không nhắc", "Người lập phiếu có tên trong danh sách thưởng" not in ttnb_thuong.nhac(phieu))


def _cau(fn, loai=frappe.ValidationError):
	try:
		fn()
	except loai as e:
		return str(e) or "chặn"
	return ""


@ca("v1319 thật: Kho sửa bài thì máy cùng model, bước vệ sinh và màn nhận cùng đổi; mở bản cũ không ghi đè; tài khoản web đọc được trước và sau khi nhận, không sửa được")
def _huong_dan():
	from vagabond import bao_tri as bt, ho_so_nhan_su as hs_m, tai_san_ban_giao as ts
	from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi as _ho_so
	from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk

	goc = frappe.session.user
	hs, nv, _bp, _ho = _ho_so("HD" + uuid.uuid4().hex[:5], 1)
	u = _tk("hd-1318", [])
	frappe.db.set_value(hs_m.DT, hs[0], "nguoi_dung", u)
	frappe.db.set_value("User", u, "user_type", "Website User")
	anh, bp = "/files/kiem1318-hd.jpg", bo_phan_ca()
	model = "ALC-" + uuid.uuid4().hex[:6]
	khai = {"ten_may": "Cân kiểm 1318", "hang": "Vibra", "model": model, "loai": "Cân điện tử", "diem": "KIEM838", "bo_phan_dung": bp["quay"]}
	doc_ = lambda m: json.loads(json.dumps(m["huong_dan"]))  # noqa: E731
	try:
		with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None):
			m = bt.luu_may(du_lieu=khai)
			hai = bt.luu_may(du_lieu=dict(khai, ten_may="Cân kiểm 1318 hai"))
			khac = bt.luu_may(du_lieu=dict(khai, ten_may="Cân kiểm 1318 khác", model=model + "K"))
			la("bài soạn sẵn", [x["k"] for x in m["huong_dan"]], ["dem", "dau_ca", "ve_sinh"])
			bai = doc_(m)
			bai[2]["buoc"] = [{"ten": "Lau khô", "anh": anh, "anh_ban": anh, "dau": [{"x": 40, "y": 60, "chu": "Góc này"}]}]
			d = bt.luu_huong_dan(name=m["name"], du_lieu=frappe.as_json(bai), ban=m["huong_dan_ban"])
			la("sửa xong", (d["huong_dan"][2]["buoc"][0]["anh_ban"], d["buoc"], d["huong_dan"][:2]), (anh, ["Lau khô."], m["huong_dan"][:2]))
			la("máy cùng model dùng chung, model khác thì không", (bt.chi_tiet(hai["name"])["buoc"], bt.chi_tiet(khac["name"])["buoc"]), (["Lau khô."], khac["buoc"]))
			loi = _cau(lambda: bt.luu_huong_dan(name=hai["name"], du_lieu=frappe.as_json(bai), ban=hai["huong_dan_ban"]))
			dung("người mở bản cũ không ghi đè: " + loi, "Có người vừa sửa" in loi)
			dai = doc_(d)
			dai[0]["ten"] = "a" * 61
			loi = _cau(lambda: bt.luu_huong_dan(name=m["name"], du_lieu=frappe.as_json(dai), ban=d["huong_dan_ban"]))
			dung("dài quá thì báo, không cắt: " + loi, "dài quá 60 chữ" in loi)
			bt.luu_may(du_lieu=dict(khai, ten_may="Cân kiểm 1318 b"), name=m["name"])
			la("sửa máy không mất hướng dẫn", bt.chi_tiet(m["name"])["buoc"], ["Lau khô."])
			ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv[0], "mon_kem": "", "anh_giao_1": anh, "tu": ""}))
			frappe.set_user(u)
			la("người nhận đọc được", ts.cua_toi()["cho_nhan"][0]["huong_dan"], d["huong_dan"])
			dung("người nhận không sửa được", _cau(lambda: bt.luu_huong_dan(name=m["name"], du_lieu="[]", ban=d["huong_dan_ban"]), frappe.PermissionError))
			ts.nhan(ma=ts.cua_toi()["cho_nhan"][0]["ma"], dong_y=1)
			la("nhận rồi vẫn đọc lại được", ts.cua_toi()["dang_giu"][0]["huong_dan"], d["huong_dan"])
			frappe.set_user(goc)
			hai2 = bt.chi_tiet(hai["name"])
			bai = doc_(hai2)
			bai[2]["buoc"][0]["ten"] = "Lau ẩm"
			bt.luu_huong_dan(name=hai["name"], du_lieu=frappe.as_json(bai), ban=hai2["huong_dan_ban"])
			la("sửa từ máy kia thì bản mới nhất thắng", bt.chi_tiet(m["name"])["buoc"], ["Lau ẩm."])
			bt.luu_huong_dan(name=m["name"], du_lieu="[]", ban=bt.chi_tiet(m["name"])["huong_dan_ban"])
			la("bỏ hết bài", bt.chi_tiet(hai["name"])["huong_dan"], [])
			# QA PR 1380: đổi loại không kéo theo bài cũ; đổi model rồi lưu bài mới không làm mất bài của model cũ.
			doi = lambda m, **k: bt.luu_may(du_lieu=dict(khai, **k), name=m["name"])  # noqa: E731
			for co_model in ("", model + "T"):
				tu = bt.luu_may(du_lieu=dict(khai, hang="HÃNG GIẢ", ten_may="Tủ kiểm 1318", loai="Tủ mát", model=co_model))
				bai = doc_(tu)
				bai[0]["buoc"][0]["anh"] = anh
				luu = bt.luu_huong_dan(name=tu["name"], du_lieu=frappe.as_json(bai), ban=tu["huong_dan_ban"])
				dong = doi(tu, hang="HÃNG GIẢ", ten_may="Tủ kiểm 1318", loai="Tủ đông", model=co_model)
				chu = json.dumps(dong["huong_dan"], ensure_ascii=False)
				la("tủ đông hiện đúng độ lạnh", ("-18 độ" in chu, "2 tới 4 độ" in chu), (True, False))
				loi = _cau(lambda: bt.luu_huong_dan(name=tu["name"], du_lieu=frappe.as_json(bai), ban=luu["huong_dan_ban"]))
				dung("nháp bài tủ mát không lưu vào tủ đông: " + loi, "Có người vừa sửa" in loi)
			a, b = (bt.luu_may(du_lieu=dict(khai, ten_may="Cân " + c, model=model + "X")) for c in "ab")
			bai = doc_(a)
			bai[0]["ten"] = "Bài của X"
			bt.luu_huong_dan(name=a["name"], du_lieu=frappe.as_json(bai), ban=a["huong_dan_ban"])
			y = doi(a, ten_may="Cân a", model=model + "Y")
			bai[0]["ten"] = "Bài của Y"
			bt.luu_huong_dan(name=a["name"], du_lieu=frappe.as_json(bai), ban=y["huong_dan_ban"])
			la("hai model hai bản", [bt.chi_tiet(m["name"])["huong_dan"][0]["ten"] for m in (a, b)], ["Bài của Y", "Bài của X"])
			# Codex PR 1380: đang sửa bài soạn sẵn của V thì máy đổi sang Z, hai model cùng bài sẵn: không ghi nhầm sang Z.
			c = bt.luu_may(du_lieu=dict(khai, ten_may="Cân c", model=model + "V"))
			z = doi(c, ten_may="Cân c", model=model + "Z")
			la("hai model cùng bài soạn sẵn", z["huong_dan"], c["huong_dan"])
			loi = _cau(lambda: bt.luu_huong_dan(name=c["name"], du_lieu=frappe.as_json(bai), ban=c["huong_dan_ban"]))
			dung("nháp của model cũ không lưu vào model mới: " + loi, "Có người vừa sửa" in loi)
			dung("không ghi tay trên Desk", "chỉ sửa trên app" in _cau(lambda: frappe.get_last_doc(bt.DT_HD).save(ignore_permissions=True)))
	finally:
		frappe.set_user(goc)
