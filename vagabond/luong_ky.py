"""v794 Khoá kỳ công tự động và gửi tệp tính lương cho Phòng Nhân sự.

Anh Việt chốt 11/12/2026 (docs/nhan-su/ke-hoach-tu-dong-thay-adecco-12-2026.md, mục 3 tới 5):
Phòng Nhân sự bên ngoài chỉ nhận dữ liệu để tính lương. Máy tự khoá kỳ công tháng trước vào ngày
ngay_khoa_ky (mặc định ngày 2) trong Cài đặt chấm công, rồi tự gửi email kèm tệp tính lương.
v944 (anh Việt 22/12/2026): tệp theo đúng cấu trúc bảng lương Phòng Nhân sự đang dùng
(tep_luong_mau), thêm ba trang Bảng công, Nghỉ theo loại, Biến động trong tháng ở cuối. Phòng Nhân sự còn một tài khoản xem để
tải lại tệp của tháng đã khoá.

Luật chống gửi trùng:
- Khoá và mở kỳ đọc dòng kỳ công SAU khi khoá dòng (for update). Số bản chỉ tăng khi đi từ mở
  sang khoá. Mở lại rồi khoá lại là bản thay thế, tệp ghi rõ "Bản thay thế lần N".
- Mỗi (tháng, bản) đúng một dòng lượt gửi (khoá duy nhất). Gửi lại tăng lần gửi trên cùng dòng.
- Thư nằm hàng đợi chưa phải đã gửi: chỉ Email Queue ở trạng thái Sent mới là Đã gửi.
- Lỗi gửi báo Kế toán qua nhóm Zalo nhân sự; Error Log chỉ để kỹ thuật.

Lúc khoá kỳ, máy chụp nguyên số liệu của tháng vào Vagabond Ban Chot NS trong cùng giao dịch: hồ sơ
sửa sau đó không làm đổi tệp của bản đã chốt. Tệp gửi EMAIL không có số căn cước, mã số thuế, số tài
khoản; bản tải ở app và ở trang nhân sự (đã đăng nhập) mới có. Không tệp nào có ảnh, vị trí, giấy tờ.
"""
import datetime
import hashlib
import json

CHO_GUI = "Chờ gửi"
DANG_GUI = "Đang gửi"
DA_GUI = "Đã gửi"
LOI = "Lỗi"
KHONG_GUI = "Không gửi"
LINK_TRANG_NS = "https://hr.thevagabondpatisserie.com"  # trùng ten_mien.MIEN_NS, ca thu_trang_ns_944 chốt
MAU_TT = {CHO_GUI: "y", DANG_GUI: "y", DA_GUI: "g", LOI: "r", KHONG_GUI: "x"}

COT_NGHI_DAU = ("Mã nhân viên", "Họ tên", "Bộ phận")
COT_BIEN_DONG = ("Loại biến động", "Mã nhân viên", "Họ tên", "Bộ phận", "Ngày hiệu lực", "Nội dung", "Lương cũ",
	"Lương mới", "Phụ cấp")


# ------------------------------------------------------------- thuần

def _ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def thang_truoc(hom_nay):
	"""THUẦN: "yyyy-mm" của tháng trước hôm nay."""
	d = _ngay(hom_nay).replace(day=1) - datetime.timedelta(days=1)
	return d.strftime("%Y-%m")


def thang_can_khoa(hom_nay, ngay_khoa):
	"""THUẦN: tháng máy cần tự khoá hôm nay, hoặc None. ngay_khoa 0 là tắt. Từ ngày ngay_khoa trở
	đi trong tháng (máy dừng ngày 2 thì ngày 3 vẫn khoá bù) là tháng trước."""
	hn = _ngay(hom_nay)
	try:
		n = int(ngay_khoa or 0)
	except (TypeError, ValueError):
		return None
	if not hn or n <= 0 or hn.day < n:
		return None
	return thang_truoc(hn)


def nen_tu_khoa(ky):
	"""THUẦN: máy có tự khoá tháng này không. Đã khoá thì thôi. Đã từng khoá rồi Kế toán mở lại
	(số bản từ 1) là đang sửa: máy không khoá chồng, Kế toán khoá lại tay khi sửa xong."""
	ky = ky or {}
	return not int(ky.get("khoa") or 0) and not int(ky.get("ban") or 0)


def ly_do_chua_khoa(can_sua, cho_duyet):
	"""THUẦN: câu báo Kế toán khi tới ngày khoá mà chưa khoá được. can_sua: tên người còn dòng Cần
	sửa (quên chấm, nghỉ không phép); cho_duyet: số yêu cầu còn chờ duyệt trong tháng."""
	ra = []
	if can_sua:
		ten = ", ".join(can_sua[:8]) + (" và %d người khác" % (len(can_sua) - 8) if len(can_sua) > 8 else "")
		ra.append("%d người còn dòng Cần sửa: %s." % (len(can_sua), ten))
	if cho_duyet:
		ra.append("%d yêu cầu nhân sự trong tháng còn chờ duyệt." % cho_duyet)
	return ra


def ghi_chu_ban(thang, ban):
	"""THUẦN: dòng đầu trang Bảng công của tệp gửi Phòng Nhân sự."""
	t = "%s/%s" % (str(thang)[5:7], str(thang)[:4])
	chu = "Bảng công tháng %s. Đã khoá kỳ. Bản %d." % (t, ban)
	if ban > 1:
		chu += " Bản thay thế lần %d: dùng bản này thay mọi bản trước của tháng." % (ban - 1)
	return chu


def tieu_de_thu(thang, ban, ten_cty="The Vagabond"):
	t = "%s/%s" % (str(thang)[5:7], str(thang)[:4])
	return "%s - Dữ liệu tính lương tháng %s%s" % (ten_cty, t, "" if ban <= 1 else " (bản thay thế lần %d)" % (ban - 1))


def so_tien(v):
	"""THUẦN: 8000000 thành "8.000.000"."""
	try:
		n = int(round(float(v or 0)))
	except (TypeError, ValueError):
		return ""
	return "{:,}".format(n).replace(",", ".")


def chu_so_ngay(v):
	"""THUẦN: 2.0 thành "2", 1.5 thành "1,5"."""
	try:
		x = round(float(v or 0), 2)
	except (TypeError, ValueError):
		return "0"
	return str(int(x)) if x == int(x) else ("%g" % x).replace(".", ",")


def trang_nghi(nguoi, nghi, loai):
	"""THUẦN: trang Nghỉ theo loại. nguoi: [{ma, ho_ten, bo_phan, nhan_vien}] (thứ tự trang Bảng
	công); nghi: {nhan_vien: {mã loại: số ngày}}; loai: [{ma, ten, co_luong}]. Người không có trong
	bảng công mà có nghỉ cũng có dòng (nghỉ cả tháng)."""
	ra = [list(COT_NGHI_DAU) + ["%s (%s)" % (l["ten"], "có lương" if l.get("co_luong") else "không lương") for l in loai]
		+ ["Tổng ngày nghỉ"]]
	for n in nguoi:
		so = nghi.get(n["nhan_vien"]) or {}
		cot = [float(so.get(l["ma"]) or 0) for l in loai]
		ra.append([n["ma"], n["ho_ten"], n["bo_phan"]] + cot + [round(sum(cot), 2)])
	return ra


def dong_bien_dong(ds):
	"""THUẦN: trang Biến động trong tháng, xếp theo ngày rồi loại. ds: [{loai, ma, ho_ten, bo_phan,
	ngay, noi_dung, luong_cu, luong_moi, phu_cap}]."""
	ra = [list(COT_BIEN_DONG)]
	for d in sorted(ds, key=lambda x: (str(x.get("ngay") or ""), x.get("loai") or "", x.get("ho_ten") or "")):
		ra.append([d.get("loai") or "", d.get("ma") or "", d.get("ho_ten") or "", d.get("bo_phan") or "",
			str(d.get("ngay") or "")[:10], d.get("noi_dung") or "", d.get("luong_cu") or "", d.get("luong_moi") or "",
			d.get("phu_cap") or ""])
	if len(ra) == 1:
		ra.append(["Không có biến động trong tháng", "", "", "", "", "", "", "", ""])
	return ra


def chu_luong(cach, so):
	"""THUẦN: "8.000.000 đ/tháng" hoặc "30.000 đ/giờ"; không có số thì rỗng."""
	if not so:
		return ""
	return "%s đ/%s" % (so_tien(so), "giờ" if "giờ" in str(cach or "").lower() else "tháng")


def thu_than(thang, ban, so_nguoi, lien_ket):
	"""THUẦN: thân thư gửi Phòng Nhân sự (chữ thường, kèm tệp)."""
	t = "%s/%s" % (str(thang)[5:7], str(thang)[:4])
	dong = ["Kính gửi Phòng Nhân sự,", "",
		"The Vagabond gửi dữ liệu tính lương tháng %s (đã khoá kỳ công), %d nhân viên có công trong tháng." % (t, so_nguoi),
		"Tệp đính kèm theo cấu trúc bảng lương Phòng Nhân sự đang dùng (Salary, chấm công tháng, AL, MTF, Resigned, Changed data), kèm các trang tóm tắt ở cuối: Bảng công, Nghỉ theo loại, Biến động trong tháng, Thưởng. Thưởng đã duyệt nằm ở cột Tiền thưởng của trang Salary.",
		"Tệp gửi qua email không có số căn cước, mã số thuế, số tài khoản. Bản đủ tải ở trang nhân sự: %s" % LINK_TRANG_NS]
	if ban > 1:
		dong.append("Đây là bản thay thế lần %d: vui lòng dùng bản này thay mọi bản đã gửi trước của tháng %s." % (ban - 1, t))
	if lien_ket:
		dong.append("Tải lại tệp của các tháng đã khoá bằng tài khoản xem tại: %s" % lien_ket)
	dong += ["", "Thư gửi tự động từ app The Vagabond. Cần sửa số liệu xin trả lời thư này để Kế toán xử lý."]
	return dong


def dong_tinh_trang(r):
	"""THUẦN: dòng lượt gửi cho màn (chip màu kèm chữ)."""
	return {"ma": r.get("name"), "ban": int(r.get("ban") or 0), "lan": int(r.get("lan_thu") or 1), "tt": r.get("trang_thai"),
		"mau": MAU_TT.get(r.get("trang_thai"), "x"), "luc": str(r.get("gui_luc") or "")[:16], "nhan": r.get("nguoi_nhan") or "",
		"loi": r.get("loi") or "", "so_nguoi": int(r.get("so_nguoi") or 0)}


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

DT = "Vagabond Gui Luong"
DT_CHOT = "Vagabond Ban Chot NS"


def _cc():
	from vagabond import cham_cong
	return cham_cong


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _ky_khoa_dong(thang):
	"""Dòng kỳ công của tháng, KHOÁ dòng (for update). Chưa có thì tạo; hai lượt cùng tạo thì lượt
	sau gặp trùng khoá tháng, lùi điểm lưu rồi đọc lại dòng lượt kia vừa tạo."""
	cc = _cc()
	q = "select name, khoa, ban, khoa_luc, tu_dong from `tab%s` where thang=%%s for update" % cc.DT_KY
	r = frappe.db.sql(q, (thang,), as_dict=True)
	if r:
		return r[0]
	frappe.db.savepoint("vgb_ky_cong_moi")
	try:
		doc = frappe.get_doc({"doctype": cc.DT_KY, "thang": thang, "khoa": 0, "ban": 0})
		doc.flags.vgb_cc_ky = True
		doc.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		frappe.db.rollback(save_point="vgb_ky_cong_moi")
	return frappe.db.sql(q, (thang,), as_dict=True)[0]


def dat_khoa(thang, khoa, nguoi, tu_dong=False):
	"""MỘT đường khoá và mở kỳ công (nút Khoá kỳ của Kế toán và việc nền tự khoá). Trả {khoa, ban,
	doi}. Khoá từ mở sang khoá thì tăng số bản và xếp một lượt gửi tệp tính lương."""
	cc = _cc()
	r = _ky_khoa_dong(thang)
	khoa = 1 if int(khoa or 0) else 0
	if int(r.khoa or 0) == khoa:
		return {"khoa": khoa, "ban": int(r.ban or 0), "doi": 0}
	gt = {"khoa": khoa}
	ban = int(r.ban or 0)
	if khoa:
		ban += 1
		gt.update(ban=ban, khoa_luc=_bay_gio(), khoa_boi=nguoi, tu_dong=1 if tu_dong else 0)
	else:
		gt.update(khoa_luc=None, khoa_boi=None, tu_dong=0)
	doc = frappe.get_doc(cc.DT_KY, r.name)
	doc.update(gt)
	doc.flags.vgb_cc_ky = True
	doc.save(ignore_permissions=True)
	if khoa:
		chup(thang, ban)
		xep_gui(thang, ban)
	return {"khoa": khoa, "ban": ban, "doi": 1}


def chup(thang, ban):
	"""Chụp số liệu của bản vừa chốt. Chạy cùng giao dịch khoá kỳ: chụp hỏng thì kỳ cũng không khoá, để
	không bao giờ có bản đã chốt mà thiếu số."""
	khoa = "%s:%d" % (thang, ban)
	if frappe.db.exists(DT_CHOT, {"khoa": khoa}):
		return
	du = _gom(thang, khoa=True)
	du.pop("nguoi", None)
	doc = frappe.get_doc({"doctype": DT_CHOT, "thang": thang, "ban": ban, "khoa": khoa, "so_nguoi": du["so_nguoi"],
		"du_lieu": json.dumps(du, ensure_ascii=False, default=str)})
	doc.flags.vgb_luong_ky = True
	doc.insert(ignore_permissions=True)


def ban_chot(thang, ban):
	"""Số liệu đã chụp của một bản chốt, None nếu bản đó khoá từ trước v944."""
	tho = frappe.db.get_value(DT_CHOT, {"khoa": "%s:%d" % (thang, int(ban or 0))}, "du_lieu")
	return json.loads(tho) if tho else None


def xep_gui(thang, ban):
	"""Một dòng lượt gửi cho (tháng, bản), rồi xếp việc gửi chạy SAU khi giao dịch khoá kỳ ghi xong.
	Đã có dòng (bấm hai lần) thì không xếp lại."""
	khoa = "%s:%d" % (thang, ban)
	if frappe.db.exists(DT, {"khoa": khoa}):
		return None
	doc = frappe.get_doc({"doctype": DT, "thang": thang, "ban": ban, "khoa": khoa, "trang_thai": CHO_GUI, "lan_thu": 1})
	doc.flags.vgb_luong_ky = True
	doc.insert(ignore_permissions=True)
	_xep(doc.name)
	return doc.name


def _xep(ten):
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	frappe.enqueue("vagabond.luong_ky.gui_mot", queue="short", ten=ten, enqueue_after_commit=True, job_id="vgb-gui-luong-%s" % ten,
		deduplicate=True)


def _ghi(ten, gt):
	doc = frappe.get_doc(DT, ten)
	doc.update(gt)
	doc.flags.vgb_luong_ky = True
	doc.save(ignore_permissions=True)
	return doc


def _ky(thang):
	return frappe.db.get_value(_cc().DT_KY, {"thang": thang}, ["name", "khoa", "ban", "khoa_luc", "khoa_boi", "tu_dong"], as_dict=True)


def gui_mot(ten):
	"""Việc nền: gửi tệp tính lương của một lượt. Khoá dòng lượt gửi rồi mới đọc; lượt không còn ở
	Chờ gửi (đã gửi, đang gửi, lượt khác vừa làm) thì thôi."""
	r = frappe.db.sql("select name, thang, ban, trang_thai, lan_thu from `tab%s` where name=%%s for update" % DT, (ten,), as_dict=True)
	if not r or r[0].trang_thai != CHO_GUI:
		return None
	r = r[0]
	cc = _cc()
	ky = _ky(r.thang) or {}
	if not int(ky.get("khoa") or 0) or int(ky.get("ban") or 0) != int(r.ban):
		_ghi(ten, {"trang_thai": KHONG_GUI, "loi": "Kỳ công đã mở lại hoặc đã có bản mới hơn, bản này không gửi."})
		return KHONG_GUI
	cd = cc._cd()
	if str(r.thang) < str(cd.get("gui_luong_tu") or ""):
		_ghi(ten, {"trang_thai": KHONG_GUI, "loi": "Tháng trước mốc tự gửi %s trong Cài đặt chấm công (tháng chạy thử song song iPOS)."
			% cd.get("gui_luong_tu")})
		return KHONG_GUI
	from vagabond import onboard as ob_m
	cdo = ob_m._cai_dat()
	nhan = list(cdo.get("email_phong_nhan_su") or [])
	if not nhan:
		doc = _ghi(ten, {"trang_thai": LOI, "loi": "Chưa có email Phòng Nhân sự. Kế toán điền ở Cài đặt nhân sự rồi bấm Gửi lại."})
		_bao(doc)
		return LOI
	try:
		tep, so_nguoi = lam_tep(r.thang, r.ban)
		ma_bam = hashlib.sha256(tep).hexdigest()
		q = _gui_email(nhan, _cc_ke_toan(cdo), r.thang, r.ban, so_nguoi, tep, ten)
	except Exception as ex:
		frappe.log_error(frappe.get_traceback(), "luong_ky: gửi %s" % ten)
		doc = _ghi(ten, {"trang_thai": LOI, "loi": ("Không gửi được: %s" % frappe.utils.strip_html(str(ex)))[:300]})
		_bao(doc)
		return LOI
	doc = _ghi(ten, {"trang_thai": DANG_GUI, "email_queue": q or "", "nguoi_nhan": ", ".join(nhan), "ma_bam": ma_bam,
		"so_nguoi": so_nguoi, "loi": ""})
	return cap_nhat(doc.name)


def _cc_ke_toan(cdo):
	if int(cdo.get("dong_gui_ke_toan") or 0):
		from vagabond.ho_so_tt import EMAIL_KE_TOAN
		return [EMAIL_KE_TOAN]
	return []


def _gui_email(nhan, cc_list, thang, ban, so_nguoi, tep, ten):
	"""Gửi NGAY (now=True), trả tên dòng Email Queue. Ca bench thay hàm này để không gửi thư thật."""
	from frappe.utils import get_url
	from vagabond import thu_khung
	tieu = tieu_de_thu(thang, ban)
	than = "".join(thu_khung.doan(thu_khung.h(d)) for d in thu_than(thang, ban, so_nguoi, get_url("/bep/bang-cham-cong")) if d)
	q = frappe.sendmail(recipients=nhan, cc=cc_list, subject=tieu, message=thu_khung.khung(tieu, than, chan="ncc", nhan="Dữ liệu tính lương", banner="du_lieu_tinh_luong"),
		attachments=[{"fname": ten_tep(thang, ban), "fcontent": tep}], reference_doctype=DT, reference_name=ten, now=True)
	return getattr(q, "name", None) or frappe.db.get_value("Email Queue", {"reference_doctype": DT, "reference_name": ten}, "name",
		order_by="creation desc")


def ten_tep(thang, ban):
	return "du-lieu-tinh-luong-%s%s.xlsx" % (thang, "" if ban <= 1 else "-ban-%d" % ban)


def cap_nhat(ten):
	"""Đọc lại Email Queue của lượt Đang gửi: Sent là Đã gửi, Error là Lỗi (báo Zalo một lần)."""
	r = frappe.db.get_value(DT, ten, ["name", "trang_thai", "email_queue", "da_bao", "lan_thu"], as_dict=True)
	if not r or r.trang_thai != DANG_GUI:
		return r.trang_thai if r else None
	tt = frappe.db.get_value("Email Queue", r.email_queue, ["status", "error", "modified"], as_dict=True) if r.email_queue else None
	if not tt:
		return DANG_GUI
	if tt.status == "Sent":
		doc = _ghi(ten, {"trang_thai": DA_GUI, "gui_luc": tt.modified})
	elif tt.status == "Error":
		doc = _ghi(ten, {"trang_thai": LOI, "loi": ("Máy gửi thư báo lỗi: %s" % frappe.utils.strip_html(str(tt.error or "")))[:300]})
	else:
		return DANG_GUI
	_bao(doc)
	return doc.trang_thai


def kiem_dang_gui():
	"""Hằng giờ: lượt còn Đang gửi (máy gửi thư chậm) thì đọc lại trạng thái thư."""
	for ten in frappe.get_all(DT, filters={"trang_thai": DANG_GUI}, pluck="name", limit_page_length=200):
		try:
			cap_nhat(ten)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "luong_ky: đọc thư %s" % ten)


def _bao(doc):
	"""Báo nhóm Zalo nhân sự một lần cho mỗi (lượt, lần gửi, trạng thái)."""
	dau = "%s:%s" % (doc.lan_thu or 1, doc.trang_thai)
	if doc.da_bao == dau:
		return
	from vagabond import kenh_zalo
	from frappe.utils import get_url
	t = "%s/%s" % (str(doc.thang)[5:7], str(doc.thang)[:4])
	if doc.trang_thai == DA_GUI:
		td = "Đã gửi dữ liệu tính lương tháng %s (bản %d) cho Phòng Nhân sự" % (t, doc.ban)
		dong = ["Người nhận: %s" % (doc.nguoi_nhan or ""), "%d nhân viên trong tệp." % int(doc.so_nguoi or 0)]
	else:
		td = "Chưa gửi được dữ liệu tính lương tháng %s cho Phòng Nhân sự" % t
		dong = [doc.loi or "", "Kế toán mở Bảng chấm công, tháng %s, bấm Gửi lại sau khi sửa." % t]
	kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", td, dong, link=get_url("/bep/bang-cham-cong"),
		khoa="ns-gui-luong:%s:%s" % (doc.name, dau), ma_tin="ns_gui_luong")
	frappe.db.set_value(DT, doc.name, "da_bao", dau, update_modified=False)


# ---------- tệp tính lương

def _bo_phan_ten(ma):
	from vagabond.onboard import _ten_bp
	return _ten_bp(ma) if ma else ""


def du_lieu_tep(thang, chi_ma=None, chi_nv=None):
	"""Ba trang của tệp tính lương tháng. chi_ma: dòng lịch của ca bench; chi_nv: nhân viên của ca
	bench (nghỉ, biến động chỉ đọc những người này)."""
	cc = _cc()
	kq = cc.lam_bang_cong("thang", thang=thang, chi_ma=chi_ma, pv=(True, set(), set()))
	from vagabond import bang_ns, bien_dong_ns as bd_m
	nghi, them = _nghi_thang(thang, chi_nv)
	bien = bd_m.bien_dong_thang(thang, chi_nv)
	# v944: người Kế toán chọn không gửi Phòng Nhân sự thì vắng ở mọi trang của tệp.
	bo = bang_ns.an({n["nhan_vien"] for n in kq["nguoi"]} | set(them) | {b.get("nhan_vien") for b in bien if b.get("nhan_vien")})
	nguoi = [n for n in kq["nguoi"] if n["nhan_vien"] not in bo]
	them = {k: v for k, v in them.items() if k not in bo}
	bien = [b for b in bien if b.get("nhan_vien") not in bo]
	nv = [n["nhan_vien"] for n in nguoi]
	ma = {e.name: e.employee_number for e in frappe.get_all("Employee", filters={"name": ["in", list(set(nv) | set(them)) or [""]]},
		fields=["name", "employee_number", "employee_name", "department"], limit_page_length=0)}
	for n in nguoi:
		n["ten_bo_phan"] = _bo_phan_ten(n.get("bo_phan"))
	ds = [{"nhan_vien": n["nhan_vien"], "ma": ma.get(n["nhan_vien"]) or n["nhan_vien"], "ho_ten": n["ho_ten"], "bo_phan": n["ten_bo_phan"]}
		for n in nguoi]
	co = set(nv)
	for e in sorted(them.values(), key=lambda x: x["ho_ten"] or ""):
		if e["nhan_vien"] not in co:
			ds.append(dict(e, ma=ma.get(e["nhan_vien"]) or e["nhan_vien"]))
	loai = [l for l in cc._cd()["loai_nghi"]]
	return {"bang": cc.bang_xuat(nguoi, ma, None), "nguoi": nguoi, "nghi": trang_nghi(ds, nghi, loai), "bien": dong_bien_dong(bien),
		"so_nguoi": len(nguoi)}


def _gom(thang, chi_ma=None, chi_nv=None, khoa=False):
	"""Mọi số liệu của tệp tính lương: ba trang tóm tắt, các trang theo mẫu, thưởng cộng vào tháng (v1041).
	khoa: lúc chốt kỳ, đọc và giữ dòng thưởng mới nhất."""
	from vagabond import bang_ns, ttnb_thuong
	thuong = ttnb_thuong.cua_thang(thang, chi_nv, khoa)
	du = dict(du_lieu_tep(thang, chi_ma, chi_nv),
		ns=bang_ns.du_lieu(thang, chi_ma, chi_nv, them_nv={d["nhan_vien"] for d in thuong}))
	return ttnb_thuong.them_vao_tep(du, thuong)


def _nghi_thang(thang, chi_nv=None):
	"""{nhân viên: {mã loại: số ngày}} của yêu cầu nghỉ ĐÃ DUYỆT rơi trong tháng, và thông tin người."""
	from vagabond import yeu_cau_ns as yc
	cc = _cc()
	d0 = cc.ngay(thang + "-01")
	d1 = cc.cuoi_thang(d0)
	loc = {"loai": "nghi", "trang_thai": yc.DA_DUYET, "tu_ngay": ["<=", d1], "den_ngay": [">=", d0]}
	if chi_nv is not None:
		loc["nhan_vien"] = ["in", list(chi_nv) or [""]]
	ra, nguoi = {}, {}
	for r in frappe.get_all(yc.DT, filters=loc, fields=["nhan_vien", "ho_ten", "bo_phan", "loai_nghi", "tu_ngay", "den_ngay"],
			limit_page_length=0):
		so = yc.so_ngay_trong(r.tu_ngay, r.den_ngay, d0, d1)
		x = ra.setdefault(r.nhan_vien, {})
		x[r.loai_nghi] = x.get(r.loai_nghi, 0) + so
		nguoi[r.nhan_vien] = {"nhan_vien": r.nhan_vien, "ho_ten": r.ho_ten, "bo_phan": _bo_phan_ten(r.bo_phan)}
	return ra, nguoi


def lam_tep(thang, ban, chi_ma=None, chi_nv=None, kin=True, tam=False):
	"""Tệp Excel (bytes) và số người có công. Bản đã chốt đọc số đã chụp; tháng khoá từ trước v944 và
	tháng còn mở (tam=True, trang nhân sự tải giữa tháng) thì tính tại chỗ. kin: bỏ số căn cước, mã số
	thuế, số tài khoản (tệp gửi email)."""
	import io
	from openpyxl import Workbook
	from vagabond import tep_luong_mau
	du = None if tam or chi_ma is not None else ban_chot(thang, ban)
	if not du:
		du = _gom(thang, chi_ma, chi_nv)
	dau = "Số liệu tạm tính tháng %s/%s, kỳ công chưa chốt, còn có thể đổi." % (thang[5:7], thang[:4]) if tam else ghi_chu_ban(thang, ban)
	wb = Workbook()
	wb.remove(wb.active)
	tep_luong_mau.dung(wb, du["ns"], kin)
	wb["Salary"]["D8"] = dau
	for ten, dong_ds in (("Bang cong", du["bang"]), ("Nghi theo loai", du["nghi"]), ("Bien dong trong thang", du["bien"]),
			("Thuong", du.get("thuong"))):
		if not dong_ds:   # bản chốt trước v1041 chưa có trang Thưởng
			continue
		w = wb.create_sheet(ten)
		w.append([dau])
		for dong in dong_ds:
			w.append([tep_luong_mau.an_toan(x) for x in dong])
	b = io.BytesIO()
	wb.save(b)
	return b.getvalue(), du["so_nguoi"]


# ---------- việc nền tự khoá

def tu_khoa(chi_ma=None, hom_nay=None):
	"""Hằng ngày 07:10: tới ngày khoá thì khoá kỳ công tháng trước. Còn dòng Cần sửa hoặc yêu cầu chờ
	duyệt thì chưa khoá, báo nhóm Zalo nhân sự (một tin mỗi ngày) để Kế toán sửa rồi khoá tay hoặc
	chờ lượt sáng hôm sau. chi_ma, hom_nay: ca bench (dòng lịch của ca, ngày giả)."""
	cc = _cc()
	cd = cc._cd()
	hn = _ngay(hom_nay) or cc._hom_nay()
	thang = thang_can_khoa(hn, cd.get("ngay_khoa_ky"))
	if not thang:
		return {"thang": None}
	ky = _ky(thang)
	if not nen_tu_khoa(ky):
		return {"thang": thang, "bo_qua": 1}
	kq = cc.lam_bang_cong("thang", thang=thang, chi_ma=chi_ma, pv=(True, set(), set()))
	can_sua = [n["ho_ten"] or n["nhan_vien"] for n in kq["nguoi"] if n["mau"] == "r"]
	cho = _dem_cho_duyet(thang, {n["nhan_vien"] for n in kq["nguoi"]} if chi_ma is not None else None)
	ly_do = ly_do_chua_khoa(can_sua, cho)
	if ly_do:
		from vagabond import kenh_zalo
		from frappe.utils import get_url
		t = "%s/%s" % (thang[5:7], thang[:4])
		kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", "Chưa tự khoá được kỳ công tháng %s" % t,
			ly_do + ["Sửa ở Bảng chấm công, tháng %s; sáng mai máy thử khoá lại, hoặc Kế toán bấm Khoá kỳ công." % t],
			link=get_url("/bep/bang-cham-cong"), khoa="ns-khoa-ky:%s:%s" % (thang, hn), ma_tin="ns_khoa_ky")
		return {"thang": thang, "chua_khoa": ly_do}
	return dict(dat_khoa(thang, 1, "Administrator", tu_dong=True), thang=thang)


def _dem_cho_duyet(thang, chi_nv=None):
	from vagabond import yeu_cau_ns as yc
	cc = _cc()
	d0 = cc.ngay(thang + "-01")
	d1 = cc.cuoi_thang(d0)
	loc = {"trang_thai": ["in", list(yc.DANG_CHO)]}
	if chi_nv is not None:
		loc["nhan_vien"] = ["in", list(chi_nv) or [""]]
	# Codex #744: yêu cầu nghỉ tính theo khoảng (bắt đầu tháng trước, kết thúc trong tháng đang khoá vẫn
	# là chưa quyết); yêu cầu một ngày (đi muộn, đổi ca...) theo ngày.
	mot_ngay = frappe.db.count(yc.DT, dict(loc, loai=["!=", "nghi"], ngay=["between", [d0, d1]]))
	nghi = frappe.db.count(yc.DT, dict(loc, loai="nghi", tu_ngay=["<=", d1], den_ngay=[">=", d0]))
	return mot_ngay + nghi


# ---------- màn

def _kiem_xem():
	cc = _cc()
	vai = cc._vai()
	if not (cc.la_ke_toan_gd(vai) or cc.VAI_PNS in vai):
		frappe.throw("Chỉ Kế toán, giám đốc và Phòng Nhân sự xem tệp tính lương.", frappe.PermissionError)
	return vai


def _thang_dung(thang):
	cc = _cc()
	if not thang or not cc.thang_xem(thang, cc._hom_nay()):
		frappe.throw("Tháng phải dạng 2026-11 và không sau tháng này.")
	return str(thang)


@frappe.whitelist()
def tinh_trang(thang=None):
	"""Thẻ Gửi Phòng Nhân sự trên Bảng chấm công tháng: kỳ công, các lượt gửi, cài đặt tự khoá."""
	vai = _kiem_xem()
	thang = _thang_dung(thang)
	for ten in frappe.get_all(DT, filters={"thang": thang, "trang_thai": DANG_GUI}, pluck="name"):
		cap_nhat(ten)
	cc = _cc()
	cd = cc._cd()
	from vagabond import luong_kin, onboard as ob_m
	ds = frappe.get_all(DT, filters={"thang": thang}, fields=["name", "ban", "lan_thu", "trang_thai", "gui_luc", "nguoi_nhan", "loi",
		"so_nguoi"], order_by="ban desc", limit_page_length=0)
	ky = _ky(thang) or {}
	return {"thang": thang, "ky": {"khoa": int(ky.get("khoa") or 0), "ban": int(ky.get("ban") or 0), "tu_dong": int(ky.get("tu_dong") or 0),
		"luc": str(ky.get("khoa_luc") or "")[:16]}, "luot": [dong_tinh_trang(r) for r in ds],
		"ngay_khoa_ky": cd["ngay_khoa_ky"], "gui_luong_tu": cd["gui_luong_tu"],
		"co_email": 1 if ob_m._cai_dat().get("email_phong_nhan_su") else 0, "ke_toan": 1 if cc.la_ke_toan_gd(vai) else 0,
		"xem_tep": 1 if luong_kin.duoc_xem(vai) or cc.VAI_PNS in vai else 0, "gui_duoc": 1 if luong_kin.duoc_xem(vai) else 0}


@frappe.whitelist(methods=["POST"])
def gui_lai(thang=None):
	"""Kế toán gửi lại tệp của bản mới nhất (sau khi sửa email, hoặc Phòng Nhân sự xin lại). Khoá dòng
	lượt gửi rồi mới đọc: đang gửi thì không xếp thêm; bấm hai lần chỉ một lần gửi."""
	cc = _cc()
	from vagabond import luong_kin
	if not luong_kin.duoc_xem(cc._vai()):
		frappe.throw("Chỉ kế toán trưởng và giám đốc gửi lại tệp tính lương.", frappe.PermissionError)
	thang = _thang_dung(thang)
	ky = _ky(thang) or {}
	if not int(ky.get("khoa") or 0):
		frappe.throw("Kỳ công tháng này chưa khoá. Khoá kỳ công rồi máy tự gửi.")
	khoa = "%s:%d" % (thang, int(ky.get("ban") or 0))
	r = frappe.db.sql("select name, trang_thai, lan_thu from `tab%s` where khoa=%%s for update" % DT, (khoa,), as_dict=True)
	if not r:
		return {"ok": 1, "ma": xep_gui(thang, int(ky["ban"]))}
	r = r[0]
	if r.trang_thai in (CHO_GUI, DANG_GUI):
		frappe.throw("Tệp đang được gửi. Đợi vài phút rồi xem lại.")
	_ghi(r.name, {"trang_thai": CHO_GUI, "lan_thu": int(r.lan_thu or 1) + 1, "nguoi_bam": frappe.session.user, "loi": "",
		"email_queue": "", "gui_luc": None})
	_xep(r.name)
	return {"ok": 1, "ma": r.name}


@frappe.whitelist(methods=["POST"])
def tai_tep(thang=None):
	"""Tải tệp tính lương của tháng ĐÃ KHOÁ (kế toán trưởng, giám đốc, tài khoản xem của Phòng Nhân sự)."""
	vai = _kiem_xem()
	from vagabond import luong_kin
	if not (luong_kin.duoc_xem(vai) or _cc().VAI_PNS in vai):
		frappe.throw("Tệp tính lương có tiền thưởng, hoa hồng của từng người nên chỉ kế toán trưởng, giám đốc và Phòng Nhân sự tải được.",
			frappe.PermissionError)
	thang = _thang_dung(thang)
	ky = _ky(thang) or {}
	if not int(ky.get("khoa") or 0):
		frappe.throw("Tháng này chưa khoá kỳ công nên chưa có tệp tính lương.")
	import base64
	tep, _so = lam_tep(thang, int(ky.get("ban") or 1), kin=False)
	return {"ten": ten_tep(thang, int(ky.get("ban") or 1)), "tep": base64.b64encode(tep).decode()}
