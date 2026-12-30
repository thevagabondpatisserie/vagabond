"""v1250 Đường gọi Facebook, Instagram, Threads để ĐỌC (bình luận, số của bài) và trả lời bình luận.

Dùng chung kết nối của màn Bài đăng (mxh.py), không thêm khoá mới. Mỗi kênh dò quyền riêng: kênh nào
thiếu quyền thì báo đúng kênh đó, kênh khác vẫn chạy.
"""

TEN = {"fb": "Facebook", "ig": "Instagram", "th": "Threads"}
KENH = ("fb", "ig", "th")
TRANG = 50  # Instagram trả tối đa 50 bình luận một lần
TRAN_TRANG = 200  # chặn vòng lặp vô hạn khi Meta trả con trỏ lạ


def cau_loi(ten, viec):
	"""THUẦN: hàm đổi lỗi Meta thành việc cần làm cho đúng việc đang gọi. Tên quyền của Meta chỉ nằm ở sổ tay cho quản trị hệ thống."""
	from vagabond import mxh

	def f(tra):
		ma = mxh.ma_loi_meta(tra)
		if ma in mxh.LOI_TOKEN:
			return "Kết nối %s đã hết hạn. Quản trị hệ thống nối lại ở Cài đặt lõi và API, mục Đăng bài mạng xã hội." % ten
		if ma in mxh.LOI_QUYEN:
			return "%s chưa cấp quyền %s. Quản trị hệ thống cấp thêm ở Cài đặt lõi và API, mục Đăng bài mạng xã hội." % (ten, viec)
		if ma in mxh.LOI_NHIP:
			return "%s đang giới hạn số lần gọi, lượt sau hệ thống tự làm tiếp." % ten
		loi = tra.get("error") if isinstance(tra, dict) else None
		tin = str((loi or {}).get("message") or "").strip() if isinstance(loi, dict) else ""
		return "%s chưa cho %s%s." % (ten, viec, ": " + tin[:160].rstrip(".") if tin else "")
	return f


def thieu_quyen(e):
	from vagabond import mxh

	return getattr(e, "ma", None) in mxh.LOI_QUYEN + mxh.LOI_TOKEN


def nguon(kenh, hieu="vagabond"):
	"""{tok, id, ten} của tài khoản tiệm trên một kênh. Chưa nối thì None; nối mà hỏng thì ném LoiDang.
	ten là tên người dùng (Instagram, Threads) để nhận ra bình luận của chính tiệm."""
	from vagabond import mxh

	c = mxh._cfg()
	if kenh == "th":
		tok = mxh._khoa(c, mxh.HIEU[mxh.chuan_hieu(hieu)]["th"])
		return {"tok": tok, "id": "me", "ten": ""} if tok else None
	if not mxh.nguon_cua(c, hieu)[0]:
		return None
	t = mxh._trang_hieu(c, hieu)
	if kenh == "fb":
		return {"tok": t["token"], "id": t["id"], "ten": t["ten"]}
	ig = t.get("ig") or {}
	return {"tok": t["token"], "id": str(ig["id"]), "ten": ig.get("username") or ""} if ig.get("id") else None


def goc(kenh):
	from vagabond import mxh

	return mxh.THREADS if kenh == "th" else mxh.GRAPH


def goi(kenh, tok, duong, loi, params=None, pt="GET", data=None, cong_bo=False):
	from vagabond import mxh

	return mxh._goi(pt, "%s/%s" % (goc(kenh), duong), tok, params=params, data=data, cong_bo=cong_bo, ten_kenh=TEN[kenh], cau_loi=loi)


def het_trang(kenh, tok, duong, loi, params, dung=None):
	"""Đọc hết các trang của một danh sách Meta. dung(dòng): gặp dòng này thì thôi (bài đã quá cũ).
	Quá TRAN_TRANG trang thì báo lỗi chứ không lẳng lặng bỏ phần sau."""
	ra, sau = [], ""
	for _i in range(TRAN_TRANG):
		tra = goi(kenh, tok, duong, loi, dict(params, limit=TRANG, **({"after": sau} if sau else {})))
		for d in tra.get("data") or []:
			if dung and dung(d):
				return ra
			ra.append(d)
		tr = tra.get("paging") or {}
		moi = str((tr.get("cursors") or {}).get("after") or "")
		if not tr.get("next") or not moi or moi == sau:
			return ra
		sau = moi
	from vagabond import mxh

	raise mxh.LoiDang("%s trả quá nhiều trang, hệ thống chưa đọc hết." % TEN[kenh])
