# Risk v2 summary (adaptive gate, seed 42, h = 600 s, PyBaMM set: v2)

```
{
 "weights": {
  "ridge": 0.05,
  "hist_gradient_boosting": 0.65,
  "extra_trees": 0.15,
  "persistence": 0.1,
  "thermal_slope": 0.05
 },
 "conformal_q90_C": 0.11822574386783338,
 "ood_threshold": 1.6009089946746826,
 "ambient_threshold_C": 28.100000381469727,
 "std_scale_conformal90_oxford_valcell": 0.5974324156953437,
 "persistence_conformal_q90_valcell_C": 0.18879547119140613,
 "std_scale_conformal90_oxford": 0.7113765536573159,
 "persistence_conformal_q90_C": 0.7424461364746094,
 "oxford_scale_source": "loco",
 "std_scale_conformal90_pybamm_calib": 6.061566078858214,
 "persistence_conformal_q90_pybamm_calib_C": 11.374919509887697
}
```
Gate physics-branch fraction: oxford_cross_val 0.00, oxford_cross_test 0.03, calce_cx2_external 0.89, pybamm_calib 0.99, pybamm_test 1.00

## Interval calibration

```
      eval_setting                       method     n  rmse_C  bias_C  picp80  mpiw80_C  picp90  mpiw90_C  picp95  mpiw95_C  winkler90_C  crps_C
  oxford_cross_val                     gate_raw 40000  0.0934 -0.0093  0.9437    0.2777  0.9696    0.3564  0.9802    0.4247       0.4186  0.0425
  oxford_cross_val        gate_conformal_oxford 40000  0.0934 -0.0093  0.8845    0.1975  0.9311    0.2535  0.9537    0.3021       0.3707  0.0395
  oxford_cross_val persistence_conformal_oxford 40000  0.1433  0.0001  0.9890    1.1568  0.9941    1.4848  0.9961    1.7692       1.5162  0.1213
  oxford_cross_val        gate_conformal_pybamm 40000  0.0934 -0.0093  0.9996    1.6832  0.9998    2.1604  0.9999    2.5742       2.1612  0.1572
  oxford_cross_val persistence_conformal_pybamm 40000  0.1433  0.0001  1.0000   17.7235  1.0000   22.7478  1.0000   27.1057      22.7498  1.6171
 oxford_cross_test                     gate_raw 40000  0.2553 -0.0103  0.8983    0.4708  0.9433    0.6042  0.9642    0.7200       0.7512  0.0816
 oxford_cross_test        gate_conformal_oxford 40000  0.2553 -0.0103  0.8060    0.3349  0.8786    0.4298  0.9152    0.5122       0.6996  0.0786
 oxford_cross_test persistence_conformal_oxford 40000  0.5252  0.0030  0.9153    1.1568  0.9396    1.4848  0.9551    1.7692       2.5415  0.2113
 oxford_cross_test        gate_conformal_pybamm 40000  0.2553 -0.0103  0.9980    2.8536  0.9989    3.6625  0.9994    4.3642       3.6677  0.2689
 oxford_cross_test persistence_conformal_pybamm 40000  0.5252  0.0030  1.0000   17.7235  1.0000   22.7478  1.0000   27.1057      22.7498  1.6316
calce_cx2_external                     gate_raw  3893  2.4557 -0.1772  0.5497    1.3911  0.5792    1.7855  0.6160    2.1276      12.2659  0.8693
calce_cx2_external        gate_conformal_oxford  3893  2.4557 -0.1772  0.5143    0.9896  0.5387    1.2702  0.5590    1.5135      13.6926  0.8927
calce_cx2_external persistence_conformal_oxford  3893  2.4476 -0.1330  0.5243    1.1568  0.5315    1.4848  0.5376    1.7692      12.0094  0.8175
calce_cx2_external        gate_conformal_pybamm  3893  2.4557 -0.1772  0.9553    8.4325  0.9854   10.8230  0.9874   12.8964      13.9434  1.1282
calce_cx2_external persistence_conformal_pybamm  3893  2.4476 -0.1330  0.9915   17.7235  0.9936   22.7478  0.9936   27.1057      24.6178  1.8367
      pybamm_calib                     gate_raw  2848  7.6185 -0.0382  0.1408    2.5344  0.1935    3.2528  0.2612    3.8760      70.3034  4.3061
      pybamm_calib        gate_conformal_oxford  2848  7.6185 -0.0382  0.1015    1.8029  0.1289    2.3140  0.1573    2.7573      76.9248  4.4319
      pybamm_calib persistence_conformal_oxford  2848  8.4733  1.5726  0.0225    1.1568  0.0288    1.4848  0.0365    1.7692     110.2869  5.9213
      pybamm_calib        gate_conformal_pybamm  2848  7.6185 -0.0382  0.8153   15.3623  0.8996   19.7173  0.9361   23.4946      35.1724  3.6206
      pybamm_calib persistence_conformal_pybamm  2848  8.4733  1.5726  0.8237   17.7235  0.8999   22.7478  0.9291   27.1057      38.8951  4.3870
       pybamm_test                     gate_raw  2762  8.4676  0.4896  0.1061    2.4442  0.1506    3.1372  0.1930    3.7382      83.9039  4.9839
       pybamm_test        gate_conformal_oxford  2762  8.4676  0.4896  0.0648    1.7388  0.0887    2.2317  0.1191    2.6592      90.6841  5.1138
       pybamm_test persistence_conformal_oxford  2762  9.3869  2.1425  0.0127    1.1568  0.0177    1.4848  0.0257    1.7692     126.7158  6.7456
       pybamm_test        gate_conformal_pybamm  2762  8.4676  0.4896  0.7752   14.8160  0.8610   19.0161  0.9127   22.6591      39.8311  4.0643
       pybamm_test persistence_conformal_pybamm  2762  9.3869  2.1425  0.7875   17.7235  0.8602   22.7478  0.8993   27.1057      44.1586  4.9551
```

## Exceedance scores (event: actual T >= 45 C)

```
            eval_setting     score    n  events  event_rate  auroc  recall_at_fa5  brier    ece  max_prob
      calce_cx2_external   p_gauss 3893    2199      0.5649 0.9941         0.9932 0.0045 0.0051    1.0000
calce_cx2_external_onset   p_gauss 1703      15      0.0088 0.1348         0.0000 0.0090 0.0096    0.2032
      calce_cx2_external     p_iso 3893    2199      0.5649 0.9958         0.9932 0.0123 0.0619    0.9732
calce_cx2_external_onset     p_iso 1703      15      0.0088 0.3883         0.0000 0.0205 0.0886    0.3778
      calce_cx2_external tri_gauss 3893    2199      0.5649 0.9936         0.9932    NaN    NaN       NaN
calce_cx2_external_onset tri_gauss 1703      15      0.0088 0.0653         0.0000    NaN    NaN       NaN
      calce_cx2_external   tri_iso 3893    2199      0.5649 0.9936         0.9932    NaN    NaN       NaN
calce_cx2_external_onset   tri_iso 1703      15      0.0088 0.0653         0.0000    NaN    NaN       NaN
      calce_cx2_external   ucb90_C 3893    2199      0.5649 0.9933         0.9932    NaN    NaN       NaN
calce_cx2_external_onset   ucb90_C 1703      15      0.0088 0.0193         0.0000    NaN    NaN       NaN
      calce_cx2_external current_C 3893    2199      0.5649 0.9933         0.9932    NaN    NaN       NaN
calce_cx2_external_onset current_C 1703      15      0.0088 0.0172         0.0000    NaN    NaN       NaN
             pybamm_test   p_gauss 2762    1195      0.4327 0.9083         0.7046 0.1501 0.1469    1.0000
       pybamm_test_onset   p_gauss 1387     193      0.1391 0.7499         0.3679 0.1346 0.1363    0.5420
             pybamm_test     p_iso 2762    1195      0.4327 0.9028         0.6653 0.1139 0.0393    0.9732
       pybamm_test_onset     p_iso 1387     193      0.1391 0.7102         0.3316 0.1074 0.0343    0.4146
             pybamm_test tri_gauss 2762    1195      0.4327 0.9128         0.7732    NaN    NaN       NaN
       pybamm_test_onset tri_gauss 1387     193      0.1391 0.6822         0.2953    NaN    NaN       NaN
             pybamm_test   tri_iso 2762    1195      0.4327 0.9119         0.7515    NaN    NaN       NaN
       pybamm_test_onset   tri_iso 1387     193      0.1391 0.6902         0.3057    NaN    NaN       NaN
             pybamm_test   ucb90_C 2762    1195      0.4327 0.9114         0.7715    NaN    NaN       NaN
       pybamm_test_onset   ucb90_C 1387     193      0.1391 0.6642         0.2953    NaN    NaN       NaN
             pybamm_test current_C 2762    1195      0.4327 0.8913         0.7464    NaN    NaN       NaN
       pybamm_test_onset current_C 1387     193      0.1391 0.5608         0.0674    NaN    NaN       NaN
```

## Risk by actual temperature bin

```
fine_bin    n  mean_pred_C   bias_C  p_gauss  p_iso  tri_iso  tri_iso_min       eval_setting
     <40 1294      29.7909   0.1791   0.0000 0.0756   0.0547       0.0436 calce_cx2_external
   40-45  400      41.3206  -0.4271   0.0154 0.1739   0.2110       0.0437 calce_cx2_external
   45-50 1471      48.6009   0.1411   1.0000 0.9588   0.7798       0.6477 calce_cx2_external
   50-55  728      49.0981  -1.3164   0.9793 0.9370   0.7953       0.0442 calce_cx2_external
     <40 1145      34.3266   1.9711   0.0277 0.1133   0.1072       0.0434        pybamm_test
   40-45  422      44.0671   1.6761   0.4876 0.4636   0.4502       0.0455        pybamm_test
   45-50  325      49.4853   2.1567   0.7820 0.7288   0.6995       0.0453        pybamm_test
   50-55  299      51.9723  -0.3201   0.7863 0.7540   0.7347       0.0454        pybamm_test
   55-60  185      59.7249   2.3830   0.9567 0.9036   0.8856       0.0493        pybamm_test
   60-65  130      60.5110  -2.0306   0.8460 0.8205   0.8033       0.0457        pybamm_test
   65-70  112      60.9892  -6.5768   0.8320 0.8096   0.7909       0.0453        pybamm_test
    >=70  144      64.1754 -11.5097   0.8399 0.8122   0.7980       0.0485        pybamm_test
```

## Band x actual class (TRI with isotonic P)

```
temp_class       eval_setting   low  watch  warning  critical
       <45   oxford_cross_val 40000      0        0         0
     45-50   oxford_cross_val     0      0        0         0
     50-55   oxford_cross_val     0      0        0         0
      >=55   oxford_cross_val     0      0        0         0
       <45  oxford_cross_test 40000      0        0         0
     45-50  oxford_cross_test     0      0        0         0
     50-55  oxford_cross_test     0      0        0         0
      >=55  oxford_cross_test     0      0        0         0
       <45 calce_cx2_external  1541    153        0         0
     45-50 calce_cx2_external     0      0      325      1146
     50-55 calce_cx2_external    15      0       37       676
      >=55 calce_cx2_external     0      0        0         0
       <45       pybamm_calib  1126    301       83        40
     45-50       pybamm_calib    52     51      119       211
     50-55       pybamm_calib    26     27       39       211
      >=55       pybamm_calib    48     23       34       457
       <45        pybamm_test  1138    247      128        54
     45-50        pybamm_test    32     43       52       198
     50-55        pybamm_test    49     16       22       212
      >=55        pybamm_test    54     20       24       473
```

## Alarm rates (alarm = warning or critical)

```
      eval_setting     n  n_actual_ge45  false_alarm_rate  miss_rate
  oxford_cross_val 40000              0            0.0000        NaN
 oxford_cross_test 40000              0            0.0000        NaN
calce_cx2_external  3893           2199            0.0000     0.0068
      pybamm_calib  2848           1298            0.0794     0.1749
       pybamm_test  2762           1195            0.1161     0.1791
```
