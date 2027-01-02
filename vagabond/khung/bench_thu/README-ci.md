# Bench tích hợp theo SHA

Workflow `Bench tich hop SHA` chạy khi PR vào main cập nhật, hoặc bấm Run workflow sau khi workflow đã có trên main. Checkout SHA đầu PR, không dùng SHA merge giả của GitHub. Không nhận URL, tài khoản hay dữ liệu của site sản xuất.

Nền dùng một lần trên Ubuntu 24.04:

- Frappe `f33ac3f00ab818e21b25ddbec93efb653fd9aa1b`.
- ERPNext `de591661b9ba0bd3f62ac25b99b5c85c723515f6`.
- Bench `c9d12503d9d7fbfd94086c3de3cd4ac23dd44823`.
- Python 3.14 và Node 24 theo pyproject/package của Frappe trên.
- MariaDB 10.6, Redis 7; mật khẩu chỉ dành cho container dùng một lần, không phải bí mật sản xuất.

`dung_ci.sh` cài ứng dụng, dựng fixture `nen_bench.dung`, migrate hai lần. Không bật worker, lịch chạy hay email. `chay_ci.py` mở một kết nối Frappe và gọi toàn bộ `cua.chay(im=0)` hai lần trong cùng tiến trình Python. Hai lượt không dựng lại fixture nên bắt được lỗi cache và hàng đợi còn sót. Chặn kết nối socket ra ngoài trong lúc chạy ca kiểm; MariaDB và Redis cục bộ vẫn là thật.

Job đỏ nếu thiếu 12 ca #243 (gồm ca chính sách Server Script), có ca chưa chạy, bất kỳ ca hỏng, mất điểm lưu, còn chứng từ hoặc số lượng lệch. Lỗi cũ cũng không được tự bỏ qua. Khi hoàn nguyên mất an toàn, dừng ngay. Khi chỉ có ca nghiệp vụ đỏ nhưng khung sạch, lượt hai chỉ chạy lại các ca đỏ để biết đỏ ổn định hay do trạng thái, thứ tự; job vẫn đỏ. Muốn xanh thì cả hai lượt phải chạy đủ mọi ca.

Artifact `bench-<SHA>` gồm SHA của ba repo, log dựng bench, hai log migrate, JSON từng lượt, log tích hợp và traceback nếu lỗi. Không tải site_config, database, email hay thông tin đăng nhập. Workflow không deploy. Chỉ triển khai đúng SHA đã có bằng chứng tích hợp, review và cổng phát hành đạt.

Fresh install đánh dấu patch đã chạy mà không chạy thân patch. `nang_cap_ci` gieo hai Server Script từ snapshot cũ, bỏ đúng bảy dấu patch trên bench dùng một lần rồi chạy migrate thật. Sau hai lượt phải có đủ cột, metadata, Patch Log và Server Script khớp mã nguồn. Asset được build thật để kiểm đường in của Frappe.

Sau hai lượt đầy đủ và hoàn nguyên sạch, runner chạy hai cửa M-Invoice với hai SI độc lập qua Python và Server Script; chỉ HTTP cuối được giả lập. Ca nghiệp vụ đỏ vẫn cho chạy các phần độc lập để thu đủ chẩn đoán, nhưng kết quả cuối bắt buộc đỏ nếu bất kỳ phần nào hỏng. Mất an toàn hoàn nguyên thì dừng ngay. Sau khi đóng kết nối của bộ savepoint, tiến trình riêng kiểm hai người xuất đồng thời, nhiều dòng qua nhiều lô và thử lại sau commit mất phản hồi. Các ca này có commit thật, chỉ chạy trên bench dùng một lần. Artifact bổ sung `minvoice-243.json`, `kho-tang-243.json` và kết quả từng tiến trình.

Server Script được bật trong `common_site_config.json` của bench dùng một lần. Đối chiếu bằng chính `is_safe_exec_enabled()` của Frappe trước khi chạy, vì cờ cùng tên trong cấu hình site không bật được đường này trên Frappe 16.

Đây là môi trường tái hiện dùng fixture. Kết quả đạt không thay thế kiểm cấu hình thực tế trước deploy và kiểm live sau migrate.

## Báo đỏ sớm (#1120)

Trước hai lượt đầy đủ có bước `Chay som ca lien quan diff` (`chay_som.py`), chạy trong tiến trình riêng:

- `chon_ca.py` lấy diff từ chỗ rẽ nhánh với main, chọn tệp ca của chính PR trước, rồi tệp ca có gọi mô đun hoặc doctype vừa đổi.
- Có ca đỏ thì dừng job ngay. Xanh ở bước này KHÔNG phải là đạt, hai lượt đầy đủ vẫn chạy sau.
- Đã thử từng tệp ca chạy một mình trên bench (30/12/2026): 353/355 tệp tự đứng được. Hai tệp còn lại ghi ở `CA_CAN_THU_TU`, không chạy sớm vì sẽ đỏ oan, hai lượt đầy đủ vẫn chạy chúng.
- Trần 180 giây. Ca chưa kịp chạy được ghi là để lại cho lượt đầy đủ.
- Không chọn được ca (không lấy được lịch sử, PR chỉ đổi trang web) thì đi thẳng hai lượt đầy đủ, không chặn.

Mỗi ca đỏ được in ngay thành một dòng `::error` gắn vào tệp ca, kèm phân loại gợi ý (môi trường, mã ném lỗi, ca ném lỗi, khác kỳ vọng). Gợi ý chỉ để biết nhìn đâu trước: khác kỳ vọng thì phải đọc cả mã lẫn kỳ vọng, không sửa kỳ vọng cho xanh. Trang tóm tắt của lượt chạy có bảng ca đỏ, lệnh chạy lại và các tệp ca chậm nhất. Số giờ từng ca nằm ở `gio-som.json`, `gio-hai-luot.json`.

Chạy lại riêng tệp ca đỏ trên bench thử: `VGB_CA_SOM=thu_x ../env/bin/python -m vagabond.khung.bench_thu.chay_som`.

Đo nhiều lượt để so trước và sau: `python3 cong_cu/do_bench.py`.
## Tải nguồn và cache (#1120)

`dung_ci.sh` chỉ tải đúng commit Frappe, ERPNext đã ghim (`fetch --depth 1 <SHA>`), không tải lịch sử. Trước đó hai lần clone đầy đủ tốn trung vị 93 giây trên 27 lượt. Đổi phiên bản hay lùi lại thì chỉ đổi SHA trong tệp này, không có bản cũ nào còn sót.

KHÔNG dùng cache gói của GitHub. Đã thử ngày 28/12/2026 với uv, yarn, pip: gói 2,3 GB, lấy cache về mất 26 giây rồi dựng thêm 52 giây, tổng 78 giây; không cache là 72 giây. Cache không nhanh hơn mà thêm một nguồn phải canh. Database, site, phiên và bí mật luôn dựng mới.
