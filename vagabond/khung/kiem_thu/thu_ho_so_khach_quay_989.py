"""v989 (quầy TCV 23/12/2026): "khách tạo hôm qua, hôm nay nhập số không ra".

Đo trên site: khách mới gõ tên và số ở màn Tính tiền, hay xác minh số trên trang
thành viên mà không bấm Lưu hồ sơ, đều KHÔNG có hồ sơ khách. Màn lại im lặng nên
thu ngân tưởng đã lưu. Các ca chốt: có số là có hồ sơ, một số một hồ sơ, đơn app
không tạo, lỗi tạo hồ sơ không chặn bán hàng, màn nói rõ số đang ra sao.
Dữ liệu giả. Phần chạm ERPNext thật ở kiem_that/thu_ho_so_khach_quay_989.py.
"""
import ast
import json
import re
import subprocess
import sys
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
_rl = types.ModuleType("frappe.rate_limiter")
_rl.rate_limit = lambda *a, **k: (lambda f: f)
sys.modules.setdefault("frappe.rate_limiter", _rl)

from vagabond import lib  # noqa: E402
from vagabond import thanh_vien as tv  # noqa: E402
from vagabond.khung.kiem_thu.thu_su_co_290 import nap  # noqa: E402

GOI = Path(__file__).resolve().parents[2]


@ca("v989 hồ sơ khách: đọc đúng tên và số thu ngân đã gõ trong ghi chú hoá đơn quầy; ghi chú khác thì bỏ qua")
def _ghi_chu():
	doc = tv.khach_trong_ghi_chu
	la("đủ tên và số", doc("Tại chỗ #ABC123 - Lan Giả - 0901234567 - Quầy TCV"), ("0901234567", "Lan Giả"))
	la("tên có dấu gạch, số có +84 và khoảng trắng",
		doc("Mang về #A-1 - Chị Lan - VP Giả - +84 901 234 567 - Quầy NVT"), ("0901234567", "Chị Lan - VP Giả"))
	la("không gõ tên: để trống, hồ sơ tự đặt tên tạm", doc("Tại chỗ #A1 - Khách lẻ - 0901234567 - Quầy TCV"), ("0901234567", ""))
	la("dòng ghi chú phía dưới không lẫn vào", doc("Tại chỗ #A1 - Lan - 0901234567 - Quầy TCV\nKM: giảm 10%"), ("0901234567", "Lan"))
	for x in ("Tại chỗ #A1 - Khách lẻ - Quầy TCV", "Tại chỗ #A1 - Lan - 0951234567 - Quầy TCV",
			"Pancake #9 - Lan - 0901234567", "", None):
		la("bỏ qua: %r" % (x,), doc(x), ("", ""))


class _Db:
	def __init__(self, khoa=1):
		self.viec, self.khoa = [], khoa

	def commit(self):
		self.viec.append("commit")

	def rollback(self):
		self.viec.append("rollback")

	def sql(self, cau, so=None):
		self.viec.append("khoá" if "get_lock" in cau else "mở khoá")
		return [[self.khoa]]


def _ghi_danh(tao, khoa=1, so="0901 234 567"):
	db, loi = _Db(khoa), []

	def t(noi_dia, ten):
		db.viec.append("tạo")
		return tao(noi_dia, ten)
	with um.patch.object(tv.frappe, "db", db, create=True), um.patch.object(tv, "_khach_hoac_tao", t), \
			um.patch.object(tv.frappe, "log_error", lambda *a, **k: loi.append(1), create=True), \
			um.patch.object(tv.frappe, "get_traceback", lambda: "", create=True):
		return tv.ghi_danh(so, "Lan"), db.viec, len(loi)


@ca("v989 hồ sơ khách: khoá theo số rồi mới đọc và tạo, ghi xong mới mở khoá; lỗi thì lùi sạch, không ném ra ngoài")
def _khoa():
	la("đường thường", _ghi_danh(lambda s, t: (s + t, "")), (("0901234567Lan", ""), ["commit", "khoá", "tạo", "commit", "mở khoá"], 0))
	la("trùng hồ sơ: không đoán", _ghi_danh(lambda s, t: (None, "can_doi_chieu"))[0], ("", "can_doi_chieu"))

	def hong(s, t):
		raise RuntimeError("giả")
	la("lỗi: lùi, ghi lỗi, mở khoá", _ghi_danh(hong), (("", "khong_tao_duoc"), ["commit", "khoá", "tạo", "rollback", "mở khoá"], 1))
	la("không lấy được khoá: không tạo, không mở khoá của người khác", _ghi_danh(hong, khoa=0), (("", "dang_ban"), ["commit", "khoá"], 0))
	la("số sai: không chạm hệ", _ghi_danh(hong, so="12345"), (("", "so_khong_dung"), [], 0))


@ca("v989 hồ sơ khách: chỉ khách tại chỗ và mang về chưa chọn hồ sơ mới tạo; đơn app, đơn web xác nhận ở quầy thì không")
def _khi_nao():
	# ban_hang.py kéo requests, CI không có: nạp đúng hàm và hằng số thật từ mã nguồn.
	cay = ast.parse((GOI / "ban_hang.py").read_text(encoding="utf-8"))
	nguon_tao = next(ast.literal_eval(n.value) for n in cay.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "NGUON_TAO_KHACH")
	la("nguồn được tạo hồ sơ", nguon_tao, ("Tại chỗ", "Mang về"))
	goi, doi = [], []

	def thu(co_luat=None, **k):
		goi.clear()
		doi.clear()
		gia = types.SimpleNamespace(flags=types.SimpleNamespace(get=lambda x: co_luat))
		ham = nap("ban_hang.py", "_khach_moi_tai_quay", {"frappe": gia, "NGUON_TAO_KHACH": nguon_tao})
		with um.patch.object(tv, "ghi_danh", lambda so, ten: goi.append((so, ten)) or ("KL1", "")):
			with um.patch.object(tv, "dat_ten_that", lambda *a: doi.append(a), create=True):
				return ham(**dict(dict(nguon="Tại chỗ", dien_thoai="0901234567", ten="Lan"), **k)), len(goi)
	la("tại chỗ", thu(), ("KL1", 1))
	la("mang về", thu(nguon="Mang về"), ("KL1", 1))
	for ten, k in (("app giao hàng", dict(nguon="GrabFood")), ("WEBORDER", dict(nguon="WEBORDER")), ("đã chọn khách", dict(khach_ma="KL9")),
			("bán công nợ", dict(khach_no="KS1")), ("không có số", dict(dien_thoai=" ")), ("đơn web mượn nguồn", dict(co_luat="WEBORDER"))):
		la(ten, thu(**k), ("", 0))
		la(ten + ": chỉ khách đã chọn mới xét đổi tên tạm", doi, [("KL9", "0901234567", "Lan")] if "khach_ma" in k else [])
	thu(nguon="GrabFood", khach_ma="KL9")
	la("đơn app đã gắn khách: không đổi tên", doi, [])


@ca("v989 Codex #967: gõ số, màn tự gắn hồ sơ tên tạm, thu ngân gõ tên thật rồi lưu thì hồ sơ đổi tên; số không phải của khách đó hay tên thật có sẵn thì giữ")
def _ten_tam_da_gan():
	def thu(ten_cu="Khách 4567", so="0901 234 567", ten="Lan Giả", hong=False):
		viec = []

		def doc(dt, ma, cot=None, **k):
			if cot == "customer_primary_contact":
				return "LH1"
			viec.append("khoá dòng" if k.get("for_update") else "đọc")
			return ten_cu if cot == "customer_name" else {"name": ma, "customer_name": ten_cu, "mobile_no": "0901234567"}

		def ghi(dt, ma, v, **k):
			if hong:
				raise RuntimeError("giả")
			viec.append(v)
		db = types.SimpleNamespace(commit=lambda: viec.append("commit"), rollback=lambda: viec.append("rollback"), get_value=doc, set_value=ghi)
		with um.patch.object(tv.frappe, "db", db, create=True), um.patch.object(tv.frappe, "log_error", lambda *a, **k: None, create=True), \
				um.patch.object(tv.frappe, "get_traceback", lambda: "", create=True):
			tv.dat_ten_that("KL1", so, ten)
		return viec
	la("đổi tên, đọc lại sau khoá", thu(), ["commit", "đọc", "khoá dòng", {"customer_name": "Lan Giả"}, {"first_name": "Lan", "last_name": "Giả"}, "commit"])
	for nhan, k in (("số của người khác", dict(so="0909999999")), ("đã có tên thật", dict(ten_cu="Chị Mai Giả")),
			("không gõ tên", dict(ten="")), ("để nguyên tên tạm", dict(ten="Khách 4567"))):
		dung(nhan, not [v for v in thu(**k) if isinstance(v, dict)])
	la("lỗi thì lùi, không ném ra chặn bán", thu(hong=True)[-1], "rollback")


@ca("v989 Codex #967: hồ sơ đang mang tên máy tự đặt thì đổi sang tên thật khi khách khai hay thu ngân gõ; tên thật có sẵn thì giữ")
def _ten_tam():
	def thu(ten_cu, ten_moi):
		ghi = []
		db = types.SimpleNamespace(set_value=lambda dt, ma, v, **k: ghi.append((dt, ma, v)), get_value=lambda dt, ma, cot, **k: ten_cu if cot == "customer_name" else "LH1")
		with um.patch.object(tv.frappe, "db", db, create=True), \
				um.patch.object(tv, "_dn", lambda: types.SimpleNamespace(_sdt_noi_dia=lambda s: s)), \
				um.patch.object(tv, "_khach_cua_so", lambda s: ({"name": "KL1", "customer_name": ten_cu}, "")):
			la("vẫn đúng khách", tv._khach_hoac_tao("0901234567", ten_moi), ("KL1", ""))
		return ghi
	la("tên tạm thành tên thật, cả liên hệ", thu("Khách 4567", "Lan Anh Giả"), [
		("Customer", "KL1", {"customer_name": "Lan Anh Giả"}), ("Contact", "LH1", {"first_name": "Lan Anh", "last_name": "Giả"})])
	la("tên thật có sẵn: giữ", thu("Chị Lan Giả", "Tên khác"), [])
	for ten in ("", "0901234567", "Khách 9999"):
		la("không có tên thật để đổi: %r" % ten, thu("Khách 4567", ten), [])


@ca("v989 thu ngân gõ số vào chỗ tên thì hồ sơ không mang tên là dãy số")
def _ten_la_so():
	nhan = []
	with um.patch.object(tv.frappe, "db", _Db(), create=True), \
			um.patch.object(tv, "_khach_hoac_tao", lambda s, t: nhan.append(t) or ("KL1", "")):
		for t in ("0901234567", " Lan   Giả ", "a" * 80):
			tv.ghi_danh("0901234567", t)
	la("tên đưa vào hồ sơ", nhan, ["", "Lan Giả", "a" * 60])


@ca("v989 tạo bù: chỉ tạo số chưa có hồ sơ, số đã có thì bỏ qua, một số hỏng không làm dừng các số sau")
def _bu():
	da = []
	with um.patch.object(tv, "_khach_cua_so", lambda s: (({"name": "KL1"} if s == "0901234567" else None), "")), \
			um.patch.object(tv, "ghi_danh", lambda s, t: da.append((s, t)) or (("", "can_doi_chieu") if s == "0912345678" else ("KL2", ""))):
		kq = tv.bu_ho_so({"0901234567": "Có", "0912345678": "Trùng", "0989654321": "Mới"})
	la("đếm", kq, {"tong": 3, "tao": 1, "co_san": 1, "bo_qua": 1})
	la("không đụng số đã có", da, [("0912345678", "Trùng"), ("0989654321", "Mới")])


@ca("v989 đầu số di động trên màn quầy khớp đúng danh sách của máy chủ")
def _dau_so():
	src = (GOI / "public/js/bep/10-bill-quay.js").read_text(encoding="utf-8")
	mau = re.search(r"return /(\^0\(.*?\$)/\.test", src).group(1)
	la("cùng tập đầu số", {"%02d" % i for i in range(100) if re.match(mau, "0%02d1234567" % i)}, set(lib.DAU_SO))


@ca("v989 màn Tính tiền: nhập số khách mới, số trùng, số sai, lỗi mạng đều nói rõ; số gõ nhầm ô tên chuyển được bằng một nút")
def _man():
	r = subprocess.run(["node", str(GOI / "khung/kiem_thu/hanh_vi/ho_so_khach_quay_989.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:400], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	dung("số mới: " + k["moi"], "Số mới" in k["moi"] and "Lưu hoá đơn" in k["moi"])
	la("vẽ lại màn câu còn nguyên", k["ve_lai_con"], True)
	la("đang sửa số: câu cũ mất", k["dang_sua"], "")
	la("hoá đơn mới: không còn câu cũ", k["hoa_don_moi"], "")
	dung("hai hồ sơ", "Có 2 hồ sơ" in k["nhieu"][0] and k["nhieu"][1] == "")
	dung("số ở danh bạ khách khác", "Công ty Giả C" in k["khac"][0] and k["khac"][1] == "")
	dung("số sai, không hỏi máy chủ", "chưa đúng" in k["sai"][0] and k["sai"][1] == 0)
	la("xoá số: hết câu", k["xoa_trang"], "")
	dung("lỗi mạng", "mất mạng" in k["loi"])
	la("đúng một hồ sơ: gắn luôn", k["mot"], ["", "KL1", 1])
	la("đơn app: không hứa tạo hồ sơ", k["app"], "")
	dung("câu trả lời muộn của số cũ không đè số mới", "Số mới" in k["tra_loi_muon"][0] and k["tra_loi_muon"][1] == "")
	la("có nút chuyển số", k["co_nut"], True)
	la("bấm: số sang đúng ô, ô tên trống", k["sau_bam"][:4], ["", "0901234567", "0901234567", ""])
	dung("báo số mới ngay", "Số mới" in k["sau_bam"][4])
	la("gõ tên thường hay đơn app không có nút", (k["ten_thuong_khong_nut"], k["app_khong_nut"]), (True, True))
	la("Codex #967 đang gắn khách A: gỡ A cùng hạng, vé điểm, khuyến mãi; giữ đúng số mới",
		k["dang_gan"], ["", "", "", "0901234567", None, None])
	la("trả vé điểm của A cho máy chủ, vẽ lại màn", k["dang_gan_ve"], [["VE-A"], 1])
	dung("màn báo số mới", "Số mới" in k["dang_gan_chu"])
	la("bán công nợ: không có nút", k["cong_no_khong_nut"], True)
	man = (GOI / "public/js/bep/09-tinh-tien-quay.js").read_text(encoding="utf-8")
	dung("màn thật có chỗ hiện câu", '<div id="posSdtBao" aria-live="polite">\' + posSdtBaoHtml()' in man)
