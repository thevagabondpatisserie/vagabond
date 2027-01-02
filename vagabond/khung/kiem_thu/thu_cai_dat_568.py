# -*- coding: utf-8 -*-
"""v568: bố cục trang Cài đặt Vagabond.

Anh Việt 04/10/2026, kèm hai ảnh trang Cài đặt: *"những phần mã code ở đầu
này có ẩn đi hay thu gọn lại được không? Chữ hướng dẫn thì không có dấu
tiếng Việt. Quy hoạch lại ... sao cho khoa học nhất, logic nhất"*.

Vì sao mười một ô mã nằm chình ình ở ĐẦU trang: chúng là trường tự thêm
(Custom Field) khai trong mã nguồn mà không có `insert_after`, và Frappe đặt
mọi trường tự thêm không có neo lên đầu form. Cái bẫy thứ hai nằm ngay trong
cách Frappe xếp: một MỤC tự thêm neo vào mục cuối của một tab sẽ trôi sang
ĐẦU tab kế tiếp, vì phép dò điểm chèn của Frappe đi qua Tab Break mà không
dừng. Nhìn danh sách trường trong tệp JSON thì không thấy được hai lỗi này.

Nên ca kiểm ở đây CHẠY LẠI đúng phép xếp `Meta.sort_fields` của Frappe v16
(frappe/model/meta.py) trên tệp JSON thật cộng mọi khai `TRUONG_MOI` của
Vagabond Settings trong repo, rồi kiểm từng trường rơi vào đúng tab, đúng mục.
"""

import io
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JSON_CD = os.path.join(GOI, "vagabond", "doctype", "vagabond_settings", "vagabond_settings.json")
# v570: phép thuần dời sang tệp dùng chung cho cả Desk và app.
JS_CD = os.path.join(GOI, "public", "js", "cai_dat_loi_chung.js")
JS_DESK = os.path.join(GOI, "vagabond", "doctype", "vagabond_settings", "vagabond_settings.js")

TAB = [
	("tab_ban_hang", "Bán hàng & thanh toán"),
	("tab_ke_toan", "Hoá đơn & kế toán"),
	("tab_giao_hang", "Giao hàng"),
	("tab_khach_hang", "Khách hàng & điểm"),
	("tab_tin_nhan", "Tin nhắn & cảnh báo"),
	("tab_web", "Web & quảng cáo"),
	("tab_thiet_bi", "Thiết bị & trợ lý"),
	# v646: tab Tự động hoá, bảng việc máy soạn sẵn (viec_tu_dong.py).
	("tab_tu_dong_hoa", "Tự động hoá"),
	("tab_du_lieu_app", "Dữ liệu app tự ghi"),
]

# Mười một ô mã máy tự ghi (cộng ô xác nhận HĐĐT quá hạn vốn ẩn sẵn) phải nằm
# trong mục thu gọn "Xem dữ liệu gốc", không bao giờ lộ ở đầu trang nữa.
O_MA = [
	"vgb_tai_khoan_nhan", "vgb_diem_ban", "vgb_pt_thanh_toan_ds", "vgb_quyen_bo_mon",
	"vgb_mau_in_quay", "vgb_may_in", "vgb_can_tem", "vgb_pancake_nhip", "vgb_hddt_quay",
	"vgb_kpi_cau_hinh", "vgb_kho_sap", "vgb_nhap_khach_tien_do", "vgb_hddt_xac_nhan_qua_han",
]


def _json():
	return json.load(io.open(JSON_CD, encoding="utf-8"))


def _truong_tu_them():
	"""Mọi trường tự thêm của Vagabond Settings khai trong repo."""
	from vagabond import hach_toan_kho, minvoice_tep, o_cai_dat, qua_tang_hoa_don, sepay, tai_khoan
	from vagabond import tra_truoc_khach
	# v638: cờ tạm không ghi tiền đơn web đã trả lên Pancake (mục OnePay).
	from vagabond import thanh_toan_web
	# v638: mục Hoa hồng giới thiệu (công tắc, hai %) ở tab Bán hàng & thanh toán.
	from vagabond import gioi_thieu
	# v662: ô Miễn phí giao đơn giao của quầy (WEBORDER), neo sau ô Miễn phí giao đơn web.
	from vagabond import don_quay
	# v664: ô Google Analytics ID, neo sau ô Meta Pixel ID.
	from vagabond import do_luong_ga
	# v668: mục Gợi ý mua thêm, neo sau ô Tắt miễn phí giao đơn giao của quầy.
	from vagabond import goi_y_mua
	# v674: mục Chi phí quảng cáo Meta, neo sau ô Phiên bản Graph API.
	from vagabond import quang_cao_meta
	# v762: Gửi đơn thật về Meta (sau Chi phí quảng cáo Meta), mã sửa ngân sách (sau nó).
	from vagabond import meta_don_that, quang_cao_meta_gio, thue_ban_ra
	# v684: mã mẫu ZNS xác nhận đơn đặt bánh trên web, neo sau mã mẫu OTP.
	from vagabond import hoi_truoc_giao_thuan, tin_giao_web, tin_xac_nhan_don
	# v805: bản tin sáng Telegram cho giám đốc, sau mã sửa ngân sách.
	from vagabond import bao_cao_sang_meta
	# v818: chế độ quy tắc cơ hội bán hàng (#760), sau bản tin sáng.
	from vagabond import co_hoi
	# v1127: ô hệ thống ghi lượt đọc đánh giá Google.
	from vagabond import danh_gia_google
	# v1250: đề xuất bài của tuần, trạng thái đọc bình luận mạng xã hội.
	from vagabond import binh_luan, de_xuat_tuan
	# v1134: ngày bật máy tự ghi sản xuất, cuối mục Hạch toán kho.
	from vagabond import may_ghi_sx
	# v1266: hai ngày hạch toán bán hàng 2027, sau may_ghi_sx.
	from vagabond import hach_toan_ban

	ra = []
	for m in (o_cai_dat, tai_khoan, hach_toan_kho, minvoice_tep, sepay, qua_tang_hoa_don, tra_truoc_khach, thanh_toan_web,
			gioi_thieu, don_quay, do_luong_ga, goi_y_mua, quang_cao_meta, meta_don_that, quang_cao_meta_gio, thue_ban_ra, tin_xac_nhan_don, tin_giao_web, hoi_truoc_giao_thuan,
			bao_cao_sang_meta, co_hoi, danh_gia_google, de_xuat_tuan, binh_luan, may_ghi_sx, hach_toan_ban):
		for f in m.TRUONG_MOI.get("Vagabond Settings", []):
			ra.append(dict(f))
	return ra


def _xep(chuan, tu_them):
	"""Chép lại Meta.sort_fields của Frappe v16 khi KHÔNG có field_order tuỳ chỉnh."""
	kieu = {f["fieldname"]: f["fieldtype"] for f in chuan + tu_them}
	thu_tu = [f["fieldname"] for f in chuan]
	chen = {}
	for f in tu_them:
		dich = f.get("insert_after")
		if not dich:
			thu_tu.insert(0, f["fieldname"])
			continue
		goc = dich
		if f["fieldtype"] in ("Section Break", "Column Break") and dich in thu_tu:
			for x in thu_tu[thu_tu.index(dich) + 1:]:
				if kieu[x] == "Section Break" or kieu[x] == kieu[goc]:
					break
				dich = x
		elif f["fieldtype"] == "Tab Break" and dich in thu_tu:
			for x in thu_tu[thu_tu.index(dich) + 1:]:
				if kieu[x] == "Tab Break":
					break
				dich = x
		chen.setdefault(dich, []).append(f["fieldname"])
	lai = True
	while lai:
		lai = False
		for k in list(chen):
			if k not in thu_tu:
				continue
			i = thu_tu.index(k)
			for ten in chen.pop(k):
				i += 1
				thu_tu.insert(i, ten)
			lai = True
	for v in chen.values():
		thu_tu.extend(v)
	return thu_tu, kieu


def _vi_tri():
	"""fieldname -> (tab, mục) sau khi Frappe xếp xong."""
	d = _json()
	thu_tu, kieu = _xep(d["fields"], _truong_tu_them())
	ra, tab, muc = {}, None, None
	for fn in thu_tu:
		if kieu[fn] == "Tab Break":
			tab, muc = fn, None
		elif kieu[fn] == "Section Break":
			muc = fn
		ra[fn] = (tab, muc)
	return ra, thu_tu


@ca("cài đặt v568: trang mở đầu bằng tab, đủ chín tab đúng thứ tự")
def _():
	d = _json()
	la("trường đầu là tab", d["fields"][0]["fieldtype"], "Tab Break")
	tabs = [(f["fieldname"], f["label"]) for f in d["fields"] if f["fieldtype"] == "Tab Break"]
	la("chín tab", tabs, TAB)
	la("field_order khớp danh sách trường", d["field_order"], [f["fieldname"] for f in d["fields"]])
	dung("mốc modified đã đẩy lên để site nạp lại bố cục", d["modified"] >= "2026-10-04")


@ca("cài đặt v568: KHÔNG trường nào, kể cả trường tự thêm, nằm trên tab đầu tiên")
def _():
	vt, thu_tu = _vi_tri()
	la("trường đầu sau khi Frappe xếp", thu_tu[0], "tab_ban_hang")
	lot = [fn for fn, (t, _m) in vt.items() if t is None]
	la("trường lọt lên đầu trang", lot, [])


@ca("cài đặt v568: mười ba ô mã máy tự ghi nằm trong mục thu gọn Xem dữ liệu gốc")
def _():
	vt, _ = _vi_tri()
	for fn in O_MA:
		la(fn, vt.get(fn), ("tab_du_lieu_app", "sec_du_lieu_goc"))
	muc = {f["fieldname"]: f for f in _json()["fields"]}
	la("mục dữ liệu gốc thu gọn sẵn", muc["sec_du_lieu_goc"].get("collapsible"), 1)
	la("ô tóm tắt nằm ở tab Dữ liệu app tự ghi", vt["html_du_lieu_app"], ("tab_du_lieu_app", "sec_tom_tat_app"))


@ca("cài đặt v568: mục tự thêm về đúng tab, không trôi sang đầu tab kế tiếp")
def _():
	vt, _ = _vi_tri()
	mong = {
		"khoa_so_ngay": ("tab_ke_toan", "sec_khoa_so"),
		"khoa_so_den": ("tab_ke_toan", "sec_khoa_so"),
		"sepay_bat": ("tab_ke_toan", "sec_sepay"),
		"sepay_chua_map": ("tab_ke_toan", "sec_sepay"),
		"minvoice_pdf_bat": ("tab_ke_toan", "sec_minvoice_pdf"),
		"vgb_ban_tru_kho_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_sx_621_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_may_ghi_sx_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_dung_chuyen_quay": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_sx_theo_giay_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_tach_doanh_thu_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"vgb_phai_thu_kenh_tu": ("tab_ke_toan", "vgb_sec_hach_toan_kho"),
		"tk_chi_phi_qua_tang": ("tab_ke_toan", "sec_qua_tang"),
		# v615: ô tài khoản Giám đốc thu hộ có mục riêng, không lẫn vào mục hàng biếu tặng.
		"tk_gd_thu_ho": ("tab_ke_toan", "sec_tra_truoc_khach"),
		"tk_nh_ca_nhan_gd": ("tab_ke_toan", "sec_tra_truoc_khach"),
		"tu_ghi_so_bat": ("tab_ban_hang", "sec_vgb_tu_dong"),
		"tu_ghi_so_nhat_ky": ("tab_ban_hang", "sec_vgb_tu_dong"),
		# Ô cũ từng bị mục Hạch toán kho chen ngang và kéo đi:
		"hang_tang_xuat_kho_that": ("tab_ban_hang", "sec_vgb_tu_dong"),
		# v638: mục riêng ngay sau Tự động hoá bán hàng, không trôi sang VietQR.
		"vgb_gt_bat": ("tab_ban_hang", "vgb_sec_gioi_thieu"),
		"vgb_gt_pt_tai_ban": ("tab_ban_hang", "vgb_sec_gioi_thieu"),
		"ngan_hang_bin": ("tab_ban_hang", "sec_tt"),
		"email_canh_bao": ("tab_tin_nhan", "sec_gui_thu"),
		"minvoice_mau_lien_ket": ("tab_ke_toan", "sec_minvoice"),
		"tk_hoan_tien": ("tab_ke_toan", "sec_hoan_tien"),
		# Mục cuối tab Hoá đơn & kế toán phải còn là của nó, không bị mục tự thêm đè lên.
		"tk_ton_btp_cap1": ("tab_ke_toan", "sec_btp_1552"),
	}
	for fn, v in mong.items():
		la(fn, vt.get(fn), v)


@ca("cài đặt v568: mọi neo insert_after của trường tự thêm đều trỏ vào trường có thật")
def _():
	co = {f["fieldname"] for f in _json()["fields"]} | {f["fieldname"] for f in _truong_tu_them()}
	for f in _truong_tu_them():
		dung("%s neo vào %s" % (f["fieldname"], f.get("insert_after")), f.get("insert_after") in co)


@ca("cài đặt v568: bảng trường tự thêm của ca kiểm không sót module nào trong repo")
def _():
	# Ai thêm khai TRUONG_MOI cho Vagabond Settings ở module mới mà quên thêm vào
	# _truong_tu_them thì ca này đỏ, để phép xếp ở trên không kiểm thiếu.
	co = set()
	for ten in os.listdir(GOI):
		if not ten.endswith(".py"):
			continue
		s = io.open(os.path.join(GOI, ten), encoding="utf-8").read()
		if re.search(r"""["']Vagabond Settings["']\s*:\s*\[""", s):
			co.add(ten[:-3])
	la("các module khai trường tự thêm", sorted(co),
		sorted(["o_cai_dat", "tai_khoan", "hach_toan_kho", "minvoice_tep", "sepay", "qua_tang_hoa_don",
			"tra_truoc_khach", "thanh_toan_web", "gioi_thieu", "don_quay", "do_luong_ga", "goi_y_mua", "quang_cao_meta", "meta_don_that", "quang_cao_meta_gio", "thue_ban_ra",
			"tin_xac_nhan_don", "tin_giao_web", "hoi_truoc_giao_thuan", "bao_cao_sang_meta", "co_hoi", "danh_gia_google", "de_xuat_tuan", "binh_luan", "may_ghi_sx", "hach_toan_ban"]))


@ca("cài đặt v568: mọi nhãn và mô tả là tiếng Việt có dấu, không còn số issue trong nhãn")
def _():
	# Dò những từ tiếng Việt hay gặp nhất mà viết thiếu dấu. Tên riêng như
	# Pancake, Ahamove, WhatsApp thì không có dấu là đúng nên không nằm trong danh sách.
	khong_dau = re.compile(
		r"\b(Dia chi|So dien thoai|khong|duoc|cua|tai khoan|ngan hang|thanh toan|hoa don|bao nhieu|"
		r"de trong|Ban kinh|Toc do|Phut|Diem|nguoi|Ten chu|Ma mau|chuyen khoan|may chu|may tu|tu sinh|"
		r"Vi do|Kinh do|cua hang|Thong bao|Han diem|Lan hu|Da chay|Manh ten|Do phan giai|Khoa rieng)\b",
		re.I)
	for f in _json()["fields"]:
		for o in ("label", "description"):
			v = f.get(o) or ""
			dung("%s.%s còn chữ không dấu: %r" % (f["fieldname"], o, v[:60]), not khong_dau.search(v))
			dung("%s.%s không mang số issue/phiên bản" % (f["fieldname"], o), not re.search(r"\((#\d+|v\d+)\)", v))
	for f in _truong_tu_them():
		dung("%s: nhãn không mang số phiên bản" % f["fieldname"], not re.search(r"\((#\d+|v\d+)\)", f.get("label") or ""))


@ca("cài đặt v568: chip chọn Cách tính hạn điểm lưu đúng giá trị cũ của ô Chọn")
def _():
	d = {f["fieldname"]: f for f in _json()["fields"]}
	cu = [x for x in d["diem_chu_ky"]["options"].split("\n") if x]
	ra = subprocess.check_output(
		["node", "-e",
		 "global.frappe={ui:{form:{on(){}}}};var V=require(process.argv[1]);"
		 "console.log(JSON.stringify({chon:V.NHAN_CHON.diem_chu_ky.map(p=>p[0]),kn:V.KET_NOI}))", JS_CD],
		universal_newlines=True)
	v = json.loads(ra)
	la("giá trị chip trùng tuyệt đối giá trị ô Chọn", v["chon"], cu)
	# Chip tình trạng nhảy tới ô và mục có thật trên trang.
	vt, _ = _vi_tri()
	for k in v["kn"]:
		dung("%s: ô nhảy tới có thật" % k["ten"], k["toi"] in vt)
		dung("%s: mục có thật" % k["ten"], k["muc"] in vt)
		for f in (k.get("can") or []) + sum(k.get("canMot") or [], []) + ([k["bat"]] if k.get("bat") else []):
			dung("%s: ô %s có thật" % (k["ten"], f), f in vt)


@ca("cài đặt v568: không đổi tên trường nào, giá trị đang lưu giữ nguyên")
def _():
	# Bố cục mới chỉ thêm tab, mục và một ô tóm tắt; không bỏ, không đổi tên ô
	# nào đang chứa dữ liệu.
	d = _json()
	ten = {f["fieldname"] for f in d["fields"]}
	can_co = {
		"goong_api_key", "minvoice_password", "zalo_nhom", "zalo_chat_moi", "diem_chu_ky", "ngan_hang_bin",
		"email_da_cuu_su_co_1608", "qz_chung_thu", "tk_ton_btp_cap2", "webhook_don_web", "meta_capi_token",
		"push_khoa_rieng", "minvoice_mau_lien_ket", "kho_hang_huy", "tro_ly_luot_thang", "link_app",
	}
	la("ô cũ còn đủ", sorted(can_co - ten), [])
	moi = {f["fieldname"] for f in d["fields"] if f["fieldtype"] not in ("Tab Break", "Section Break", "Column Break")}
	# v579: hai ô HTML vẽ hàng nút Zalo và thẻ nhóm nhận tin; ô HTML không lưu giá trị.
	# v601: công tắc tráo /banh sang bản Vue (Check, mặc định tắt), thêm mới, không đổi tên ô cũ.
	# v612: ô chọn nguồn báo phí giao trên web (GreenSM hoặc Ahamove).
	# v617: năm ô Zalo OA (tin Truyền thông theo chiến dịch), thêm mới, không đổi tên ô cũ.
	# v633: bảy ô thanh toán thẻ OnePay (khoá dán tay), thêm mới, không đổi tên ô cũ.
	# v641: mười lăm ô Hộp thư đối soát doisoat@ (địa chỉ, mật khẩu, máy chủ, hai bảng,
	# biểu phí, ngưỡng báo Zalo), thêm mới, không đổi tên ô cũ.
	# v643: ô Hộp thư nội bộ được chuyển tiếp, thêm mới.
	# v646: bảng Việc tự động (tab Tự động hoá), thêm mới.
	# v653: sáu ô WhatsApp đường phụ (mẫu mã xác thực, mẫu ưu đãi, WABA ID, PIN, App
	# Secret, Verify token), thêm mới, không đổi tên ô cũ; sáu ô Hộp thư hoá đơn hoadon@.
	# v664: năm ô Đăng bài mạng xã hội (token Facebook, Instagram, mã Trang, token Threads,
	# hạn và lần gia hạn token Threads), thêm mới, không đổi tên ô cũ.
	# v672: năm ô Đăng bài kênh Sonneto (mã Trang, token Facebook Instagram, token Threads,
	# hạn và lần gia hạn token Threads Sonneto), thêm mới, không đổi tên ô cũ; năm ô Đăng bài
	# Google Posts (mã, khoá ứng dụng, mã kết nối, mã và tên hồ sơ).
	# v675: ô Miễn phí giao trong bán kính (km), thêm mới.
	# v716: mục IndexNow cho Bing (ô bật, khoá, hai nút, dòng Lần gửi gần nhất), thêm mới.
	# v714: công tắc In sẵn nội dung trang bánh theo mùa (Check, mặc định tắt), thêm mới.
	# v715: công tắc In sẵn nội dung các trang đặt bánh khác (Check, mặc định tắt), thêm mới.
	# v774: hai ô Giọng văn AI bài đăng (The Vagabond, Sonneto), thêm mới, để trống là mặc định.
	# v780: bốn ô ngưỡng Lô chi MB, thêm mới, để trống là mặc định (lo_chi.cai_dat).
	# v811: ô Khoá Meta Model API (Muse Ember, bộ đề so mô hình), thêm mới.
	# v822: hai ô trần chi AI mỗi ngày (công tắc, số USD), thêm mới; giám đốc đặt ở màn Hôm nay của giám đốc.
	# v890: ô Mã mẫu ZNS gửi bảng giá sỉ cho quán mới, thêm mới, để trống là không gửi.
	# v899: ô Tự gửi bảng giá sỉ (mặc định Tắt) và Số Zalo thử, thêm mới.
	# v1257: ô Giá vốn tối đa trên giá sỉ, thêm mới, để trống là chỉ nêu số.
	# v917: ô Mã mẫu ZNS mời nhân viên, thêm mới, để trống là không gửi (người mời chép lời mời dán Zalo).
	la("ô có giá trị mới thêm", sorted(moi - can_co - _o_cu()), sorted(["tro_ly_zalo_bat", "tro_ly_zalo_nguoi", "zns_template_bang_gia_si", "zns_template_moi_nv", "bang_gia_si_tu_gui", "bang_gia_si_so_thu", "gia_si_von_toi_da", "ai_tran_bat", "ai_tran_usd_ngay", "html_du_lieu_app", "bai_dang_giong_vgb", "bai_dang_giong_so", "nguon_phi_giao_web", "mien_phi_giao_km", "si_mien_phi_giao_tu", "hang_tang_xuat_kho_tu", "meta_model_khoa",
		"onepay_access_code", "onepay_bat", "onepay_cong", "onepay_hash_code", "onepay_merchant", "onepay_query_password",
		"onepay_query_user", "web_ban_vue", "web_ten_mien_chinh", "web_in_san", "web_in_san_khac", "indexnow_bat", "indexnow_khoa", "indexnow_tao_khoa", "indexnow_gui_het", "indexnow_lan_gui", "lo_chi_lech_pt", "lo_chi_lech_tran", "lo_chi_nguong_xem", "lo_chi_tk_moi_ngay", "zalo_bot_ma_cuoi", "zalo_bot_phu", "zalo_nhom_the",
		"zalo_oa_anh", "zalo_oa_bat", "zalo_oa_id", "zalo_oa_khoa_webhook", "zalo_oa_uid_thu", "zalo_tac_vu",
		"ds_bieu_napas", "ds_bieu_noi_dia", "ds_bieu_quoc_te", "ds_lich_thu", "ds_mk_pdf_the", "ds_mk_zip_pos", "ds_gmail_dia_chi", "ds_gmail_mat_khau",
		"ds_nguoi_gui", "ds_nguong_lech", "ds_nguong_phi", "ds_thu_bat", "ds_thu_cong", "ds_thu_dia_chi",
		"ds_thu_mat_khau", "ds_thu_may_chu", "ds_thu_noi_bo", "ds_thu_thu_muc", "viec_tu_dong",
		"wa_app_secret", "wa_pin", "wa_template_otp", "wa_template_uu_dai", "wa_verify_token", "wa_waba_id",
		"hd_thu_bat", "hd_thu_cong", "hd_thu_dia_chi", "hd_thu_mat_khau", "hd_thu_may_chu", "hd_thu_moc",
		"mxh_page_id", "mxh_token", "th_gia_han_luc", "th_het_han", "th_token",
		"so_mxh_token", "so_page_id", "so_th_gia_han_luc", "so_th_het_han", "so_th_token",
		"gg_client_id", "gg_client_secret", "gg_dia_diem", "gg_refresh_token", "gg_ten_dia_diem"]))


def _o_cu():
	# Danh sách ô có giá trị của bản v567 (trước khi quy hoạch), chép cứng để
	# chốt rằng v568 không đổi tên ô nào.
	return set("""
goong_api_key suggest_radius_km kitchen_lat kitchen_lng kitchen_address store_lat store_lng store_address
ban_kinh_giao_km ahamove_api_key ahamove_mobile ahamove_base ma_dich_vu dung_dich_vu_de_vo phu_thu
pancake_api_key pancake_shop_id pancake_order_source_id minvoice_host minvoice_username minvoice_password
minvoice_ma_dvcs minvoice_series minvoice_ma_thue greensm_client_id greensm_client_secret greensm_token_url
greensm_sandbox be_base be_token so_don_toi_da_chuyen toc_do_km_h phut_moi_diem he_so_duong_thuc
dung_goong_xep_tuyen link_app zalo_app_id zalo_app_secret zalo_refresh_token zalo_access_token
zalo_token_het_han zns_template_otp pancake_qr_provider pancake_qr_account_id ngan_hang_bin ngan_hang_stk
ngan_hang_ten ngan_hang_hien_thi trang_thanh_toan zns_template_thanh_toan wa_phone_id wa_token
wa_template_thanh_toan wa_ngon_ngu tu_xuat_hddt hang_tang_xuat_kho_that email_canh_bao gemini_api_key
diem_quy_doi diem_tran_pt diem_bill_toi_thieu diem_otp_giay zns_template_diem diem_zns_gia_lap diem_chu_ky
diem_han_thang diem_ngay_chot ha_hang_tung_bac kho_hang_huy tk_hoan_tien minvoice_mau_lien_ket
push_khoa_cong_khai push_khoa_rieng webhook_bao_dong webhook_dat_ban email_bao_dong_lan_cuoi
email_da_cuu_su_co_1608 qz_chung_thu qz_khoa_rieng qz_may_in_hoa_don qz_may_in_tem qz_dpi tro_ly_bat
tro_ly_khoa tro_ly_mo_hinh tro_ly_luot_ngay tro_ly_luot_thang tk_ton_btp_cap1 tk_ton_btp_cap2
mien_phi_giao_tu web_dien_thoai web_email web_zalo web_messenger web_facebook web_instagram web_tiktok
webhook_don_web meta_pixel_id meta_capi_token meta_test_event_code meta_graph_phien_ban zalo_bot_bat
zalo_bot_token zalo_bi_mat zalo_noi_trang_thai zalo_chat_moi zalo_nhom
""".split())


@ca("cài đặt v568: tên và biểu tượng loại tin Zalo trên hộp chọn trùng tuyệt đối kenh_zalo.LOAI")
def _():
	from vagabond import kenh_zalo as kz

	ra = subprocess.check_output(
		["node", "-e",
		 "global.frappe={ui:{form:{on(){}}}};var V=require(process.argv[1]);console.log(JSON.stringify(V.ZALO_NHAN))", JS_CD],
		universal_newlines=True)
	v = json.loads(ra)
	for ma, (ic, ten) in kz.LOAI.items():
		la("loại %s: biểu tượng" % ma, v["loai_tin"][ma][0], ic)
		la("loại %s: tên" % ma, v["loai_tin"][ma][1], ten)
	la("chủ đề trùng CHU_DE", sorted(v["chu_de"]), sorted(kz.CHU_DE))


@ca("cài đặt v568 Codex #433: chip SePay nhận đủ mọi khe khoá mà máy chủ chấp nhận")
def _():
	from vagabond import sepay

	khe = sorted(f["fieldname"] for f in sepay.TRUONG_MOI["Vagabond Settings"]
		if f["fieldtype"] == "Password" and re.match(r"^sepay_(khoa|hmac)(_\d)?$", f["fieldname"]))
	ra = subprocess.check_output(
		["node", "-e",
		 "global.frappe={ui:{form:{on(){}}}};var V=require(process.argv[1]);"
		 "console.log(JSON.stringify(V.KET_NOI.filter(k=>k.muc==='sec_sepay')[0].canMot))", JS_CD],
		universal_newlines=True)
	la("khe trong chip trùng khe trên Cài đặt", sorted(sum(json.loads(ra), [])), khe)
	dung("máy chủ thử đủ ba khe", "ten_goc + \"_2\", ten_goc + \"_3\"" in io.open(sepay.__file__, encoding="utf-8").read())


@ca("cài đặt v568 Codex #433: ngân hàng lấy từ MỘT danh mục máy chủ, JS không giữ danh sách BIN thứ hai")
def _():
	from vagabond import tai_khoan

	s = io.open(JS_CD, encoding="utf-8").read() + io.open(JS_DESK, encoding="utf-8").read()
	# Dò chuỗi chỉ để chốt "không còn chỗ nào tự giữ danh sách" (điều 16).
	la("số mã BIN viết cứng trong JS", len(re.findall(r"\b970\d{3}\b", s)), 0)
	dung("JS gọi đúng cửa trả danh mục", "'vagabond.tai_khoan.danh_sach'" in s)
	dung("cửa đó trả danh mục ngân hàng", '"ngan_hang": NGAN_HANG' in io.open(tai_khoan.__file__, encoding="utf-8").read())
	dung("danh mục có hơn bảy ngân hàng hay dùng", len(tai_khoan.NGAN_HANG) > 7)
	d = {f["fieldname"]: f for f in _json()["fields"]}
	la("tên hiện cho khách chỉ đổi qua ô chọn", d["ngan_hang_hien_thi"].get("read_only"), 1)


@ca("cài đặt v568 Codex #433 vòng 3: chip 'đã khai' đòi ĐỦ mọi ô mà máy chủ kiểm trước khi chạy")
def _():
	# Mỗi dòng: tên chip, tệp máy chủ, đoạn điều kiện máy chủ dùng để từ chối cấu hình
	# thiếu. Ô nào máy chủ đòi mà chip không đòi thì chip xanh cho cấu hình chắc hỏng.
	# Dò chuỗi ở đây chỉ để GHIM đoạn điều kiện của máy chủ (điều 16); hành vi chip
	# chạy thật trong hanh_vi/cai_dat_568.js.
	ra = subprocess.check_output(
		["node", "-e",
		 "global.frappe={ui:{form:{on(){}}}};var V=require(process.argv[1]);"
		 "console.log(JSON.stringify(V.KET_NOI))", JS_CD],
		universal_newlines=True)
	kn = {k["ten"]: k for k in json.loads(ra)}
	MAY_CHU = [
		# v612: điều kiện GreenSM gom về greensm.co_khoa, mọi lối (web, gọi xe, nút thử) gọi nó.
		("GreenSM", "greensm.py", r'if not \(c\.get\("greensm_client_id"\) and key\(c, "greensm_client_secret"\) and c\.get\("greensm_token_url"\)\)'),
		("Ahamove", "van_don.py", r'if not \(key\(c, "ahamove_api_key"\) and c\.ahamove_base and c\.ahamove_mobile\)'),
		("Zalo ZNS gửi khách", "zalo.py", r'if not \(app_id and bi_mat and refresh\)'),
		("Thông báo đẩy", "thong_bao.py", r'rieng = c\.get_password\("push_khoa_rieng"'),
		# Codex #435 vòng 5: không có mẫu thì máy chủ từ chối gửi.
		("WhatsApp", "whatsapp.py", r'if not ten_mau:\s*\n\s*return False, "Chưa khai tên mẫu tin WhatsApp'),
	]
	can = {
		"GreenSM": ["greensm_client_id", "greensm_client_secret", "greensm_token_url"],
		"Ahamove": ["ahamove_api_key", "ahamove_base", "ahamove_mobile"],
		"Zalo ZNS gửi khách": ["zalo_app_id", "zalo_app_secret", "zalo_refresh_token"],
		"Thông báo đẩy": ["push_khoa_rieng"],
		# v653: WhatsApp là đường phụ cho mã xác thực, ưu đãi và thanh toán; mẫu nào
		# cũng đủ để chip xanh (canMot), mã số và token là bắt buộc.
		"WhatsApp": ["wa_phone_id", "wa_token"],
	}
	for ten, tep, mau in MAY_CHU:
		s = io.open(os.path.join(GOI, tep), encoding="utf-8").read()
		dung("máy chủ %s vẫn kiểm như ghim (%s)" % (ten, tep), re.search(mau, s) is not None)
		k = kn.get(ten) or {}
		# canMot chỉ được dùng THÊM vào can (ví dụ mẫu ZNS), không thay cho ô bắt buộc.
		dung("chip %s đòi ô bắt buộc qua can" % ten, bool(k.get("can")))
		thieu = [f for f in can[ten] if f not in (k.get("can") or [])]
		la("chip %s đòi đủ ô máy chủ đòi" % ten, thieu, [])
	# Mọi ô chip đòi phải có thật trên trang Cài đặt (JSON hoặc trường tự thêm).
	co_that = {f["fieldname"] for f in _json()["fields"]} | {f["fieldname"] for f in _truong_tu_them()}
	la_ = [f for k in kn.values() for f in (k.get("can") or []) + sum(k.get("canMot") or [], []) if f not in co_that]
	la("không chip nào đòi ô không có", la_, [])
	# ZNS: zalo.gui_tin trả "Chưa khai mã mẫu ZNS" khi không có mẫu; mỗi nơi gửi dùng
	# một mẫu riêng (OTP, đòi tiền, trừ điểm), nên chip đòi ít nhất MỘT mẫu.
	sz = io.open(os.path.join(GOI, "zalo.py"), encoding="utf-8").read()
	dung("zalo.gui_tin vẫn từ chối khi không có mẫu", 'return False, "Chưa khai mã mẫu ZNS' in sz)
	mau = sorted(sum(kn["Zalo ZNS gửi khách"].get("canMot") or [], []))
	mau_may_chu = sorted(set(re.findall(r'"(zns_template_[a-z_]+)"', "".join(
		io.open(os.path.join(GOI, f), encoding="utf-8").read() for f in ("thanh_toan.py", "diem_otp.py", "dang_nhap.py")))))
	la("chip ZNS nhận đúng các mẫu máy chủ dùng", mau, mau_may_chu)
	dung("không còn chip nào xanh nhờ be_token (máy chủ không đọc)",
		all("be_token" not in json.dumps(k) for k in kn.values()))


@ca("cài đặt v570 Codex #435 vòng 6: luật cặp Mã BIN và Tên ngân hàng giống hệt nhau ở JS và máy chủ, và validate có gọi")
def _():
	from vagabond import tai_khoan

	ca_thu = [["", ""], ["", "X"], ["970422", "MB Bank"], ["970422", ""], ["97042", "MB"], ["9704222", "MB"],
		["97042a", "MB"], [" 970422 ", " MB "], ["546034", "  "]]
	ra = subprocess.check_output(
		["node", "-e",
		 "global.frappe={ui:{form:{on(){}}}};var V=require(process.argv[1]);var c=JSON.parse(process.argv[2]);"
		 "console.log(JSON.stringify(c.map(function(x){return V.kiemCapNganHang(x[0],x[1]);})))", JS_CD, json.dumps(ca_thu)],
		universal_newlines=True)
	la("JS và máy chủ cho cùng kết quả", json.loads(ra), [tai_khoan.kiem_cap_ngan_hang(b, t) for b, t in ca_thu])
	la("BIN trống là hợp lệ (dùng MB mặc định)", tai_khoan.kiem_cap_ngan_hang("", ""), None)
	# Codex #435 vòng 7: chỉ có tên mà không BIN thì QR là MB nhưng tên là ngân hàng khác.
	dung("chỉ có tên mà không BIN bị chặn", tai_khoan.kiem_cap_ngan_hang("", "Ngân hàng X") is not None)
	dung("BIN 5 số bị chặn", tai_khoan.kiem_cap_ngan_hang("97042", "MB") is not None)
	dung("có BIN mà thiếu tên bị chặn", tai_khoan.kiem_cap_ngan_hang("970422", " ") is not None)
	s = io.open(os.path.join(GOI, "vagabond", "doctype", "vagabond_settings", "vagabond_settings.py"), encoding="utf-8").read()
	# Dò chuỗi chỉ để chốt "validate có gọi" (điều 16).
	# Đột biến "gọi mà bỏ throw" từng lọt qua phép dò chỉ tìm lời gọi, nên chốt cả hai.
	dung("VagabondSettings.validate gọi kiem_cap_ngan_hang VÀ chặn khi có lỗi", re.search(
		r'loi = kiem_cap_ngan_hang\(self\.get\("ngan_hang_bin"\), self\.get\("ngan_hang_hien_thi"\)\)\s*\n\s*if loi:\s*\n\s*frappe\.throw\(loi\)', s) is not None)
