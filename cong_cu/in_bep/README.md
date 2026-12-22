# Cài chương trình in bill bếp trên máy tính của Sales

Máy tính phải chung mạng với máy in bếp. Máy tắt hay ngủ (gập máy xách tay) thì bill nằm chờ, mở máy lên là in bù.

## Máy in Xprinter
1. Cắm điện, cắm dây mạng từ máy in vào cục phát wifi hoặc bộ chia mạng của bếp, lắp giấy 80mm.
2. Tắt máy in, giữ nút FEED rồi bật lại: máy in ra tờ tự kiểm có dòng IP. Nên đặt cố định IP này trong cục phát wifi.
3. IP trên tờ tự kiểm khác dải mạng của bếp (ví dụ 192.168.123.100) thì đổi bằng phần mềm của Xprinter trước.

## Máy tính Windows
1. Tải tệp `cai_dat_windows.bat` về máy, bấm đúp. Tệp tự cài Python (nếu chưa có), tải chương trình in và hỏi khoá.
2. Windows hiện cảnh báo tệp tải từ mạng: bấm More info, Run anyway. Tường lửa hỏi thì cho phép mạng riêng.
3. Dán khoá lấy ở màn Bill bếp, Cài đặt máy in, nút Tạo khoá cho chương trình in.
4. Về màn Bill bếp: chọn địa chỉ máy in, bật, bấm In thử.

Nhật ký: thư mục `.vagabond_in_bep` trong thư mục người dùng, tệp `nhat_ky.txt`. Gỡ: mở cửa sổ lệnh, gõ `py "%USERPROFILE%\.vagabond_in_bep\in_bep_tram.py" go`.

Cài thêm trên một máy tính thứ hai cùng mạng thì dùng CÙNG một khoá: mỗi bill chỉ giao cho một máy nên không in trùng.

## Máy Mac
Cài Python 3 từ python.org, tải `in_bep_tram.py`, mở Terminal ở thư mục chứa tệp, gõ `python3 in_bep_tram.py cai-dat`. Các bước sau giống Windows.
