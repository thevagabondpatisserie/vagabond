# -*- coding: utf-8 -*-
"""Một nguồn duy nhất cho phiên bản Graph API của Meta (v777).

Meta cho mỗi phiên bản sống khoảng 2 năm. v21.0 hết hạn 21/01/2027, v23.0
hết hạn 08/10/2027, v25.0 dùng được tới 29/07/2028
(developers.facebook.com/docs/graph-api/changelog/versions).

Mọi chỗ gọi graph.facebook.com (đăng bài, Chat tư vấn khách, WhatsApp, gửi đơn
thật về Meta, chi phí quảng cáo) lấy phiên bản ở đây. Ca thu_meta_graph_777
chặn chỗ nào tự ghi số phiên bản riêng.

Toàn tệp THUẦN, không chạm Frappe.
"""

import re

PHIEN_BAN = "v25.0"
HOST = "https://graph.facebook.com"
URL = HOST + "/" + PHIEN_BAN

_RE = re.compile(r"^v(\d{1,3})\.(\d{1,2})$")


def so(phien):
	"""'v25.0' -> (25, 0); sai dạng -> None. THUẦN."""
	m = _RE.match(str(phien or "").strip())
	return (int(m.group(1)), int(m.group(2))) if m else None


def chon(cai_dat):
	"""Phiên bản dùng thật khi Cài đặt có ô "Phiên bản Graph API". THUẦN.

	Ô trống, sai dạng, hoặc CŨ HƠN mặc định (sắp hoặc đã hết hạn) thì dùng mặc
	định. Ô mới hơn mặc định thì theo ô, để anh thử bản mới mà không cần PR.
	"""
	gt = str(cai_dat or "").strip()
	s = so(gt)
	if s is None or s < so(PHIEN_BAN):
		return PHIEN_BAN
	return gt
