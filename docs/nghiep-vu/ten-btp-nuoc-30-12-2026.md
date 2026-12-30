# Đổi 11 tên bán thành phẩm nước, ngừng BTPN00025 (30/12/2026)

Anh Việt chọn "Làm hết" ngày 30/12/2026. Tài liệu này để Codex rà bảng tên trước khi đổi trên site. Không có mã nguồn, không merge.

## Luật áp dụng
- Giữ mã, chỉ đổi `item_name`. Khuôn trong `vagabond/ten_btp.py`: "Tên tiếng Anh, tên tiếng Việt (ghi chú)", đúng một dấu phẩy ngoài ngoặc.
- Không xoá mã, không sửa chứng từ cũ. Tên trên phiếu cũ giữ nguyên.
- Phần "(túi ... gram)" giữ theo bảng đã duyệt 23/12.

## Bảng tên
| Mã | Tên hiện nay | Tên mới | Căn cứ |
|---|---|---|---|
| BTPN00004 | Palm sugar syrup, xốt thốt nốt nước (túi 320 gram) | Palm sugar syrup, nước đường thốt nốt (túi 320 gram) | Công thức chỉ có nước thốt nốt và đường |
| BTPN00006 | Frozen lychee, vải đông lạnh (túi 500 gram) | Lychee sauce, xốt vải (túi 500 gram) | Công thức là xốt: vải, trái cây xay, đường |
| BTPN00015 | Avocado cheese foam, cheese foam bơ | Avocado cheese foam, kem phô mai bơ | Menu gọi "Kem Phô Mai" |
| BTPN00016 | Pumpkin cheese foam, cheese foam bí | Pumpkin cheese foam, kem phô mai bí | Như trên |
| BTPN00017 | Cheese foam, cheese foam | Cheese foam, kem phô mai | Hai nửa lặp nhau |
| BTPN00019 | Thanh tra fruit, thanh trà (túi 500 gram) | Marian plum sauce, xốt thanh trà (túi 500 gram) | Mã trái tươi NVLT00319 đã gọi là Marian plum |
| BTPN00022 | Plum, mận (túi 500 gram) | Plum sauce, xốt mận (túi 500 gram) | Trái và đường, cùng kiểu xốt hồng BTPN00003 |
| BTPN00030 | Spirulina cheese foam, cheese foam tảo | Spirulina cheese foam, kem phô mai tảo xoắn | Như BTPN00015 |
| BTPN00031 | Matcha coconut foam, foam matcha dừa | Matcha coconut foam, kem bọt matcha dừa | Tiếng Việt còn chữ Anh |
| BTPN00032 | Pond apple, bình bát (túi 500 gram) | Pond apple sauce, xốt bình bát (túi 500 gram) | Trái, đường, chất làm đặc |
| BTPN00033 | Soursop, mãng cầu (túi 500 gram) | Soursop sauce, xốt mãng cầu (túi 500 gram) | Trái, đường, chất làm đặc |

## Ngừng mã
BTPN00025 (cốt trà hoa nhài): không công thức nào dùng, không tồn, không có sổ kho. Quầy pha mời khách, phiếu xuất dùng ghi thẳng NVLT00147 và NVLT00302.

## Cặp gần giống giữa nước và bánh
| Cặp | Kết quả so công thức | Đề nghị |
|---|---|---|
| BTPN00002 và BTPB00137 (xốt caramel) | Cùng thành phần, tỉ lệ gần bằng nhau | Bàn sau 01/01/2027 |
| BTPN00002 và BTPB00213 | Mã bánh thêm vani, ít đường hơn | Giữ riêng |
| BTPN00020 và BTPB00080 (cà phê) | Cùng thành phần, khác lượng ra | Giữ riêng, chờ rõ cách pha |
| BTPN00001, 00003, 00022, 00032, 00033 với các mứt bên bánh | Khác thành phần hoặc tỉ lệ | Giữ riêng |

## Nhờ Codex rà
1. Tên mới có đúng khuôn `ten_btp`, có trùng hay dễ lẫn với tên nào trong `vagabond/patches/v994_ten_btp.json` không?
2. Có chỗ nào trong mã dò theo tên cũ của 11 mã này không (tem, giấy cân, tìm món, sổ tay)?
3. Tiếng Anh, tiếng Việt có tên nào sai nghĩa không?
4. Ngừng BTPN00025 có hook hay việc tự động nào còn trông vào mã này không?
