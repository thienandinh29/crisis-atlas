# Kiểm tra tạm với các đợt nổi tiếng (không phải Laeven & Valencia)

Danh sách 24 sự kiện ở `config/known_episodes.yaml` (viết từ hiểu biết chung, cố định trước khi xem kết quả). Khớp nếu khởi phát của đợt EMP nằm trong ±3 tháng.

- **3σ:** khớp 18/24 sự kiện.
- **2σ:** khớp 20/24 sự kiện.
- Theo chiều ngược lại: 17/32 đợt 3σ trong cửa sổ nằm gần một sự kiện trong danh sách (danh sách chỉ có các sự kiện nổi tiếng nên con số này không phải độ chính xác).

| country   | date    | note                                       | 3σ      | 2σ      |
|:----------|:--------|:-------------------------------------------|:--------|:--------|
| MEX       | 1994-12 | khủng hoảng peso Mexico                    | 1994-12 | 1994-12 |
| THA       | 1997-07 | thả nổi baht                               | 1997-07 | 1997-07 |
| IDN       | 1997-08 | thả nổi rupiah                             | —       | 1997-08 |
| KOR       | 1997-11 | khủng hoảng won                            | 1997-11 | 1997-11 |
| MYS       | 1997-07 | ringgit mất giá                            | 1997-07 | 1997-07 |
| PHL       | 1997-07 | thả nổi peso                               | 1997-07 | 1997-07 |
| BRA       | 1999-01 | thả nổi real                               | 1999-01 | —       |
| TUR       | 2001-02 | thả nổi lira                               | 2001-02 | 2001-02 |
| ARG       | 2002-01 | chấm dứt currency board                    | 2002-01 | 2002-01 |
| ZAF       | 2001-12 | rand sụt mạnh cuối 2001                    | —       | 2001-12 |
| BRA       | 2002-09 | real mất giá trước bầu cử                  | —       | 2002-07 |
| MEX       | 2008-10 | khủng hoảng tài chính toàn cầu             | 2008-10 | 2008-10 |
| KOR       | 2008-10 | khủng hoảng tài chính toàn cầu             | 2008-10 | 2008-10 |
| ZAF       | 2008-10 | khủng hoảng tài chính toàn cầu             | 2008-10 | 2008-10 |
| IND       | 2013-08 | taper tantrum, rupee                       | 2013-06 | 2013-05 |
| BRA       | 2015-09 | real sụt mạnh                              | —       | —       |
| ZAF       | 2015-12 | rand sụt mạnh sau thay bộ trưởng tài chính | —       | —       |
| ARG       | 2018-08 | khủng hoảng peso 2018                      | 2018-08 | 2018-05 |
| TUR       | 2018-08 | khủng hoảng lira 2018                      | 2018-08 | 2018-08 |
| ARG       | 2019-08 | peso sụt sau bầu cử sơ bộ                  | 2019-08 | 2019-08 |
| MEX       | 2020-03 | Covid                                      | 2020-03 | 2020-03 |
| BRA       | 2020-03 | Covid                                      | —       | —       |
| TUR       | 2021-12 | lira sụp cuối 2021                         | 2021-11 | 2021-11 |
| ARG       | 2023-12 | phá giá peso                               | 2023-12 | 2023-12 |

Cột 3σ/2σ ghi tháng khởi phát của đợt khớp; "—" là không có đợt nào trong ± dung sai.
