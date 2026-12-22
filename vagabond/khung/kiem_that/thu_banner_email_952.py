"""v952 banner email trên Frappe thật: bộ lọc HTML của Communication không được
bóc mất banner, thư đặt lại mật khẩu đúng tham số của Frappe. Không gửi thư thật,
không đọc chứng từ thật."""
import inspect
from unittest.mock import patch

import frappe

from vagabond import atelier, nhan_su, thu_banner, thu_khung
from vagabond.khung.kiem_that.nen import ca, dung, la, _DA_TAO

GOC = "https://app.vidu.vn"


def _luu_thu(loai, noi_dung):
	"""Lưu một Communication của riêng ca, trỏ tới mã không có thật, không gửi."""
	doc = frappe.get_doc({"doctype": "Communication", "communication_type": "Communication",
		"communication_medium": "Email", "sent_or_received": "Sent", "subject": "KT952",
		"content": noi_dung, "recipients": "kt952@vidu.example.com", "sender": "kt952@vidu.example.com",
		"reference_doctype": loai, "reference_name": "KT952-" + frappe.generate_hash(length=8)})
	doc.flags.ignore_links = True
	# Frappe và ERPNext (nhiều hook) mở chứng từ gốc qua doc.parent_doc. Mã là giả
	# nên đưa sẵn một bản trống trong bộ nhớ, không lưu, không đụng chứng từ thật.
	doc.parent_doc = frappe.new_doc(loai)
	doc.parent_doc.name = doc.reference_name
	with patch.object(thu_khung, "goc_anh", lambda: GOC):
		doc.insert(ignore_permissions=True, ignore_links=True)
	_DA_TAO.append(("Communication", doc.name))
	return frappe.db.get_value("Communication", doc.name, "content")


@ca("v952 thư đơn mua gửi bằng nút Email có banner sau khi Frappe lọc HTML; loại khác giữ nguyên")
def _thu_don_mua():
	c = _luu_thu("Purchase Order", "<p>Kính gửi quý công ty</p>")
	la("đúng một banner", c.count(GOC + "/assets/vagabond/images/thu/banner-don_mua_hang.png"), 1)
	dung("còn cỡ ảnh cho Outlook", 'width="600"' in c)
	dung("còn màu dự phòng", "#084e33" in c.lower())
	dung("thân còn nguyên", "Kính gửi quý công ty" in c)
	k = _luu_thu("Supplier", "<p>Thư khác</p>")
	dung("thư loại khác không bị đụng", thu_banner.DAU_VET not in k)


@ca("v952 thư xin báo giá của Atelier: khuôn chung còn đủ banner và chân thư sau khi lưu")
def _thu_atelier():
	with patch.object(thu_khung, "goc_anh", lambda: GOC):
		html = atelier._thu_xin_bao_gia("Xin báo giá hộp", "Kính gửi\nCần <2.000> hộp")
	c = _luu_thu("Supplier", html)
	la("đúng một banner", c.count("banner-yeu_cau_bao_gia.png"), 1)
	dung("chữ người soạn được thoát, còn xuống dòng", "&lt;2.000&gt;" in c and "<br" in c)
	dung("còn chân thư nhà cung cấp", "CÔNG TY TNHH PATISSERIE VAGABOND" in c)


@ca("v952 đặt lại mật khẩu: thư tiếng Việt có banner, giấu link sau khi gửi, dựng hỏng thì về thư Frappe")
def _dat_lai_mk():
	from frappe.core.doctype.user.user import User
	u = frappe.new_doc("User")
	u.update({"name": "kt952@vidu.example.com", "email": "kt952@vidu.example.com", "first_name": "Mẫu", "enabled": 1})
	dung("lớp User của app", isinstance(u, nhan_su.NguoiDung))
	lk = GOC + "/update-password?key=kt952"
	goc, gui = inspect.signature(frappe.sendmail), []

	def gia(**kw):
		gui.append(kw)

	gia.__signature__ = goc  # bản giả nhận đúng tham số của Frappe đang chạy
	with patch.object(frappe, "sendmail", gia):
		u.password_reset_mail(lk)
		la("gửi một thư", len(gui), 1)
		goc.bind(**gui[0])  # tham số lạ với Frappe thật thì ném lỗi ở đây
		dung("có banner", "banner-dat_lai_mat_khau.png" in gui[0]["message"])
		dung("có link", lk in gui[0]["message"])
		# Hai đời Frappe: đời cũ chưa có tham số giấu link, đời mới có.
		ten = "redact_message_after_send"
		khong = [p for p in goc.parameters.values() if p.name != ten]
		moi = khong + [inspect.Parameter(ten, inspect.Parameter.KEYWORD_ONLY, default=False)]
		for nhan, ts in (("cũ", khong), ("mới", moi)):
			gui.clear()
			gia.__signature__ = goc.replace(parameters=ts)
			u.password_reset_mail(lk)
			la("Frappe đời " + nhan + ": vẫn gửi, giấu link khi có hỗ trợ",
				[k.get(ten, False) for k in gui], [nhan == "mới"])
		u.enabled = 0
		u.password_reset_mail(lk)
		la("tài khoản tắt không gửi", len(gui), 1)
		u.enabled = 1
		lui = []
		with patch.object(nhan_su, "thu_dat_lai_mk_html", side_effect=RuntimeError("giả lập")), \
				patch.object(User, "password_reset_mail", lambda self, link: lui.append(link)):
			u.password_reset_mail(lk)
		la("dựng hỏng thì về thư Frappe", lui, [lk])
