# Đối chiếu đợt EMP với Laeven & Valencia 2026 (khủng hoảng ngân hàng)

Nguồn: `SYSTEMIC_BANKING_CRISES_DATABASE_2026.xlsx` (IMF WP 2026/094, Laeven & Valencia 2026). **Đây là cơ sở dữ liệu khủng hoảng NGÂN HÀNG theo năm, không có khủng hoảng tiền tệ.** Vì vậy bảng dưới KHÔNG kiểm chứng nhãn áp lực ngoại hối; nó chỉ cho biết các đợt áp lực ngoại hối có đi cùng khủng hoảng ngân hàng ("khủng hoảng song hành") hay không. Đối chiếu đúng loại nằm ở `laeven_valencia_currency_check.md` (bản 2018).

Quy tắc ghép (đặt trong config trước khi xem kết quả): khởi phát EMP trùng khủng hoảng ngân hàng của cùng nước khi nằm trong [năm bắt đầu − 1, năm bắt đầu + 1] (L&V chỉ có năm, nên cửa sổ là 3 năm). Cửa sổ rộng nên một phần trùng hợp là ngẫu nhiên, nhất là ở nước có nhiều đợt (Ấn Độ, Argentina, Chile).

- Khủng hoảng ngân hàng của 12 nước bắt đầu từ 1994: **10**; trong đó có đợt EMP 3σ gần: **9**; có đợt EMP 3σ hoặc 2σ gần: **9**.
- Đợt EMP 3σ trong cửa sổ nghiên cứu: **32**; trong đó có khủng hoảng ngân hàng gần: **7**; không có: **25**.
- Nước trong config không có dòng nào ở L&V: ZAF.

## Khủng hoảng ngân hàng (L&V) và đợt EMP gần

| Nước   |   L&V bắt đầu |   L&V kết thúc | Khởi phát EMP 3σ gần   | Khởi phát EMP 2σ gần   |
|:-------|--------------:|---------------:|:-----------------------|:-----------------------|
| ARG    |          1995 |           1995 | —                      | —                      |
| ARG    |          2001 |           2003 | 2002-01                | 2002-01                |
| BRA    |          1994 |           1998 | 1994-02                | 1994-01                |
| IDN    |          1997 |           2001 | 1997-12                | 1997-08                |
| KOR    |          1997 |           1998 | 1997-11                | 1997-11                |
| MEX    |          1994 |           1996 | 1994-12                | 1994-12, 1995-10       |
| MYS    |          1997 |           1999 | 1997-07                | 1997-07                |
| PHL    |          1997 |           2001 | 1997-07                | 1997-07, 1998-06       |
| THA    |          1997 |           2000 | 1997-07                | 1997-07                |
| TUR    |          2000 |           2001 | 2001-02                | 2001-02                |

## Đợt EMP 3σ và khủng hoảng ngân hàng gần

| Nước   | Khởi phát   | Làn sóng   | L&V bắt đầu gần   |
|:-------|:------------|:-----------|:------------------|
| IND    | 1995-09     | none       | —                 |
| ZAF    | 1996-04     | none       | —                 |
| MYS    | 1997-07     | 1997       | 1997              |
| PHL    | 1997-07     | 1997       | 1997              |
| THA    | 1997-07     | 1997       | 1997              |
| IND    | 1997-11     | 1997       | —                 |
| KOR    | 1997-11     | 1997       | 1997              |
| IDN    | 1997-12     | 1997       | 1997              |
| BRA    | 1999-01     | none       | —                 |
| CHL    | 1999-06     | none       | —                 |
| TUR    | 2001-02     | none       | 2000              |
| ARG    | 2002-01     | none       | 2001              |
| CHL    | 2007-08     | none       | —                 |
| IND    | 2008-09     | 2008       | —                 |
| CHL    | 2008-10     | 2008       | —                 |
| IDN    | 2008-10     | 2008       | —                 |
| KOR    | 2008-10     | 2008       | —                 |
| MEX    | 2008-10     | 2008       | —                 |
| TUR    | 2008-10     | 2008       | —                 |
| ZAF    | 2008-10     | 2008       | —                 |
| IND    | 2011-09     | none       | —                 |
| IND    | 2012-05     | none       | —                 |
| IND    | 2013-06     | 2013       | —                 |
| ARG    | 2015-12     | none       | —                 |
| ARG    | 2018-08     | 2018       | —                 |
| TUR    | 2018-08     | 2018       | —                 |
| ARG    | 2019-08     | none       | —                 |
| CHL    | 2020-01     | none       | —                 |
| MEX    | 2020-03     | 2020       | —                 |
| TUR    | 2021-11     | none       | —                 |
| CHL    | 2022-06     | 2022       | —                 |
| ARG    | 2023-12     | none       | —                 |

## Khủng hoảng ngân hàng bắt đầu trước cửa sổ (không ghép)

ARG 1980, ARG 1989, BRA 1990, CHL 1976, CHL 1981, IND 1993, MEX 1981, PHL 1983, THA 1983, TUR 1982

Ngoài ra: L&V chỉ ghi năm; nhãn EMP của đồ án theo tháng; hai bên đo hai hiện tượng khác nhau, nên một đợt EMP không có khủng hoảng ngân hàng đi kèm không phải là sai nhãn.
