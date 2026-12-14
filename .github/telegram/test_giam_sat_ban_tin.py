"""v805 (#760): máy giám sát ngoài báo khi bản tin sáng không tới."""
import datetime as dt
import io
import json
import unittest
import urllib.error

from giam_sat_ban_tin import danh_gia, doc_nhip

LUC = dt.datetime(2026, 12, 14, 1, 50, tzinfo=dt.timezone.utc)  # 08:50 VN


class _Tra(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class GiamSat(unittest.TestCase):
    def test_on_hay_tat_thi_im(self):
        self.assertIsNone(danh_gia({'bat': 1, 'ngay_bao': '2026-12-13', 'tt': 'da_gui'}, '', LUC))
        self.assertIsNone(danh_gia({'bat': 0, 'ngay_bao': '2026-12-01', 'tt': 'loi'}, '', LUC))

    def test_may_chu_khong_chay(self):
        c = danh_gia({'bat': 1, 'ngay_bao': '2026-12-12', 'tt': 'da_gui', 'luc_chay': '2026-12-13T08:40'}, '', LUC)
        self.assertIn('chưa chạy bản tin hôm nay', c)

    def test_bat_ma_lich_chua_tung_chay(self):
        # Codex #764: điểm nhịp lấy công tắc hiện hành, ngày rỗng thì phải báo.
        self.assertIn('chưa chạy bản tin hôm nay', danh_gia({'bat': 1, 'ngay_bao': '', 'tt': ''}, '', LUC))

    def test_gui_loi_va_chua_ro(self):
        self.assertIn('gửi lỗi', danh_gia({'bat': 1, 'ngay_bao': '2026-12-13', 'tt': 'loi'}, '', LUC))
        self.assertIn('chưa rõ', danh_gia({'bat': 1, 'ngay_bao': '2026-12-13', 'tt': 'chua_ro'}, '', LUC))

    def test_chan_sai_dich_bao_chung(self):
        # Chặn #764 lần 2: máy chủ chặn gửi sai đích thì giám sát báo câu chung, không số, không mã.
        c = danh_gia({'bat': 1, 'ngay_bao': '2026-12-13', 'tt': 'sai_dich'}, '', LUC)
        self.assertIn('chặn gửi', c)
        self.assertNotRegex(c.replace('13/12', '').replace('14/12', ''), r'\d{3,}')

    def test_khong_ket_noi_duoc_cung_bao(self):
        def hong(url):
            raise urllib.error.URLError('x')
        nhip, loi = doc_nhip('https://vi-du.test', hong)
        self.assertIsNone(nhip)
        self.assertIn('không kết nối được', danh_gia({}, loi, LUC))

    def test_doc_nhip_dung_dang(self):
        nhip, loi = doc_nhip('https://vi-du.test', lambda url: _Tra(json.dumps(
            {'message': {'bat': 1, 'ngay_bao': '2026-12-13', 'tt': 'da_gui'}}).encode()))
        self.assertEqual((nhip['tt'], loi), ('da_gui', ''))
        nhip, loi = doc_nhip('https://vi-du.test', lambda url: _Tra(b'{"message": "rac"}'))
        self.assertIn('không đúng dạng', loi)


if __name__ == '__main__':
    unittest.main()
