"""v805 (#760): máy giám sát NGOÀI máy chủ ERP cho bản tin sáng 08:00.

Máy chủ ERP tự gửi bản tin; nếu máy chủ không chạy, lịch hỏng hay mã bot hỏng thì
chính nó không báo được. Tệp này chạy trên GitHub Actions lúc 08:50 giờ Việt Nam,
đọc điểm nhịp công khai `vagabond.bao_cao_sang_meta.nhip` (chỉ có ngày và trạng
thái, không có số liệu) rồi báo anh Việt qua bot Telegram đang dùng của Actions.

- Không mang bí mật nào sang ERP; ERP không biết mã bot của Actions.
- Công tắc bản tin trên ERP đang tắt thì im lặng.
- Mỗi ngày chạy một lần nên tối đa một tin báo một ngày.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request

from thong_bao import HTTP, Loi, Telegram

VN = dt.timezone(dt.timedelta(hours=7))
DUONG = '/api/method/vagabond.bao_cao_sang_meta.nhip'
CAU = {
    'dang_gui': 'máy chủ đang gửi dở, chưa xác nhận tới',
    'chua_ro': 'chưa rõ Telegram đã nhận chưa',
    'loi': 'gửi lỗi (mã bot, mã chat hoặc mạng)',
    'thieu_cau_hinh': 'thiếu mã bot hoặc mã chat trong Cài đặt',
    'sai_dich': 'máy chủ chặn gửi vì chat nhận chưa được xác nhận là chat riêng',
}


def doc_nhip(site, mo=None):
    """GET điểm nhịp. Trả (dict, câu lỗi). Không ném. mo: hàm mở URL (ca kiểm thay)."""
    mo = mo or (lambda url: urllib.request.urlopen(
        urllib.request.Request(url, headers={'User-Agent': 'Vagabond-GiamSat'}), timeout=25))
    try:
        with mo(site.rstrip('/') + DUONG) as r:
            j = json.load(r)
    except urllib.error.HTTPError as e:
        return None, 'máy chủ ERP trả lỗi HTTP %s' % e.code
    except Exception as e:
        return None, 'không kết nối được máy chủ ERP (%s)' % type(e).__name__
    x = j.get('message') if isinstance(j, dict) else None
    if not isinstance(x, dict):
        return None, 'máy chủ ERP trả dữ liệu không đúng dạng'
    return x, ''


def danh_gia(nhip, loi, bay_gio):
    """Câu báo cần gửi, hoặc None khi ổn hay bản tin đang tắt. THUẦN."""
    hom_qua = (bay_gio.astimezone(VN).date() - dt.timedelta(days=1)).isoformat()
    if loi:
        return 'Bản tin sáng %s: %s. Bản tin 08:00 có thể chưa gửi.' % (bay_gio.astimezone(VN).strftime('%d/%m'), loi)
    if not nhip.get('bat'):
        return None
    if nhip.get('ngay_bao') == hom_qua and nhip.get('tt') == 'da_gui':
        return None
    if nhip.get('ngay_bao') != hom_qua:
        ly_do = 'máy chủ chưa chạy bản tin hôm nay (lần chạy cuối %s)' % (nhip.get('luc_chay') or 'không rõ')
    else:
        ly_do = CAU.get(nhip.get('tt'), 'trạng thái %s' % nhip.get('tt'))
    return 'Bản tin sáng %s chưa tới: %s. Kiểm Cài đặt lõi và API, mục Bản tin sáng Telegram.' % (
        bay_gio.astimezone(VN).strftime('%d/%m'), ly_do)


def main():
    site = os.environ.get('SITE_URL', '')
    if not re.fullmatch(r'https://[a-z0-9.-]+', site):
        print('Thiếu hoặc sai SITE_URL; không kiểm.')
        return 1
    nhip, loi = doc_nhip(site)
    cau = danh_gia(nhip or {}, loi, dt.datetime.now(dt.timezone.utc))
    if not cau:
        print('Bản tin sáng ổn hoặc đang tắt.')
        return 0
    try:
        tg = Telegram(HTTP(), os.environ.get('TELEGRAM_BOT_TOKEN', ''))
        mid = tg.gui(os.environ.get('TELEGRAM_CHAT_ID', ''), cau)
    except Loi as e:
        print('Không gửi được tin báo: ' + str(e))
        return 1
    print('Đã gửi tin báo, message_id ' + str(mid))
    return 0


if __name__ == '__main__':
    sys.exit(main())
