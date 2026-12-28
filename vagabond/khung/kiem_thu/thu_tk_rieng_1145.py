"""v1145 Mỗi đơn một số tài khoản riêng (anh Việt 27/12/2026), tầng khung: tách danh sách số, cấp xoay vòng, chọn đơn
nhận tiền theo số, nhận nội dung bị khách sửa. Ghi thật ở kiem_that/thu_tk_rieng_1145. Số tài khoản giả."""

import datetime
import json
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la, nem

frappe = gia_lap()

from vagabond import doi_soat_ck, tai_khoan  # noqa: E402
from vagabond import noi_tien_don as N  # noqa: E402
from vagabond import tk_rieng as R  # noqa: E402

GOC = datetime.datetime(2027, 1, 3, 9)
A, B, C = "VQRQKIEM0001", "VQRQKIEM0002", "VQRQKIEM0003"


def _gio(n):
	return GOC + datetime.timedelta(hours=n)


@ca("v1145 tách danh sách số dán vào: xuống dòng, phẩy, chữ thường, trùng; số sai dạng tách riêng")
def _tach():
	la("lẫn lộn", R.tach("%s\n%s, %s\r\n\n%s; 0123456789 VQR12" % (A, B.lower(), A, C)), ([A, B, C], ["0123456789", "VQR12"]))
	la("danh sách, rỗng", (R.tach([A, B]), R.tach(""), R.tach(None)), (([A, B], []), ([], []), ([], [])))


@ca("v1145 cấp xoay vòng: số chưa dùng trước; đơn xong thì nghỉ 24 giờ, đơn chưa trả thì giữ 72 giờ; hết số thì rỗng; xét đơn cầm gần nhất")
def _cap():
	def d(ma, stk, gio, xong=0):
		return {"ma": ma, "stk": stk, "luc": _gio(gio), "xong": xong}
	la("chưa dùng", R.chon_so([A, B], [d("1", A, 0)], _gio(1)), B)
	la("đơn chưa trả, 71 và 72 giờ", (R.chon_so([A], [d("1", A, 0)], _gio(71.9)), R.chon_so([A], [d("1", A, 0)], _gio(72))), ("", A))
	la("đơn xong, 23 và 24 giờ", (R.chon_so([A], [d("1", A, 0, 1)], _gio(23.9)), R.chon_so([A], [d("1", A, 0, 1)], _gio(24))), ("", A))
	la("nghỉ lâu nhất trước", R.chon_so([A, B, C], [d("1", A, 5, 1), d("2", B, 1, 1), d("3", C, 3, 1)], _gio(80)), B)
	la("đơn cầm gần nhất mới tính", R.chon_so([A], [d("1", A, 0, 1), d("2", A, 90)], _gio(100)), "")
	la("nghỉ tính từ lúc đơn xong", [R.chon_so([A], [dict(d("1", A, 0, 1), nghi_tu=_gio(50))], _gio(x)) for x in (73.9, 74)], ["", A])
	la("chưa khai", R.chon_so([], [], GOC), "")


@ca("v1145 chọn đơn theo số: đúng số tài khoản, đúng số tiền, tiền về sau lúc cấp; đơn cũ từng cầm số vẫn nhận được; hai đơn cùng khớp thì thôi")
def _chon():
	def d(ma, stk, con, gio=0, nhan=1, tung=()):
		return {"ma": ma, "stk": stk, "con": con, "tung": list(tung), "stk_luc": _gio(gio), "nhan": nhan}

	def g(stk, tien, gio=1):
		return {"stk": stk, "tien": tien, "luc": _gio(gio), "co_gio": 1, "ngay": None}
	la("đúng, hai đơn cùng số tiền khác số tài khoản", R.chon_don(g(B, 500000), [d("1", A, 500000), d("2", B, 500000)]), "2")
	la("sai số tiền", R.chon_don(g(A, 400000), [d("1", A, 500000)]), "")
	la("tiền về trước lúc cấp số", R.chon_don(g(A, 500000), [d("1", A, 500000, 2)]), "")
	la("số đã sang đơn khác, khách đơn cũ trả trễ", R.chon_don(g(A, 500000, 90), [d("1", A, 500000), d("2", A, 300000, 80)]), "1")
	la("hai đơn cùng số tài khoản, cùng số tiền", R.chon_don(g(A, 500000, 90), [d("1", A, 500000), d("2", A, 500000, 80)]), "")
	la("sổ thu trang bánh không chờ số này", R.chon_don(g(A, 500000), [d("1", A, 500000, nhan=0)]), "")
	la("đơn cũ đã huỷ hay đã trả đúng số tiền này: không đoán", [R.chon_don(g(A, 500000, 90), [x, d("2", A, 500000, 80)])
		for x in (d("1", A, 500000, nhan=0), d("1", A, 0, nhan=0, tung=[500000]))], ["", ""])
	la("đơn cũ khác số tiền thì không vướng", R.chon_don(g(A, 500000, 90), [d("1", A, 0, nhan=0, tung=[300000]), d("2", A, 500000, 80)]), "2")
	la("đơn cũ sửa còn 300.000 nhưng mã QR đã gửi ghi 500.000", R.chon_don(g(A, 500000, 90), [d("1", A, 300000, tung=[300000, 500000]), d("2", A, 500000, 80)]), "")
	la("trả một phần: đúng phần còn thiếu thì nhận, đúng tổng thì thôi", [R.chon_don(g(A, x), [d("1", A, 200000, tung=[500000])]) for x in (200000, 500000)], ["1", ""])
	la("đơn chưa có số", R.chon_don(g("", 500000), [d("1", "", 500000)]), "")


@ca("v1145 nội dung bị sửa: xoá hết, xoá bớt mã, chen khoảng trắng vẫn là của đơn; mang mã chứng từ khác thì nhường mã đó")
def _noi_dung():
	ma, dau = "VGB2701E0037", "QKIEM0001  SEPAY00001 1  "
	for x in ("", "KHACH GIA chuyen tien", "banh kem QR", "VGB2701E00", "VGB2701", "VGB 2701 E0037", "vgb2701e0037", "VGB2701E003 KHACH GIA"):
		la("của đơn: " + x, N.khong_ma_so_rieng(dau + x, A, ma), True)
	for x in ("VGB2701E0099", "VGB 2701 E0099", "VGBAC345", "DNTT-27-01-00001", "BSI27010001", "VGB2701E00371"):
		la("mã khác: " + x, N.khong_ma_so_rieng(dau + x, A, ma), False)
	la("số tài khoản tình cờ giống mã phiếu", N.khong_ma_so_rieng("QBSI270101  SEPAY00001 1 x", "VQRQBSI270101", ma), True)
	la("nhận ra số trong sao kê, không nhầm số gần giống", (R.so_trong("Qkiem0001  SEPAY00001 1", [B, A]), R.so_trong("QKIEM0009 x", [A, B]), R.so_trong(None, [A])), (A, "", ""))
	la("tài khoản thường không để lại dấu", R.so_trong(" chuyen tien ", ["0123456789", None]), "")
	la("số này là phần đầu của số kia", [R.so_trong(x + "  SEPAY00001 1", [A, A + "2"]) for x in ("QKIEM0001", "QKIEM00012")], [A, A + "2"])


@ca("v1145 màn Tài khoản nhận tiền: đọc dãy số, màn cũ lưu không làm mất dãy, chặn số sai dạng và số đang dùng cho điểm bán")
def _cau_hinh():
	kho = {"v": json.dumps({"mac_dinh": {"bank": "MB", "stk": "VQRQKIEM9999", "ten": "TIEM KIEM"}, "theo_nguon": [], "rieng_don": [A, B]})}
	md = {"bank": "MB", "stk": "VQRQKIEM9999", "ten": "TIEM KIEM"}

	def ghi(dt, dn, o, v=None, **k):
		kho["v"] = o[tai_khoan.TRUONG] if isinstance(o, dict) else v
	with mock.patch.object(tai_khoan, "cfg_o", lambda *a, **k: kho["v"]), mock.patch.object(tai_khoan.frappe.db, "set_value", ghi, create=True), \
			mock.patch.object(tai_khoan.frappe.db, "set_single_value", lambda dt, o, v, **k: ghi(dt, dt, o, v), create=True):
		la("đọc", tai_khoan.cai()["rieng_don"], [A, B])
		la("số lạ trong cấu hình cũ bị bỏ", (kho.update(v=json.dumps({"mac_dinh": md, "rieng_don": [A, "xx"]})), tai_khoan.cai()["rieng_don"])[1], [A])
		la("giữ khi không gửi", (tai_khoan._kiem_rieng(A + "\n" + C, md, [])), [A, C])
		nem("sai dạng", lambda: tai_khoan._kiem_rieng("123", md, []), Exception)
		nem("trùng tài khoản mặc định", lambda: tai_khoan._kiem_rieng("VQRQKIEM9999", md, []), Exception)
		nem("trùng số của điểm bán", lambda: tai_khoan._kiem_rieng(A, md, [{"stk": A.lower()}]), Exception)


@ca("v1145 màn Tài khoản bản cũ lưu không kèm dãy số riêng: dãy được giữ, nhưng tài khoản chung hay điểm bán trùng một số trong dãy thì chặn (Codex #1151)")
def _luu_man_cu():
	# CI không có requests nên không nạp được ban_hang thật; quyền không thuộc ca này.
	bh = types.SimpleNamespace(_kiem_quyen=lambda *a: None)

	def luu(md, ds, dau=(A, B), rieng=None, cap=()):
		kho = {"v": json.dumps({"mac_dinh": {"bank": "MB", "stk": "VQRQKIEM9999", "ten": "TIEM KIEM"}, "theo_nguon": [], "rieng_don": list(dau)})}
		with mock.patch.object(tai_khoan, "cfg_o", lambda *a, **k: kho["v"]), mock.patch.object(tai_khoan, "_doc_o", lambda: kho["v"]), \
				mock.patch.dict(sys.modules, {"vagabond.ban_hang": bh}), mock.patch.object(R, "so_da_cap", lambda chi=None: list(cap)), mock.patch.object(tai_khoan, "_ghi_vet", lambda *a: None), \
				mock.patch.object(tai_khoan, "danh_sach", lambda: json.loads(kho["v"])), mock.patch.object(tai_khoan.frappe, "get_roles", lambda *a: list(tai_khoan.QUYEN_SUA), create=True), \
				mock.patch.object(tai_khoan.frappe.db, "commit", lambda: None, create=True), \
				mock.patch.object(tai_khoan.frappe.db, "set_single_value", lambda dt, o, v, **k: kho.update(v=v), create=True):
			return tai_khoan.luu(md, ds, rieng)

	def tk(stk, **k):
		return dict({"bank": tai_khoan.NGAN_HANG[0]["bin"], "stk": stk, "ten": "TIEM KIEM"}, **k)

	la("không trùng thì giữ dãy", luu(tk("VQRQKIEM8888"), [])["rieng_don"], [A, B])
	la("chưa khai dãy thì lưu như cũ", luu(tk("VQRQKIEM8888"), [], ())["rieng_don"], [])
	for ten, md, ds in (("tài khoản chung", tk(A), []), ("điểm bán", tk("VQRQKIEM8888"), [tk(B, nguon="Quầy kiểm", dung=1)])):
		try:
			luu(md, ds)
			loi = ""
		except Exception as e:
			loi = str(e)
		la(ten + " trùng số trong dãy", "không cấp riêng cho đơn được" in loi, True)
	# Bỏ số khỏi dãy rồi lấy làm tài khoản chung: đơn cũ vẫn đang cầm số đó.
	for ten, md, ds, dau, cap in (("bỏ và chọn cùng lần lưu", tk(A), [], (A, B), ()), ("đã bỏ từ trước, đơn cũ còn cầm", tk(A), [], (B,), (A,)),
			("điểm bán lấy số đơn cũ còn cầm", tk("VQRQKIEM8888"), [tk(A.lower(), nguon="Quầy kiểm", dung=0)], (B,), (A,))):
		try:
			luu(md, ds, dau, [B], cap)
			loi = ""
		except Exception as e:
			loi = str(e)
		la(ten, "thuộc dãy số riêng của từng đơn" in loi, True)
	la("đã bỏ, chưa đơn nào cầm thì chọn được", luu(tk(A), [], (B,), [B], (C,))["rieng_don"], [B])


@ca("v1145 Đối soát chuyển khoản gọi đúng tên số riêng, tài khoản chung vẫn đứng cuối")
def _dau():
	bang = doi_soat_ck.bang_dau({"mac_dinh": {"stk": "VQRQKIEM9999"}, "theo_nguon": [], "rieng_don": [A, B]})
	la("ba dấu", [(x["dau"], x["khoa"]) for x in bang], [("QKIEM0001", "@rieng_don"), ("QKIEM0002", "@rieng_don"), ("QKIEM9999", "@mac_dinh")])
