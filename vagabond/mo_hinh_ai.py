# -*- coding: utf-8 -*-
"""MỘT nguồn cho tên mô hình AI và thân yêu cầu gửi Anthropic (v745).

08/12/2026 màn Hồ sơ ứng viên báo "Không có mô hình tên claude-sonnet-4-5".
Anthropic ngừng phục vụ Claude Sonnet 4.5 từ 30/11/2026: gọi tên đó trả 404.
Tên cũ nằm ở mặc định trong tro_ly.py, nên mọi chỗ gọi AI (trợ lý hướng dẫn,
đọc hồ sơ tuyển dụng, AI soạn chữ bài đăng, trợ lý soạn câu trả lời khách)
cùng hỏng một lúc khi ô Mô hình trong Cài đặt để trống.

Bản này gom về một chỗ:
- MO_HINH_MAC_DINH: mô hình dùng khi ô Mô hình để trống.
- chon_mo_hinh(): đọc ô Mô hình; tên đã bị ngừng thì tự đổi sang bản thay thế,
  để người điền tay tên cũ không làm hỏng AI lần nữa.
- than_yeu_cau(): dựng thân yêu cầu đúng theo đời mô hình. Đời mới (Sonnet 5.5,
  Opus 5.5, Haiku 5.5...) từ chối temperature khác mặc định (lỗi 400) và có suy
  nghĩ trước khi trả lời, suy nghĩ tính vào max_tokens.
- doc_chu(): ghép các khối chữ của câu trả lời, bỏ khối suy nghĩ.

Mọi hàm ở đây THUẦN, không chạm Frappe, để ca kiểm chạy được trên CI.
"""

import re

MO_HINH_MAC_DINH = "claude-sonnet-5-5"

# Tên đã bị Anthropic ngừng phục vụ (gọi trả 404) và bản thay thế cùng hạng.
DA_NGUNG = {
	"claude-sonnet-4-5": "claude-sonnet-5-5",
	"claude-sonnet-4-5-20250929": "claude-sonnet-5-5",
	"claude-sonnet-4-0": "claude-sonnet-5-5",
	"claude-sonnet-4-20250514": "claude-sonnet-5-5",
	"claude-opus-4-0": "claude-opus-5-5",
	"claude-opus-4-20250514": "claude-opus-5-5",
	"claude-opus-4-1": "claude-opus-5-5",
	"claude-opus-4-1-20250805": "claude-opus-5-5",
	"claude-3-7-sonnet-latest": "claude-sonnet-5-5",
	"claude-3-7-sonnet-20250219": "claude-sonnet-5-5",
	"claude-3-5-sonnet-latest": "claude-sonnet-5-5",
	"claude-3-5-sonnet-20241022": "claude-sonnet-5-5",
	"claude-3-5-sonnet-20240620": "claude-sonnet-5-5",
	"claude-3-5-haiku-latest": "claude-haiku-5-5",
	"claude-3-5-haiku-20241022": "claude-haiku-5-5",
	"claude-3-haiku-20240307": "claude-haiku-5-5",
	"claude-3-opus-latest": "claude-opus-5-5",
	"claude-3-opus-20240229": "claude-opus-5-5",
}

# Đời cũ còn được phục vụ: nhận temperature, KHÔNG nhận output_config.effort
# (Haiku 4.5) hoặc nhận nhưng không bắt buộc. Tên không khớp mẫu này coi là đời
# mới: bỏ temperature, đặt effort thấp, chừa chỗ cho suy nghĩ.
_DOI_CU = re.compile(r"^claude-(haiku-4-5|sonnet-4-6|opus-4-[56])(\b|-)")

# Mức suy nghĩ: trả lời theo tư liệu, đọc hồ sơ, soạn chữ đều là việc ngắn.
MUC_SUY_NGHI = "low"
# Chỗ chừa thêm cho suy nghĩ (tính vào max_tokens dù không trả chữ về).
CHO_SUY_NGHI = 4000


def chon_mo_hinh(gia_tri):
	"""THUẦN: tên mô hình sẽ gọi từ ô Mô hình trong Cài đặt.

	Để trống thì dùng mặc định. Tên đã bị ngừng thì đổi sang bản thay thế."""
	m = str(gia_tri or "").strip()
	if not m:
		return MO_HINH_MAC_DINH
	return DA_NGUNG.get(m.lower(), m)


def doi_moi(mo_hinh):
	"""THUẦN: True nếu mô hình thuộc đời mới (không nhận temperature tuỳ chỉnh)."""
	return not _DOI_CU.match(str(mo_hinh or "").strip().lower())


def than_yeu_cau(mo_hinh, he_thong, noi_dung, dai, nhiet_do=None):
	"""THUẦN: thân yêu cầu POST /v1/messages.

	noi_dung: chuỗi hoặc danh sách khối (ảnh, PDF, chữ) của lượt người hỏi.
	dai: số token tối đa cho phần chữ trả về.
	nhiet_do: chỉ gửi cho đời cũ; đời mới trả 400 nếu gửi giá trị khác mặc định."""
	than = {
		"model": mo_hinh,
		"max_tokens": int(dai),
		"system": he_thong,
		"messages": [{"role": "user", "content": noi_dung}],
	}
	if doi_moi(mo_hinh):
		than["max_tokens"] = int(dai) + CHO_SUY_NGHI
		than["output_config"] = {"effort": MUC_SUY_NGHI}
	elif nhiet_do is not None:
		than["temperature"] = nhiet_do
	return than


def doc_chu(goi):
	"""THUẦN: ghép các khối chữ của câu trả lời; bỏ khối suy nghĩ và khối khác."""
	return "\n".join(x.get("text") or "" for x in ((goi or {}).get("content") or [])
		if isinstance(x, dict) and x.get("type") == "text")
