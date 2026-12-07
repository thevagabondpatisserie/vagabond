# -*- coding: utf-8 -*-
"""v727 (anh Việt 07/12/2026): nhãn đã gỡ khỏi sổ nhãn không được chặn việc lưu ở Biên tập web.

Sự cố: v722 vẽ lại trang Khách sỉ, gỡ 9 khoá khỏi noi_dung_web.NHAN. Nội dung đã lưu trên site
còn giữ một khoá cũ (Marketing từng sửa câu đó), nên MỌI lần lưu ở thẻ Trang và chữ đều báo
"Nhãn không có trong danh sách cho phép. Tải lại trang biên tập", kể cả các ô Google: tiêu đề,
mô tả. Nay khoá cũ trong nội dung ĐÃ LƯU được bỏ đi khi lưu; khoá lạ người gửi lên vẫn bị từ chối.
"""
import copy
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond.noi_dung_web import MAC_DINH, NHAN, NHAN_DA_GO, ap_nhan, bo_nhan_da_go, chuan_hoa  # noqa: E402

# Các khoá v722 đã gỡ; khoá đầu là khoá còn nằm trong nội dung đã lưu trên site ngày 07/12/2026.
DA_GO = ("ct630_thuong_hieu", "bsi_tieu_de", "bsi_goi", "db630_goi")


def _da_luu():
	nd = copy.deepcopy(MAC_DINH)
	nd["nhan"] = {"ct630_thuong_hieu": "Chữ Marketing từng sửa", "tab_season": "In season"}
	return nd


@ca("v727 nhãn đã gỡ: nội dung đã lưu còn khoá cũ vẫn lưu được ô Google, khoá cũ được bỏ, chữ khác giữ nguyên")
def _luu_duoc():
	dung("các khoá này đúng là đã gỡ khỏi sổ nhãn và có trong NHAN_DA_GO", all(k not in NHAN and k in NHAN_DA_GO for k in DA_GO))
	moi = chuan_hoa(ap_nhan(_da_luu(), {"seo_td_trang_chu": ["", "Tiêu đề mới của trang chủ"], "seo_mt_dat_ban": ["", "Mô tả mới của trang đặt bàn."]}))
	la("bộ nhãn sau khi lưu", moi["nhan"], {"tab_season": "In season", "seo_td_trang_chu": "Tiêu đề mới của trang chủ", "seo_mt_dat_ban": "Mô tả mới của trang đặt bàn."})
	la("lưu việc khác (không đụng nhãn) cũng qua và bỏ khoá cũ", chuan_hoa(_da_luu())["nhan"], {"tab_season": "In season"})
	goc = _da_luu()
	chuan_hoa(goc)
	dung("phép chuẩn hoá không sửa bản gốc", "ct630_thuong_hieu" in goc["nhan"])
	la("phép bỏ khoá cũ: thuần, giữ khoá còn dùng", bo_nhan_da_go({"bsi_goi": "x", "tab_season": "y"}), {"tab_season": "y"})


@ca("v727 nhãn đã gỡ: khoá lạ người gửi lên vẫn bị từ chối; bộ nhãn sai kiểu và chữ sai luật vẫn báo lỗi như cũ")
def _van_chan():
	def loi(ham):
		try:
			ham()
		except ValueError as e:
			return str(e)
		return ""
	for k in ("ct630_thuong_hieu", "khoa_khong_co"):
		dung("gửi lên khoá %s bị từ chối" % k, "không có trong danh sách cho phép" in loi(lambda: ap_nhan(_da_luu(), {k: ["", "x"]})))
	la_ = _da_luu()
	la_["nhan"]["khoa_khong_co"] = "x"
	dung("khoá lạ không thuộc danh sách đã gỡ nằm trong nội dung vẫn bị từ chối", "không có trong danh sách cho phép" in loi(lambda: chuan_hoa(la_)))
	hong = _da_luu()
	hong["nhan"] = ["khong", "phai", "dict"]
	dung("bộ nhãn không phải dict", "không có trong danh sách cho phép" in loi(lambda: chuan_hoa(hong)))
	dai = _da_luu()
	dai["nhan"]["seo_td_trang_chu"] = "x" * 301
	dung("chữ quá dài vẫn bị chặn", "quá dài" in loi(lambda: chuan_hoa(dai)))


TEP_KHOA = Path(__file__).with_name("du_lieu_khoa_nhan_da_phat_hanh.txt")


@ca("v727 nhãn đã gỡ: mọi khoá đã phát hành hoặc còn trong sổ nhãn, hoặc nằm trong NHAN_DA_GO (bắt việc gỡ khoá mà quên khai)")
def _khong_quen():
	da = set(TEP_KHOA.read_text(encoding="utf-8").split())
	la("khoá đã phát hành nay không còn mà chưa khai NHAN_DA_GO (thêm vào noi_dung_web.NHAN_DA_GO)", sorted(da - set(NHAN) - set(NHAN_DA_GO)), [])
	la("khoá mới chưa ghi vào danh sách đã phát hành (chạy: python3 -m vagabond.khung.kiem_thu.thu_nhan_da_go_727 --chup)", sorted(set(NHAN) - da), [])
	la("khoá đã gỡ không được vừa nằm trong sổ nhãn", sorted(set(NHAN) & set(NHAN_DA_GO)), [])


if __name__ == "__main__":
	import sys

	if "--chup" in sys.argv:
		cu = set(TEP_KHOA.read_text(encoding="utf-8").split()) if TEP_KHOA.exists() else set()
		TEP_KHOA.write_text("\n".join(sorted(cu | set(NHAN) | set(NHAN_DA_GO))) + "\n", encoding="utf-8")
		print("Đã ghi", len(cu | set(NHAN) | set(NHAN_DA_GO)), "khoá.")
