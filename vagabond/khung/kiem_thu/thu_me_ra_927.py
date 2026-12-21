# -*- coding: utf-8 -*-
"""v927 Một mẻ ra được bắt buộc trên phiếu Đề xuất công thức (anh Việt 21/12/2026).

Khải chê Bếp lên công thức không tính phần rìa cắt bỏ: lấy 100 g, dùng được 78 g mà
ô mẻ ra để trống thì máy cộng tổng các dòng gram, tức món không hao gram nào. Nay:
máy không tự cộng; thành phần mới phải có mẻ ra Bếp cân mới gửi, mới Tạo mã; mẻ máy
cộng ở bản cũ (me_tu) xoá về trống; mẻ ra bằng đúng tổng thì nhắc cân lại; phiếu Đề
xuất điều chỉnh sửa được mẻ ra.

Dữ liệu dưới đây là GIẢ cùng dạng (mã, tên, số).
"""

import json

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import de_xuat_cong_thuc as dx  # noqa: E402


def _phieu(me, me_tu=False):
	con = {"me": me, "dong": [{"ma": "NVLT90001", "ten": "Bột", "sl": 100, "dvt": "Gram"},
		{"ma": "NVLT90002", "ten": "Đường", "sl": 30, "dvt": "Gram"}]}
	if me_tu:
		con["me_tu"] = 1
	return {"sizes": ["16"], "dong": [{"id": "s0", "ten": "Cốt bánh", "dvt": "Gram", "dich": "cap1", "gram": {"16": 80}, "con": con}]}


@ca("v927: thành phần mới chưa cân mẻ ra thì không gửi, không Tạo mã; lưu không tự cộng tổng gram")
def _bat_buoc():
	for buoc in (dx.BUOC_GUI, dx.BUOC_TAO):
		d = dx.chuan_bi_luu(_phieu(""))
		la("lưu: mẻ trống vẫn trống (%s)" % buoc, d["dong"][0]["con"]["me"], "")
		la("chặn đúng một câu nói việc cần làm (%s)" % buoc, dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d, buoc=buoc), [dx.CAU_ME_RA % "Cốt bánh"])
	d = dx.chuan_bi_luu(_phieu(101.4))
	la("cân 101,4 g: gửi được", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d, buoc=dx.BUOC_GUI), [])
	la("cân 101,4 g: Tạo mã được", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d), [])
	dung("câu nhắc nói cân phần dùng được, trừ rìa cắt", "rìa cắt" in dx.CAU_ME_RA and "Một mẻ ra được" in dx.CAU_ME_RA)


@ca("v927: phiếu lưu ở bản cũ có mẻ máy cộng (me_tu): không tính là đã cân; lưu lại thì xoá về trống; Kế toán Tạo mã cũng chặn")
def _du_lieu_cu():
	cu = _phieu(130.0, me_tu=True)
	la("Tạo mã phiếu Chờ Kế toán cũ: chặn, chưa xoá gì", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", json.loads(json.dumps(cu))),
		[dx.CAU_ME_RA % "Cốt bánh"])
	dx.chuan_bi_luu(cu)
	la("lưu lại: mẻ về trống, bỏ dấu", (cu["dong"][0]["con"]["me"], "me_tu" in cu["dong"][0]["con"]), (0, False))
	la("me_da_can: số Bếp ghi", [dx.me_da_can({"me": 78}), dx.me_da_can({"me": 78, "me_tu": 1}), dx.me_da_can({"me": 0}),
		dx.me_da_can({"me": "abc"}), dx.me_da_can(None)], [True, False, False, False, False])


@ca("v927: mẻ ra bằng đúng tổng các dòng gram là không hao gram nào (nhắc cân lại); dòng không phải gram thì không so")
def _bang_tong():
	la("130 = 100 + 30", dx.me_bang_tong(_phieu(130)["dong"][0]["con"]), True)
	la("130,3 vẫn coi như bằng (lệch dưới 0,5 g)", dx.me_bang_tong(_phieu(130.3)["dong"][0]["con"]), True)
	la("101,4: có hao", dx.me_bang_tong(_phieu(101.4)["dong"][0]["con"]), False)
	la("trống: không nhắc kiểu này", dx.me_bang_tong(_phieu(0)["dong"][0]["con"]), False)
	la("có dòng Ml: không so", dx.me_bang_tong({"me": 50, "dong": [{"sl": 50, "dvt": "Ml"}]}), False)
	la("tổng gram một nguồn", dx.tong_gram_con(_phieu(0)["dong"][0]["con"]["dong"]), 130.0)


@ca("v927: phiếu Đề xuất điều chỉnh mang Một mẻ ra được; ghi 0 thì chặn; phiếu cũ không có ô giữ mẻ ra đang dùng")
def _dieu_chinh():
	d = dx.doc_du_lieu(json.dumps({"dong": [{"ma": "NVLT90001", "gram": {"": 100}}], "me": "78"}))
	la("đọc giữ mẻ ra", d["me"], 78.0)
	la("phiếu không ghi mẻ: không thêm khoá", "me" in dx.doc_du_lieu({"dong": []}), False)
	la("mẻ mới: số Bếp ghi", dx.me_moi_dc(d, 100), 78.0)
	la("phiếu cũ: giữ mẻ đang dùng", dx.me_moi_dc({"dong": []}, 100), 100.0)
	la("mẻ 0: giữ mẻ đang dùng (đã chặn ở kiểm)", dx.me_moi_dc({"me": 0}, 100), 100.0)
	la("kiểm: mẻ 78 hợp lệ", dx.kiem_phieu(dx.LOAI_DIEU_CHINH, "", d, "BOM-X-001"), [])
	d["me"] = 0
	la("kiểm: mẻ 0 chặn", dx.kiem_phieu(dx.LOAI_DIEU_CHINH, "", d, "BOM-X-001"),
		["Chưa ghi Một mẻ ra được: cân phần dùng được sau khi làm rồi ghi vào."])
