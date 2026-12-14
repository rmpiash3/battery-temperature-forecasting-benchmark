# Preprocess v2 log

Grid 30 s; horizons [60, 300, 600] s; segment gap 900 s; spike threshold 3.0 C

- Oxford BMP_cell1: raw rows 69,698; temperature invalid 25.6 %; spikes removed 0; ambient invalid 17.1 %; voltage invalid 3.0 %; grid rows 1,029,666; segments 8
- Oxford BMP_cell2: raw rows 73,009; temperature invalid 28.9 %; spikes removed 0; ambient invalid 16.4 %; voltage invalid 2.9 %; grid rows 1,029,284; segments 7
- Oxford BMR_cell1: raw rows 228,122; temperature invalid 58.4 %; spikes removed 1; ambient invalid 75.2 %; voltage invalid 2.6 %; grid rows 1,029,352; segments 6
- Oxford BMR_cell2: raw rows 255,601; temperature invalid 64.3 %; spikes removed 4; ambient invalid 81.7 %; voltage invalid 2.2 %; grid rows 1,029,753; segments 8
- Oxford SPM_cell1: raw rows 77,936; temperature invalid 31.6 %; spikes removed 6; ambient invalid 33.6 %; voltage invalid 2.8 %; grid rows 1,029,750; segments 7
- Oxford SPM_cell2: raw rows 76,612; temperature invalid 30.5 %; spikes removed 0; ambient invalid 32.7 %; voltage invalid 2.8 %; grid rows 1,029,830; segments 5
- CALCE CX2_4: raw rows 278,457; files 120; spikes removed 7; grid rows 9,059; segments 114

## Dataset description

```
            dataset        split  cells_or_files  segments  grid_rows     hours   T_min_C   T_max_C  T_mean_C  T_std_C  target_h60_std_C  frac_T_ge_45C  c_rate_abs_p95
Oxford (cross-cell)        train               3        21    3088768 25739.733 23.660000 38.240002 25.809999    1.353             1.342          0.000           1.000
Oxford (cross-cell)          val               1         7    1029284  8577.367 23.750000 29.010000 25.344000    0.568             0.566          0.000           0.354
Oxford (cross-cell)         test               2        13    2059583 17163.192 23.690001 37.029999 26.049000    1.515             1.503          0.000           1.139
        CALCE CX2_4 chamber 25 C              27        27       1885    15.708 20.000000 52.000000 27.622999    5.552             5.481          0.038           1.000
        CALCE CX2_4 chamber 35 C              28        28       1849    15.408 21.000000 35.000000 31.112000    2.895             2.818          0.000           1.000
        CALCE CX2_4 chamber 45 C              29        29       1799    14.992 20.000000 52.000000 40.791000    3.781             3.535          0.042           1.000
        CALCE CX2_4 chamber 55 C              30        30       3526    29.383 21.000000 57.000000 48.140999    5.133             4.947          0.941           1.000
        CALCE CX2_4          all             114       114       9059    75.492 20.000000 57.000000 38.936001    9.696             9.668          0.382           1.000
```