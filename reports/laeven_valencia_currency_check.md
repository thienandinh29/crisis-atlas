# Đối chiếu đợt EMP với Laeven & Valencia 2018 (khủng hoảng TIỀN TỆ)

Nguồn: `SYSTEMIC BANKING CRISES DATABASE_2018.xlsx` (IMF WP/18/206, Laeven & Valencia 2018), sheet `Crisis Years`, cột Currency Crisis: các năm khủng hoảng tiền tệ, 1970–2017. L&V chỉ ghi **năm**, còn nhãn EMP của đồ án theo **tháng** và theo ngưỡng riêng từng nước; hai tiêu chí khác nhau (định nghĩa của L&V dựa trên mức mất giá danh nghĩa theo năm), nên đây là đối chiếu mô tả, không phải "đáp án".

Quy tắc ghép (đặt trong config trước khi ghép): khởi phát EMP trùng khủng hoảng L&V của cùng nước khi nằm trong [năm L&V − 1, năm L&V + 1] (cửa sổ 3 năm; một phần trùng hợp là ngẫu nhiên, nhất là ở nước có nhiều đợt). Đợt EMP sau 2017 (8 đợt 3σ) không được so vì file hết ở 2017.

- Khủng hoảng tiền tệ L&V của 12 nước trong 1995–2017: **13**; có đợt EMP 3σ gần: **9**; có đợt EMP 3σ hoặc 2σ gần: **11**.
- Đợt EMP 3σ trong 1995–2017: **24**; có khủng hoảng tiền tệ L&V gần: **8**; không có: **16**.
- Nước không có khủng hoảng tiền tệ L&V nào trong 1995–2017: IND, CHL.

## Khủng hoảng tiền tệ (L&V) và đợt EMP gần

| Nước   |   Năm L&V | Khởi phát EMP 3σ gần   | Khởi phát EMP 2σ gần   |
|:-------|----------:|:-----------------------|:-----------------------|
| ARG    |      2002 | 2002-01                | 2002-01                |
| ARG    |      2013 | —                      | 2014-01                |
| BRA    |      1999 | 1999-01                | 1998-09, 2000-04       |
| BRA    |      2015 | —                      | —                      |
| IDN    |      1998 | 1997-12                | 1997-08                |
| KOR    |      1998 | 1997-11                | 1997-11                |
| MEX    |      1995 | 1994-12                | 1994-12, 1995-10       |
| MYS    |      1998 | 1997-07                | 1997-07                |
| PHL    |      1998 | 1997-07                | 1997-07, 1998-06       |
| THA    |      1998 | 1997-07                | 1997-07                |
| TUR    |      1996 | —                      | 1995-12                |
| TUR    |      2001 | 2001-02                | 2001-02                |
| ZAF    |      2015 | —                      | —                      |

## Đợt EMP 3σ trong 1995–2017 và khủng hoảng tiền tệ gần

| Nước   | Khởi phát   | Làn sóng   | Năm L&V gần   |
|:-------|:------------|:-----------|:--------------|
| IND    | 1995-09     | none       | —             |
| ZAF    | 1996-04     | none       | —             |
| MYS    | 1997-07     | 1997       | 1998          |
| PHL    | 1997-07     | 1997       | 1998          |
| THA    | 1997-07     | 1997       | 1998          |
| IND    | 1997-11     | 1997       | —             |
| KOR    | 1997-11     | 1997       | 1998          |
| IDN    | 1997-12     | 1997       | 1998          |
| BRA    | 1999-01     | none       | 1999          |
| CHL    | 1999-06     | none       | —             |
| TUR    | 2001-02     | none       | 2001          |
| ARG    | 2002-01     | none       | 2002          |
| CHL    | 2007-08     | none       | —             |
| IND    | 2008-09     | 2008       | —             |
| CHL    | 2008-10     | 2008       | —             |
| IDN    | 2008-10     | 2008       | —             |
| KOR    | 2008-10     | 2008       | —             |
| MEX    | 2008-10     | 2008       | —             |
| TUR    | 2008-10     | 2008       | —             |
| ZAF    | 2008-10     | 2008       | —             |
| IND    | 2011-09     | none       | —             |
| IND    | 2012-05     | none       | —             |
| IND    | 2013-06     | 2013       | —             |
| ARG    | 2015-12     | none       | —             |

## Khủng hoảng tiền tệ trước 1995 (không ghép)

ARG 1975, ARG 1981, ARG 1987, BRA 1976, BRA 1982, BRA 1987, BRA 1992, CHL 1972, CHL 1982, IDN 1979, MEX 1977, MEX 1982, PHL 1983, TUR 1978, TUR 1984, TUR 1991, ZAF 1984

Một đợt EMP không có khủng hoảng L&V đi kèm (hoặc ngược lại) không tự nó là sai nhãn: L&V đòi mất giá ≥ 30% trong năm, EMP gộp cả mất dự trữ và dùng ngưỡng riêng từng nước.
