# -*- coding: utf-8 -*-
"""Dọn nhật ký theo lô và giữ lịch sử chứng từ nghiệp vụ (#284).

Ngày 12/09/2026 bảng điều khiển Frappe Cloud báo thẳng *"Database or Disk
usage limits exceeded. Upgrade plan or reduce usage to avoid suspension"*:
database 1,25 GB trên trần 1 GB. Ngày 19/08/2026 con số này mới là 0,88 GB,
tức chưa đầy một tháng đã phình thêm gần 400 MB. Site bị khoá ghi nghĩa là
cả tiệm không lập được chứng từ và không xuất được hoá đơn.

VÌ SAO CÓ NHỊP DỌN RIÊNG

Frappe16.27.1 dùng LogType là runtime_checkable Protocol. Notification Log
và Deleted Document có clear_old_logs nên dùng được Log Settings dù không
kế thừa LogType trực tiếp; Version không có method này. Không có cấu hình
mặc định không đồng nghĩa không được hỗ trợ.

Nhịp riêng ở đây chia lô, giới hạn mỗi lượt và giữ lịch sử/payload chứng từ
nghiệp vụ trong KHONG_DUOC_DON; hàm clear_old_logs của hai bảng trên dọn
phẳng theo tuổi nên không cung cấp các giới hạn đó. Trước bật lịch cần xác
nhận mốc lưu và không đăng ký thêm nhịp dọn phẳng cho hai bảng được bảo vệ.

BA THỨ PHẢI NHỚ KHI ĐỌC CON SỐ SAU KHI DỌN

1. DELETE không trả chỗ trống cho hệ điều hành ngay. InnoDB giữ vùng vừa
   giải phóng trong chính tệp bảng để dùng lại, nên con số trên Frappe Cloud
   có thể CHƯA tụt sau lần dọn đầu, nhưng bảng sẽ thôi phình thêm. Bước gọn
   tệp (OPTIMIZE TABLE) mới làm tệp co lại, và bước đó có thể bị từ chối vì
   quyền.
2. Dọn hết ba bảng này cũng chưa chắc lọt xuống dưới trần. Ước tính 241 MB từ bàn giao ban đầu chưa loại trừ lịch sử
   chứng từ bảo vệ, không được coi là dung lượng sẽ thu hồi. Cần đo lại
   đúng bộ lọc và có phê duyệt trước khi dọn hoặc đổi gói.
3. Xoá một phát vài trăm nghìn dòng là khoá bảng lâu. Giờ hành chính mà khoá
   bảng thì quầy không tính tiền được. Nên xoá theo lô, commit giữa các lô,
   và có trần cho mỗi lần chạy. Dọn không hết một đêm thì đêm sau dọn tiếp.
"""


# --------------------------------------------------------------- phần thuần
# Phần trên mốc "phần cần Frappe" KHÔNG chạm Frappe, để kiểm thử được mà
# không cần site.

# Ba bảng dọn được, và số ngày giữ lại.
#
# Mốc 180/30/180 đã được anh Việt duyệt trực tiếp ngày 12/09/2026;
# biên nhận trên PR286 comment 5644924025, không lấy ca kiểm làm bằng chứng.
# Version/Deleted Document của KHONG_DUOC_DON được giữ, không áp mốc này.
# Notification Log 30 ngày: chuông trong app, quá 30 ngày không ai mở lại.
# Deleted Document 180 ngày: giữ cùng mốc với Version, vì hai bảng này hay
#   phải đọc chung khi truy một chứng từ đã biến mất.
BANG_DON = {
	"Version": 180,
	"Notification Log": 30,
	"Deleted Document": 180,
}

# Mỗi lô xoá bao nhiêu dòng. 2.000 giữ cho mỗi câu DELETE đủ ngắn để không
# khoá bảng lâu tới mức quầy thấy.
LO = 2000

# Trần mỗi bảng mỗi lần chạy. Thà chậm vài đêm còn hơn một đêm nặng làm site
# treo đúng lúc đang có người bán hàng.
TRAN_MOI_BANG = 50000

# Xoá được ít hơn ngưỡng này thì KHÔNG gọn tệp. OPTIMIZE TABLE dựng lại cả
# bảng và khoá nó suốt thời gian đó, nên chỉ đáng làm khi vừa xoá đủ nhiều
# để có chỗ mà thu lại.
NGUONG_GON = 5000

# Danh sách chặn cứng. Đây là HÀNG RÀO CHẠY THẬT, không phải tài liệu: nó
# được gọi ở đầu MỖI lần dọn chứ không chỉ trong bộ kiểm, vì cấu hình có thể
# bị người sau sửa mà không ai chạy lại bộ kiểm.
#
# Riêng MInvoice Invoice là hoá đơn điện tử đã gửi cơ quan thuế. Anh Việt
# chốt 13/08/2026: không đụng tới dữ liệu quá khứ đã xuất chứng từ.
KHONG_DUOC_DON = {
	"Sales Invoice",
	"Sales Invoice Item",
	"Purchase Invoice",
	"Purchase Invoice Item",
	"Payment Entry",
	"Payment Entry Reference",
	"GL Entry",
	"Journal Entry",
	"Journal Entry Account",
	"Stock Ledger Entry",
	"Stock Entry",
	"Stock Entry Detail",
	"Delivery Note",
	"Delivery Note Item",
	"Purchase Receipt",
	"Purchase Receipt Item",
	"Purchase Order",
	"Purchase Order Item",
	"Sales Order",
	"Sales Order Item",
	"Quotation",
	"Customer",
	"Supplier",
	"Address",
	"Contact",
	"Item",
	"BOM",
	"BOM Item",
	"Work Order",
	"MInvoice Invoice",
	"Vagabond Ho So TT",
}


# LỊCH SỬ SỬA CỦA MÀN KHÔNG PHẢI CHỨNG TỪ, GIỮ NGẮN (anh Việt chọn 28/10/2026).
#
# Ngày 28/10/2026 cơ sở dữ liệu ở 1,62 GB trên trần 2 GB của gói Frappe
# Cloud. Lịch sử sửa trang web (mỗi lần lưu chụp lại cả trang HTML) và mùa
# vụ chiếm gần 190 MB dù không phải chứng từ. Giữ 30 ngày là đủ để truy ai
# vừa đổi gì; quá đó thì xoá theo lô như ba bảng ở trên.
VERSION_NGAN = {
	"Web Page": 30,
	"Vagabond Mua Vu": 30,
	# 02/01/2027: mỗi lần lưu chụp cả trang cũ lẫn mới, khoảng 1,2 MB một lần.
	"Vagabond Noi Dung Web": 7,
}

# GỌN LỊCH SỬ SỬA CHỤP LẶP (anh Việt chọn 28/10/2026, mở rộng theo đề xuất 02/01/2027).
#
# Mỗi lần lưu, bảng con dựng lại (bảng món, bảng thuế theo dòng) bị chụp TOÀN BỘ
# dòng cũ (removed) và dòng mới (added) dù nội dung y hệt. Chỉ bỏ từng CẶP dòng
# thêm/bớt có nội dung y hệt, và ghi lại số cặp đã bỏ. Dòng đổi thật (thay món,
# đổi số lượng, đổi tiền thuế) giữ nguyên; ai đổi, lúc nào, trường nào đổi
# (changed, row_changed) giữ nguyên. Không xoá dòng lịch sử nào.
#
# Bản 28/10/2026 chỉ gọn lịch sử do máy ghi trên hoá đơn bán, sau 30 ngày. Đo
# 02/01/2027 thì cặp y hệt nằm cả trong lần lưu của người (người bấm Lưu một lần
# là ERPNext dựng lại bảng thuế), và ở nhiều loại chứng từ khác. Nên:
#  - lần ghi MỚI của các loại dưới đây được gọn ngay lúc ghi (gon_khi_ghi);
#  - lần ghi CŨ được nhịp đêm gọn dần một lượt, con trỏ riêng cho từng loại.
LOAI_GON = (
	"Sales Invoice",
	"Purchase Invoice",
	"Purchase Order",
	"Sales Order",
	"BOM",
	"Workflow",
	"Van Don",
)
# Nhịp đêm chỉ đọc lịch sử đã qua chừng này ngày, để không đụng lần lưu đang dở.
NGAY_GON_CU = 1
# Chỉ hai khoá này được bỏ. Đây là hàng rào chạy thật trong gon_du_lieu.
KHOA_BO = ("added", "removed")
# Dấu ghi vào dữ liệu đã gọn, để lần sau không chọn lại.
DAU_GON = "vgb_da_gon"
# Lịch sử ngắn hơn ngưỡng này không đáng mở ra đọc.
NGUONG_BYTE = 4000
LO_GON = 500
TRAN_GON = 30000
# Con trỏ gọn lưu giữa các đêm (bảng giá trị chung của Frappe), mỗi chứng từ một khoá.
# Đổi khoá so với v619: con trỏ cũ đã đi qua các lần lưu của người mà không đọc.
CON_TRO = "vgb_gon_lich_su_lap_%s"
CON_TRO_DAU = ("2000-01-01 00:00:00", "")


def _doc_con_tro(gt):
	"""Đọc con trỏ "giờ tạo|tên"; trống hay hỏng thì bắt đầu từ đầu."""
	if not gt or not isinstance(gt, str) or "|" not in gt:
		return CON_TRO_DAU
	tao, ten = gt.split("|", 1)
	return (tao or CON_TRO_DAU[0], ten)


# Gọn bớt được chừng này byte trở lên thì thu tệp bảng lại.
NGUONG_GON_BYTE = 20 * 1024 * 1024


# THƯ ĐÃ GỬI CÓ TỆP KÈM. Hàng đợi thư giữ nguyên cả tệp trong cơ sở dữ liệu tới
# khi Frappe xoá thư sau 30 ngày. Tệp gốc vẫn nằm ở hồ sơ trên ổ đĩa.
NGAY_GIU_TEP_THU = 7
NGUONG_THU = 100000
TRAN_THU = 300
CON_TRO_THU = "vgb_bo_tep_thu_da_gui"
RUOT_THAY = "Da bo ruot tep cho nhe he thong. Tep goc nam trong ho so."

# GỌN TỆP HẰNG TUẦN. InnoDB giữ lại chỗ trống và trang đầy một nửa sau nhiều lần
# thêm, sửa; 02/01/2027 chỗ trống là 460 MB chỉ 12 ngày sau lần gọn tay 21/12.
TRONG_TOI_THIEU = 4 * 1024 * 1024
BANG_TOI_DA = 60 * 1024 * 1024
GIAY_TOI_DA = 240
# __global_search có chỉ mục FULLTEXT, dựng lại lâu.
KHONG_GON_TEP = ("__global_search",)


# Trường máy tự sinh lại mỗi lần lưu, không phải nội dung dòng. Hai dòng chỉ
# khác nhau ở những trường này là cùng một dòng được dựng lại. idx KHÔNG nằm ở
# đây: đổi thứ tự nguyên liệu công thức là đổi thật (Codex 5121033056).
TRUONG_MAY_SINH = frozenset((
	"name", "creation", "modified", "modified_by", "owner",
	"parent", "parenttype", "parentfield", "docstatus", "doctype",
	"__islocal", "__unsaved",
))


def _noi_dung_dong(bang, dong, cung_phia, dang_do=()):
	"""Khoá so sánh nội dung một dòng con, bỏ trường máy tự sinh.

	Giá trị nào là tên của một dòng con cùng phía (ví dụ dòng thuế trỏ tới dòng
	món) thì thay bằng chính NỘI DUNG và thứ tự của dòng đích, vì dòng dựng lại
	mang tên mới. Không thay bằng một chữ chung: thuế của món A chuyển sang món B
	là đổi thật (Codex 5121033060). Trỏ vòng thì giữ nguyên tên, tức không ghép.
	"""
	import json

	if not isinstance(dong, dict):
		return json.dumps([bang, dong], sort_keys=True, default=str)
	do = dang_do + (dong.get("name"),)

	def gia_tri(v):
		if isinstance(v, str) and v in cung_phia and v not in do:
			return {"dòng": _noi_dung_dong(cung_phia[v][0], cung_phia[v][1], cung_phia, do)}
		return v

	nd = {k: gia_tri(v) for k, v in dong.items() if k not in TRUONG_MAY_SINH}
	return json.dumps([bang, nd], sort_keys=True, ensure_ascii=False, default=str)


def gon_du_lieu(data, ngay=None):
	"""Bỏ ảnh chụp dòng con dựng lại y hệt khỏi dữ liệu một lịch sử sửa.

	Góp ý Codex 4400115947 (P1): máy đồng bộ có khi đổi món thật (thay món A
	bằng món B), lúc đó cặp added/removed là dấu vết DUY NHẤT của nội dung cũ
	và mới. Nên chỉ bỏ từng CẶP dòng thêm và dòng bớt cùng bảng có nội dung
	trùng khớp sau khi bỏ trường máy tự sinh; dòng nào không có cặp thì giữ
	nguyên trong added/removed.

	Trả về (chuỗi mới, số byte bớt được), hoặc (None, 0) khi không có cặp nào để
	bỏ hoặc dữ liệu không đọc được. Không bao giờ đụng khoá nào ngoài KHOA_BO;
	dữ liệu đã gọn thì để nguyên.
	"""
	import json

	if not data or not isinstance(data, str):
		return None, 0
	try:
		d = json.loads(data)
	except (TypeError, ValueError):
		return None, 0
	if not isinstance(d, dict) or DAU_GON in d:
		return None, 0
	them, bot_ra = d.get("added"), d.get("removed")
	if not (isinstance(them, list) and them and isinstance(bot_ra, list) and bot_ra):
		return None, 0

	def la_dong(x):
		return isinstance(x, list) and len(x) == 2

	def theo_ten(ds):
		return {x[1]["name"]: x for x in ds
			if la_dong(x) and isinstance(x[1], dict) and isinstance(x[1].get("name"), str)}

	ten_bot, ten_them = theo_ten(bot_ra), theo_ten(them)

	def khoa(x, cung_phia):
		return _noi_dung_dong(x[0], x[1], cung_phia) if la_dong(x) else None

	cho = {}
	for i, x in enumerate(bot_ra):
		k = khoa(x, ten_bot)
		if k is not None:
			cho.setdefault(k, []).append(i)
	bo_bot, bo_them = set(), set()
	for i, x in enumerate(them):
		k = khoa(x, ten_them)
		if k is not None and cho.get(k):
			bo_bot.add(cho[k].pop(0))
			bo_them.add(i)
	if not bo_them:
		return None, 0
	moi = dict(d)
	moi["added"] = [x for i, x in enumerate(them) if i not in bo_them]
	moi["removed"] = [x for i, x in enumerate(bot_ra) if i not in bo_bot]
	moi[DAU_GON] = {"added": len(bo_them), "removed": len(bo_bot), "ngay": str(ngay or "")}
	chuoi = json.dumps(moi, ensure_ascii=False, separators=(",", ":"), default=str)
	bot = len(data.encode("utf-8")) - len(chuoi.encode("utf-8"))
	if bot <= 0:
		return None, 0
	return chuoi, bot


def bo_tep_trong_thu(thu):
	"""Bỏ ruột tệp đính kèm khỏi một bức thư, giữ nguyên mọi thứ còn lại.

	Giữ người gửi, người nhận, tiêu đề, mã thư, nội dung và TÊN từng tệp (màn
	hồ sơ thanh toán đọc tên tệp làm bằng chứng đã gửi). Trả về (thư mới, số tệp
	đã bỏ), hoặc (None, 0) khi không có gì để bỏ.
	"""
	from email import message_from_string

	if not thu or not isinstance(thu, str):
		return None, 0
	m = message_from_string(thu)
	so = 0
	for p in m.walk():
		if p.is_multipart() or not p.get_filename() or p.get_content_disposition() != "attachment":
			continue
		if len(p.get_payload() or "") <= len(RUOT_THAY):
			continue
		if "Content-Transfer-Encoding" in p:
			p.replace_header("Content-Transfer-Encoding", "7bit")
		p.set_payload(RUOT_THAY)
		so += 1
	if not so:
		return None, 0
	try:
		return m.as_string(), so
	except (UnicodeError, LookupError):
		# Thư mã lạ không dựng lại được thì giữ nguyên bản gốc.
		return None, 0


def bang_can_thu(ds):
	"""Chọn bảng đáng gọn tệp: trống nhiều, không quá lớn. ds = [(tên, byte dùng, byte trống)].

	Bảng trống nhiều nhất làm trước, để hết giờ thì phần đáng nhất đã xong.
	"""
	chon = [(ten, trong) for ten, dung, trong in ds
		if ten not in KHONG_GON_TEP and int(trong or 0) >= TRONG_TOI_THIEU and int(dung or 0) <= BANG_TOI_DA]
	return [ten for ten, _ in sorted(chon, key=lambda x: (-int(x[1]), x[0]))]


def kiem_an_toan(bang=None):
	"""Chặn cứng: không doctype nghiệp vụ nào được lọt vào diện dọn.

	Ném ValueError chứ không trả về False, để người gọi không thể lỡ bỏ qua
	kết quả. Gọi ở đầu MỖI lần dọn, không chỉ trong bộ kiểm.
	"""
	bang = BANG_DON if bang is None else bang
	pham = sorted(set(bang) & KHONG_DUOC_DON)
	if pham:
		raise ValueError("doctype nghiep vu khong duoc don: " + ", ".join(pham))
	# Lịch sử của chứng từ không bao giờ bị XOÁ theo mốc ngắn; chứng từ chỉ
	# được gọn phần chụp lặp qua LOAI_GON.
	pham = sorted(set(VERSION_NGAN) & KHONG_DUOC_DON)
	if pham:
		raise ValueError("lich su chung tu khong duoc xoa: " + ", ".join(pham))
	if tuple(KHOA_BO) != ("added", "removed"):
		raise ValueError("chi duoc bo anh chup dong con")
	return True


def ten_bang(dt):
	"""Tên bảng SQL của một doctype ĐÃ KHAI trong BANG_DON.

	Tên bảng không tham số hoá được nên phải nối chuỗi vào câu lệnh, và đây
	là hàng rào cho đúng chỗ đó: chỉ doctype đã khai mới đi qua được.
	"""
	if dt not in BANG_DON:
		raise ValueError("doctype chua khai trong BANG_DON: %r" % (dt,))
	kiem_an_toan()
	return "tab" + dt


def can_gon(da_xoa):
	"""Xoá được bấy nhiêu dòng thì có đáng gọn tệp không."""
	try:
		n = int(da_xoa or 0)
	except (TypeError, ValueError):
		return False
	return n >= NGUONG_GON


# ------------------------------------------------------- phần cần Frappe

import frappe

from vagabond import ghi_moc


def _moc(so_ngay):
	from frappe.utils import add_days, nowdate

	return add_days(nowdate(), -int(so_ngay))


def _so_dong_vua_xoa():
	"""Đọc ROW_COUNT() của câu lệnh vừa chạy.

	PHẢI gọi NGAY SAU câu DELETE và TRƯỚC khi commit. COMMIT là một câu lệnh,
	nên sau nó ROW_COUNT() trả về giá trị của chính COMMIT chứ không phải của
	DELETE. Đọc sau commit là luôn thấy 0, vòng lặp dừng ngay ở lô đầu và
	nhịp dọn im lặng không làm gì cả.
	"""
	n = int(frappe.db.sql("select row_count()")[0][0])
	if n < 0:
		raise ValueError('Không xác định được số dòng vừa xóa. Dừng lô để đối chiếu.')
	return n


def don_mot_bang(dt, so_ngay=None, lo=None, tran=None):
	"""Xoá dần dòng cũ của MỘT bảng. Trả về số dòng đã xoá."""
	bang = ten_bang(dt)
	moc = _moc(BANG_DON[dt] if so_ngay is None else so_ngay)
	lo = int(lo or LO)
	tran = int(tran or TRAN_MOI_BANG)
	dieu_kien = "creation < %s"
	tham = [moc]
	cot = {'Version': 'ref_doctype', 'Deleted Document': 'deleted_doctype'}.get(dt)
	if cot:
		# Giữ cả lịch sử sửa và bản khôi phục của chứng từ thuộc vùng bảo vệ.
		# Không xác định được loại chứng từ thì cũng giữ lại để đối chiếu.
		dieu_kien += " and `%s` != '' and `%s` not in %%s" % (cot, cot)
		tham.append(tuple(sorted(KHONG_DUOC_DON)))
	da_xoa = 0
	while da_xoa < tran:
		con = min(lo, tran - da_xoa)
		try:
			frappe.db.sql(
				"delete from `%s` where %s limit %%s" % (bang, dieu_kien),
				tuple(tham + [con]),
			)
			xoa = _so_dong_vua_xoa()
			frappe.db.commit()
		except Exception:
			# Chỉ lô hiện tại còn lùi được; không nhận lỗi đọc số là xóa 0.
			frappe.db.rollback()
			raise
		da_xoa += xoa
		# Lô cuối trả về ít hơn số xin nghĩa là hết dòng cũ, dừng luôn chứ
		# đừng chạy thêm một câu DELETE rỗng.
		if xoa < con:
			break
	if can_gon(da_xoa):
		gon_tep(bang)
	return da_xoa


def gon_tep(bang):
	"""Thu tệp bảng lại sau khi xoá.

	Bọc bắt lỗi vì tài khoản database của site có thể không có quyền
	OPTIMIZE, và thiếu quyền thì chỉ là không co được tệp, không được phép
	làm hỏng cả nhịp dọn đã chạy xong phần việc chính.
	"""
	try:
		ket = frappe.db.sql("optimize table `%s`" % bang)
		# MariaDB có thể trả error/status rows mà không ném SQL exception.
		if (not ket or any(len(r) < 4 or str(r[2]).lower() in ('error', 'warning') for r in ket)
			or not any(str(r[2]).lower() == 'status' and str(r[3]).upper() == 'OK' for r in ket)):
			raise RuntimeError('OPTIMIZE không xác nhận status OK; chưa chứng minh tệp đã co.')
		frappe.db.commit()
		return True
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_dep_db: gon tep %s" % bang)
		return False


def don_version_ngan(dt, so_ngay=None, lo=None, tran=None):
	"""Xoá dần lịch sử sửa quá hạn của MỘT màn không phải chứng từ."""
	kiem_an_toan()
	if dt not in VERSION_NGAN:
		raise ValueError("doctype chua khai trong VERSION_NGAN: %r" % (dt,))
	moc = _moc(VERSION_NGAN[dt] if so_ngay is None else so_ngay)
	lo = int(lo or LO)
	tran = int(tran or TRAN_MOI_BANG)
	da_xoa = 0
	while da_xoa < tran:
		con = min(lo, tran - da_xoa)
		try:
			frappe.db.sql(
				"delete from `tabVersion` where ref_doctype = %s and creation < %s limit %s",
				(dt, moc, con),
			)
			xoa = _so_dong_vua_xoa()
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			raise
		da_xoa += xoa
		if xoa < con:
			break
	return da_xoa


def gon_khi_ghi(doc, method=None):
	"""Hook before_insert của Version: bỏ cặp dòng chụp lặp ngay lúc ghi.

	Lỗi ở đây không được làm hỏng việc lưu chứng từ của người dùng, nên bọc
	lại và để nguyên dữ liệu gốc; nhịp đêm sẽ đọc lại dòng đó.
	"""
	if doc.get("ref_doctype") not in LOAI_GON:
		return
	try:
		from frappe.utils import nowdate

		moi, _bot = gon_du_lieu(doc.get("data"), nowdate())
		if moi is not None:
			doc.data = moi
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_dep_db: gon khi ghi")


def gon_lich_su_lap(dt, so_ngay=None, lo=None, tran=None):
	"""Gọn lịch sử chụp lặp đã có của MỘT loại chứng từ. Không xoá dòng nào.

	Trả về {"so_dong": số lịch sử đã gọn, "byte": số byte bớt được}.
	"""
	from frappe.utils import nowdate

	kiem_an_toan()
	if dt not in LOAI_GON:
		raise ValueError("doctype chua khai trong LOAI_GON: %r" % (dt,))
	moc = _moc(NGAY_GON_CU if so_ngay is None else so_ngay)
	lo = int(lo or LO_GON)
	tran = int(tran or TRAN_GON)
	hom_nay = nowdate()
	so_dong = byte = 0
	# Góp ý Codex 4400115951 (P2): dòng đã gọn mà vẫn dài, hay dòng chỉ có thay
	# đổi thật không gọn được, không được chiếm trần mỗi đêm. Con trỏ (giờ tạo,
	# tên) của dòng cuối đã đọc lưu lại giữa các đêm, cùng giao dịch với lô vừa
	# gọn, nên mỗi dòng chỉ đọc một lần và đêm sau đọc tiếp từ chỗ dừng.
	khoa_con_tro = CON_TRO % dt
	tao, ten = _doc_con_tro(frappe.db.get_global(khoa_con_tro))
	da_doc = 0
	while da_doc < tran:
		ds = frappe.db.sql(
			"select name, data, creation from `tabVersion` where ref_doctype = %s"
			" and creation < %s and length(data) > %s and (creation > %s or (creation = %s and name > %s))"
			" order by creation, name limit %s",
			(dt, moc, NGUONG_BYTE, tao, tao, ten, min(lo, tran - da_doc)),
			as_dict=True,
		)
		if not ds:
			break
		try:
			for r in ds:
				moi, bot = gon_du_lieu(r.data, hom_nay)
				if moi is None:
					continue
				frappe.db.sql(
					"update `tabVersion` set data = %s where name = %s and ref_doctype = %s",
					(moi, r.name, dt),
				)
				so_dong += 1
				byte += bot
			tao, ten = str(ds[-1].creation), ds[-1].name
			ghi_moc.ghi(khoa_con_tro, "%s|%s" % (tao, ten))
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			raise
		da_doc += len(ds)
	return {"so_dong": so_dong, "byte": byte}


def bo_tep_thu_da_gui(so_ngay=None, tran=None):
	"""Bỏ ruột tệp kèm của thư ĐÃ GỬI quá hạn. Trả về số thư đã gọn.

	Chỉ thư trạng thái Sent: thư còn chờ hay lỗi phải giữ tệp để gửi lại được.
	"""
	moc = _moc(NGAY_GIU_TEP_THU if so_ngay is None else so_ngay)
	# Con trỏ như phần lịch sử: thư không có gì để bỏ chỉ được xét một lần, không
	# chiếm trần của các đêm sau (Codex 5121033064).
	tao, ten_cuoi = _doc_con_tro(frappe.db.get_global(CON_TRO_THU))
	ds = frappe.db.sql(
		"select name, creation from `tabEmail Queue` where status = 'Sent' and creation < %s and length(message) > %s"
		" and (creation > %s or (creation = %s and name > %s)) order by creation, name limit %s",
		(moc, NGUONG_THU, tao, tao, ten_cuoi, int(tran or TRAN_THU)),
	)
	so = 0
	for ten, luc in ds:
		thu = frappe.db.sql("select message from `tabEmail Queue` where name = %s and status = 'Sent'", (ten,))
		moi, bo = bo_tep_trong_thu(thu[0][0] if thu else None)
		try:
			if bo:
				frappe.db.sql("update `tabEmail Queue` set message = %s where name = %s and status = 'Sent'", (moi, ten))
			ghi_moc.ghi(CON_TRO_THU, "%s|%s" % (luc, ten))
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			raise
		so += 1 if bo else 0
	return so


def thu_cho_trong():
	"""Nhịp 03:50 sáng Chủ nhật: gọn tệp các bảng đang giữ nhiều chỗ trống.

	KHÔNG whitelist. Không đổi dữ liệu. Chờ khoá tối đa 5 giây mỗi bảng, để bảng
	đang có người dùng thì bỏ qua chứ không xếp hàng chặn người đó.
	"""
	import time

	ds = bang_can_thu(frappe.db.sql(
		"select table_name, data_length + index_length, data_free from information_schema.tables"
		" where table_schema = database() and table_type = 'BASE TABLE'"))
	cu = frappe.db.sql("select @@session.lock_wait_timeout")[0][0]
	het = time.monotonic() + GIAY_TOI_DA
	xong = []
	frappe.db.sql("set session lock_wait_timeout = 5")
	try:
		for ten in ds:
			if time.monotonic() >= het:
				break
			if gon_tep(ten):
				xong.append(ten)
	finally:
		frappe.db.sql("set session lock_wait_timeout = %s", (int(cu),))
	return xong


def don_dep_hang_ngay():
	"""Nhịp đêm 03:20. KHÔNG whitelist: chỉ scheduler gọi.

	Một bảng hỏng không được kéo theo hai bảng còn lại, nên mỗi bảng bọc lỗi
	riêng và vẫn ghi lại để sáng ra đọc được.
	"""
	kiem_an_toan()
	ket = {}
	for dt in BANG_DON:
		try:
			ket[dt] = don_mot_bang(dt)
		except Exception:
			ket[dt] = None  # Không biết kết quả đầy đủ, khác với thành công xóa 0.
			frappe.log_error(frappe.get_traceback(), "don_dep_db: don %s" % dt)
	xoa_ngan = byte = 0
	for dt in VERSION_NGAN:
		khoa = "Lịch sử %s" % dt
		try:
			ket[khoa] = don_version_ngan(dt)
			xoa_ngan += ket[khoa]
		except Exception:
			ket[khoa] = None
			frappe.log_error(frappe.get_traceback(), "don_dep_db: lich su %s" % dt)
	for dt in LOAI_GON:
		khoa = "Gọn lịch sử chụp lặp %s" % dt
		try:
			r = gon_lich_su_lap(dt)
			ket[khoa] = r["so_dong"]
			byte += r["byte"]
		except Exception:
			ket[khoa] = None
			frappe.log_error(frappe.get_traceback(), "don_dep_db: gon %s" % dt)
	try:
		ket["Bỏ tệp kèm trong thư đã gửi"] = bo_tep_thu_da_gui()
	except Exception:
		ket["Bỏ tệp kèm trong thư đã gửi"] = None
		frappe.log_error(frappe.get_traceback(), "don_dep_db: thu da gui")
	# Xoá và gọn chỉ trả chỗ trống lại cho chính tệp bảng; phải dựng lại
	# bảng thì con số trên Frappe Cloud mới tụt.
	if can_gon(xoa_ngan) or byte >= NGUONG_GON_BYTE:
		gon_tep("tabVersion")
	return ket


def _chan_neu_khong_phai_quan_tri():
	if "System Manager" not in (frappe.get_roles() or []):
		frappe.throw("Chỉ System Manager mới chạy và xem được phần dọn cơ sở dữ liệu.")


@frappe.whitelist(methods=['POST'])
def don_dep_ngay_bay_gio():
	"""Nút bấm tay, dùng khi Frappe Cloud đang cảnh báo mà chưa tới 03:20."""
	_chan_neu_khong_phai_quan_tri()
	ket = don_dep_hang_ngay()
	loi = [dt for dt, so in ket.items() if so is None]
	if loi:
		frappe.msgprint('Chưa dọn xong: %s. Một số lô có thể đã xóa; mở Error Log mục don_dep_db để đối chiếu.' % ', '.join(loi))
	return ket


@frappe.whitelist()
def do_dung_luong(so_bang=15):
	"""Các bảng to nhất, để khỏi phải đi mò lại báo cáo của khung mỗi lần."""
	_chan_neu_khong_phai_quan_tri()
	try:
		n = int(so_bang or 15)
	except (TypeError, ValueError):
		n = 15
	n = max(1, min(n, 100))
	return frappe.db.sql(
		"""
		select table_name as bang,
			round((data_length + index_length) / 1024 / 1024, 2) as mb
		from information_schema.tables
		where table_schema = database()
		order by (data_length + index_length) desc
		limit %s
		""",
		(n,),
		as_dict=True,
	)
