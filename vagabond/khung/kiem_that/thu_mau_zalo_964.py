"""v964 ca TÍCH HỢP màn Mẫu tin Zalo trên doctype Vagabond Mau Zalo thật.

Không gọi Zalo: mọi lời gọi ra ngoài đi qua mau_zalo._goi và _doc_mau đã được thay. Ca chỉ
đụng bản soạn do chính ca tạo, không ghi bộ nhớ đệm danh sách mẫu của site. Lùi về điểm lưu.
"""

from datetime import timedelta
from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that.nen import ca, dung, la


O_CD = "zns_template_moi_nv"


def _mau(ten):
	return {"ten_mau": ten, "loai_tin": "1", "tieu_de": "Bánh của bạn đã sẵn sàng", "doan": ["Chào <ten_khach>, đơn <ma_don> đã sẵn sàng."],
		"bang": [], "doan_cuoi": "", "nut": [{"loai": "1", "chu": "Xem cửa hàng", "den": "https://vi-du.vn"}], "ghi_chu": "", "o": []}


def _bi_chan(ham):
	try:
		ham()
	except frappe.ValidationError:
		return True
	return False


@ca("v964 thật: lưu nháp, gửi duyệt, mất mạng rồi hỏi lại trên doctype thật; danh sách và chỗ đang dùng đọc được; không gọi Zalo thật")
def _mau_zalo_964():
	from vagabond import mau_zalo as mz, zalo, zalo_kich_ban as zk

	ten = "Mẫu kiểm 964 " + frappe.generate_hash(length=6)
	tra, goi, co = {"v": {"error": -1, "da_gui": 1, "message": "đứt mạng"}}, [], []

	def api(cach, duong, params=None, than=None, tep=None):
		if duong == "/template/all":
			return {"error": 0, "data": co}
		goi.append((duong, than))
		return tra["v"]

	# Luật #592: không đọc bản ghi thật. Bảng bản soạn chỉ trả dòng của ca; bảng kịch bản hỏi bằng
	# tên không có (vẫn chạy SQL thật nên cột sai là đỏ); mã mẫu trong Cài đặt là giá trị giả.
	cua_ca, hoi = [], []
	doc_goc, single_goc = frappe.get_all, frappe.db.get_single_value

	def doc_ca(dt, *a, **k):
		if dt in (mz.DT, zk.DT_KB):
			hoi.append(dt)
			k["filters"] = {"name": ["in", (cua_ca if dt == mz.DT else []) or ["KIEM964-KHONG-CO"]]}
		return doc_goc(dt, *a, **k)

	def single(dt, o, *a, **k):
		if dt == "Vagabond Settings" and o.startswith("zns_template_"):
			return "990000964" if o == O_CD else ""
		return single_goc(dt, o, *a, **k)

	la("cửa kiểm thật chặn lời gọi quản lý mẫu", zalo.goi_api("GET", "/template/all")["da_gui"], 0)
	la("cửa kiểm thật chặn đọc mẫu", zalo.doc_mau("1")["ok"], 0)
	with patch.object(mz, "_goi", api), patch.object(mz, "_logo", lambda: ["S", "T"]), patch.object(mz, "_mau_nho", lambda moi: (co, True, "")), \
		patch.object(frappe, "get_all", side_effect=doc_ca), patch.object(frappe.db, "get_single_value", side_effect=single):
		b = mz.luu_ban(mau=frappe.as_json(_mau(ten)))
		cua_ca.append(b["name"])
		la("lưu được, không còn lỗi", b["loi"], [])
		la("ô tự điền giữ qua cơ sở dữ liệu", [o["ten"] for o in mz.mo_ban(b["name"])["ban"]["mau"]["o"]], ["ten_khach", "ma_don"])
		dung("màn cũ không ghi đè", _bi_chan(lambda: mz.luu_ban(b["name"], _mau(ten), "2000-01-01 00:00:00")))
		r = mz.gui_duyet(b["name"], b["modified"])
		la("mất mạng: giữ Đang gửi", (r["ok"], frappe.db.get_value(mz.DT, b["name"], "trang_thai")), (0, "Đang gửi"))
		dung("chưa cho gửi lại", _bi_chan(lambda: mz.gui_duyet(b["name"])))
		dung("chưa đủ 2 phút", _bi_chan(lambda: mz.hoi_lai(b["name"])))
		frappe.db.set_value(mz.DT, b["name"], "luc_gui", frappe.utils.now_datetime() - timedelta(minutes=5), update_modified=False)
		co.append({"templateId": 990000964, "templateName": ten, "status": "PENDING_REVIEW", "createdTime": 1797897600000})
		la("Zalo đã nhận: nối mã", mz.hoi_lai(b["name"])["ma_mau"], "990000964")
		la("gọi tạo mẫu đúng một lần", [x[0] for x in goi], ["/template/create"])
		d = mz.ds(tim="990000964")
		la("danh sách thấy mẫu, nối bản soạn", [(x["ma"], x["ban"], x["tt"]) for x in d["ds"]], [("990000964", b["name"], "PENDING_REVIEW")])
		la("cả danh sách chỉ có dòng của ca", d["tong"], 1)
		la("chỗ đang dùng lấy từ ô mã mẫu trong Cài đặt", len(d["ds"][0]["dung"]), 1)
		la("hai bảng đều đi qua bộ lọc của ca", hoi, [mz.DT, zk.DT_KB])
		n = mz.luu_ban(mau=_mau(ten + " b"))
		dung("xoá từ màn cũ bị chặn", _bi_chan(lambda: mz.xoa_ban(n["name"], "2000-01-01 00:00:00")))
		mz.xoa_ban(n["name"], n["modified"])
		dung("xoá nháp", not frappe.db.exists(mz.DT, n["name"]))


@ca("v1196 thật: gửi mẫu có hình đầu tin đọc đúng tệp công khai của ca, cắt 16:9 rồi mới tạo mẫu; tệp riêng tư thì dừng, bản còn nháp")
def _hinh_dau_tin_1196():
	import io

	from PIL import Image

	from vagabond import mau_zalo as mz

	khoa, goi = frappe.generate_hash(length=8), []
	b = io.BytesIO()
	Image.new("RGB", (900, 900), (30, 90, 160)).save(b, "PNG")

	def tep(rieng):
		return frappe.get_doc({"doctype": "File", "file_name": "kiem1196-%s-%d.png" % (khoa, rieng), "is_private": rieng, "content": b.getvalue() + khoa.encode() + bytes([rieng])}).insert(ignore_permissions=True)

	def api(cach, duong, params=None, than=None, tep=None):
		goi.append((duong, than, tep))
		return {"error": 0, "data": [] if duong == "/template/all" else {"media_id": "HINH1196", "template_id": "990001196"}}

	cong, rieng = tep(0), tep(1)
	with patch.object(mz, "_goi", api):
		n = mz.luu_ban(mau=dict(_mau("Mẫu kiểm 1196 " + khoa), anh=cong.file_url))
		la("lưu được", n["loi"], [])
		la("hình giữ qua cơ sở dữ liệu", mz.mo_ban(n["name"])["ban"]["mau"]["anh"], cong.file_url)
		la("Zalo nhận", mz.gui_duyet(n["name"])["ma_mau"], "990001196")
		la("tải hình trước, tạo mẫu sau, không tải logo", [x[0] for x in goi], ["/template/all", "/upload/image", "/template/create"])
		la("hình đúng khung", Image.open(io.BytesIO(goi[1][2][1])).size, (1200, 675))
		la("mẫu mang đúng hình", goi[2][1]["layout"]["header"]["components"], [{"IMAGES": {"items": [{"type": "IMAGE", "media_id": "HINH1196"}]}}])
		del goi[:]
		r = mz.luu_ban(mau=dict(_mau("Mẫu kiểm 1196 b " + khoa), anh="/files/" + rieng.file_url.split("/")[-1]))
		dung("tệp riêng tư bị chặn", _bi_chan(lambda: mz.gui_duyet(r["name"])))
		la("chưa tạo mẫu, còn nháp", ([x[0] for x in goi], frappe.db.get_value(mz.DT, r["name"], "trang_thai")), (["/template/all"], "Nháp"))
