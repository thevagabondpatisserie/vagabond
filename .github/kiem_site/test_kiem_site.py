"""v836: GitHub Actions tự đọc site. Dữ liệu trong ca là dữ liệu giả."""
import io
import json
import unittest
import urllib.error

import kiem_site as K

SITE = 'https://site-gia.example.test'
KHOA = 'khoa-gia-123'
BI_MAT = 'bimat-gia-456'


class _Tra(io.BytesIO):
    def __init__(self, than=b'', status=200):
        super().__init__(than)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _loi(url, code):
    return urllib.error.HTTPError(url, code, 'x', {}, io.BytesIO(b'{"exc": "Traceback 0912345678 khach@example.com"}'))


class _May:
    """Bản giả mạng: theo đường dẫn trả lời, ghi lại mọi lần gọi."""

    def __init__(self, ping=(200,), js="var APPVER = '836';", bao_cao=None, ma_bc=200):
        self.ping = list(ping)
        self.js = js
        self.bao_cao = bao_cao if bao_cao is not None else {'message': {'tu_luc': '2026-12-16 08:00:00', 'loi': {'tong': 0}}}
        self.ma_bc = ma_bc
        self.goi = []

    def __call__(self, url, khoa='', timeout=30):
        self.goi.append((url, khoa))
        if K.DUONG_PING in url:
            ma = self.ping.pop(0) if len(self.ping) > 1 else self.ping[0]
            if ma != 200:
                raise _loi(url, ma)
            return _Tra(b'{"message": "pong"}')
        if K.DUONG_JS in url:
            return _Tra(self.js.encode())
        if K.DUONG_BAO_CAO in url:
            if self.ma_bc != 200:
                raise _loi(url, self.ma_bc)
            return _Tra(json.dumps(self.bao_cao).encode())
        raise AssertionError(url)


def _env(**k):
    e = {'SITE_URL': SITE, 'VGB_SITE_API_KEY': KHOA, 'VGB_SITE_API_SECRET': BI_MAT}
    e.update(k)
    return e


class _Dong:
    def __init__(self):
        self.t = 0

    def __call__(self):
        return self.t

    def ngu(self, s):
        self.t += s


class KiemSite(unittest.TestCase):
    def test_dat_het(self):
        may = _May()
        kq = K.chay(_env(APPVER_MONG='836', TU_LUC='2026-12-16 08:00'), may)
        self.assertEqual(K.ma_tra_ve(kq), 0)
        self.assertEqual(kq['appver'], '836')
        url, khoa = may.goi[-1]
        self.assertIn('tu_luc=2026-12-16+08%3A00', url)
        self.assertEqual(khoa, KHOA + ':' + BI_MAT)
        # Khoá chỉ gửi cho cửa đọc tóm tắt, không gửi kèm ping hay tệp js.
        self.assertEqual([k for u, k in may.goi[:-1]], ['', ''])

    def test_khoa_khong_lot_ra_log(self):
        kq = K.chay(_env(), _May())
        s = json.dumps(kq, ensure_ascii=False) + K.tom_tat(kq)
        self.assertNotIn(KHOA, s)
        self.assertNotIn(BI_MAT, s)

    def test_appver_lech_la_hong(self):
        kq = K.chay(_env(APPVER_MONG='837'), _May())
        self.assertEqual(K.ma_tra_ve(kq), 1)
        self.assertIn('LỆCH', K.tom_tat(kq))

    def test_thieu_khoa_ma_2_va_khong_goi_cua_doc(self):
        may = _May()
        kq = K.chay({'SITE_URL': SITE}, may)
        self.assertEqual(K.ma_tra_ve(kq), 2)
        self.assertFalse(any(K.DUONG_BAO_CAO in u for u, _ in may.goi))
        self.assertIn('chưa có khoá', K.tom_tat(kq))

    def test_cho_site_len_sau_deploy(self):
        d = _Dong()
        may = _May(ping=(503, 503, 503, 200))
        kq = K.chay(_env(CHO_PHUT='5'), may, d.ngu, d)
        self.assertTrue(kq['ping'])
        self.assertIn('4 lần', kq['ping_cau'])

    def test_het_gio_cho_thi_hong(self):
        d = _Dong()
        kq = K.chay(_env(CHO_PHUT='1'), _May(ping=(503,)), d.ngu, d)
        self.assertFalse(kq['ping'])
        self.assertEqual(K.ma_tra_ve(kq), 1)
        self.assertIn('503', kq['ping_cau'])

    def test_khong_in_than_loi_may_chu(self):
        for ma, cau in ((401, 'khoá API sai'), (403, 'chưa có vai'), (404, 'chưa deploy')):
            kq = K.chay(_env(), _May(ma_bc=ma))
            self.assertEqual(K.ma_tra_ve(kq), 1)
            s = json.dumps(kq, ensure_ascii=False) + K.tom_tat(kq)
            self.assertIn(cau, s)
            self.assertNotIn('Traceback', s)
            self.assertNotIn('0912345678', s)

    def test_luoi_cuoi_lam_sach_tra_loi(self):
        bc = {'message': {'tu_luc': '2026-12-16 08:00:00', 'loi': {'tong': 1, 'nhom': [
            {'nhom': 'goi 0912345678', 'lop_loi': 'khach@example.com', 'so_lan': 1}]},
            'khach@example.com': 'x'}}
        kq = K.chay(_env(), _May(bao_cao=bc))
        s = json.dumps(kq, ensure_ascii=False) + K.tom_tat(kq)
        self.assertNotIn('0912345678', s)
        self.assertNotIn('khach@example.com', s)
        self.assertIn('[so]', s)

    def test_moc_va_dau_vao_bi_chan(self):
        for tu_luc in ('2026-12-16&cmd=x', 'hôm qua', '16/12/2026'):
            with self.assertRaises(ValueError):
                K.chay(_env(TU_LUC=tu_luc), _May())
        with self.assertRaises(ValueError):
            K.chay(_env(SITE_URL='http://site-gia.example.test'), _May())
        with self.assertRaises(ValueError):
            K.chay(_env(APPVER_MONG='836; x'), _May())

    def test_tom_tat_co_hen_gio_tat_va_bi_cat(self):
        bc = {'message': {'tu_luc': 'a', 'luc_site': 'b', 'hen_gio_tat': 1,
                          'loi': {'tong': 2005, 'bi_cat': 1, 'nhom': []}}}
        t = K.tom_tat(K.chay(_env(), _May(bao_cao=bc)))
        self.assertIn('Bộ hẹn giờ của site đang TẮT', t)
        self.assertIn('bị cắt', t)

    def test_tom_tat_bao_so_bi_bo_va_phan_an(self):
        # Codex #805 vòng 4: cắt sau gom và phần bảng không hiện đều phải nói ra.
        nhom = [{'nhom': 'n%d' % i, 'so_lan': 1} for i in range(25)]
        bc = {'message': {'tu_luc': 'a', 'luc_site': 'b',
                          'loi': {'tong': 26, 'bi_cat': 1, 'doc_bi_cat': 0, 'so_bi_bo': 1, 'nhom': nhom},
                          'ban_va': {'tong': 201, 'bi_cat': 1, 'so_bi_bo': 1, 'ds': [{'ban_va': 'p%d' % i} for i in range(200)]}}}
        kq = K.chay(_env(), _May(bao_cao=bc))
        t = K.tom_tat(kq)
        self.assertIn('máy chủ bỏ bớt 1 mục', t)
        self.assertIn('còn 5 nhóm nữa', t)
        self.assertIn('còn 185 bản vá cũ hơn nữa', t)
        self.assertEqual(len(kq['bao_cao']['ban_va']['ds']), 200)

    def test_doc_appver_tren_bundle_that(self):
        # Codex #805: APPVER nằm sâu trong bundle thật (hơn 1,6 MB), không ở đầu tệp.
        import os
        goc = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        js = open(os.path.join(goc, 'vagabond/public/js/app_bep.js'), 'rb').read()
        mong = K.doc_appver(open(os.path.join(goc, 'vagabond/public/js/bep/12-van-don.js'), encoding='utf-8').read())
        self.assertTrue(mong)
        av, loi = K.doc_js(SITE, lambda url, khoa='', timeout=30: _Tra(js))
        self.assertEqual((av, loi), (mong, ''))
        # Không thấy APPVER thì nói rõ, không im lặng.
        self.assertEqual(K.doc_js(SITE, lambda url, khoa='', timeout=30: _Tra(b'x' * 10)), ('', 'không thấy APPVER trong app_bep.js'))

    def test_khong_doc_duoc_appver_la_hong_ca_khi_khong_so(self):
        # Codex #805 vòng 2: bỏ trống APPVER mong chỉ bỏ phép so, không bỏ qua lỗi đọc app_bep.js.
        for js in ('khong co so', None):
            may = _May(js=js or '')
            if js is None:
                goc = may.__call__

                def may(url, khoa='', timeout=30, goc=goc):
                    if K.DUONG_JS in url:
                        raise _loi(url, 404)
                    return goc(url, khoa, timeout)
            kq = K.chay(_env(), may)
            self.assertEqual(kq['appver'], '')
            self.assertTrue(kq['appver_cau'])
            self.assertEqual(K.ma_tra_ve(kq), 1)


if __name__ == '__main__':
    unittest.main()
