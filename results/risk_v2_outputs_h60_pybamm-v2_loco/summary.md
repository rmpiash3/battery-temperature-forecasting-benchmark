# Risk v2 summary (adaptive gate, seed 42, h = 60 s, PyBaMM set: v2)

```
{
 "weights": {
  "ridge": 0.0,
  "hist_gradient_boosting": 0.6,
  "extra_trees": 0.25,
  "persistence": 0.0,
  "thermal_slope": 0.15
 },
 "conformal_q90_C": 0.05523313862234147,
 "ood_threshold": 1.5925341844558716,
 "ambient_threshold_C": 28.100000381469727,
 "std_scale_conformal90_oxford_valcell": 0.7093716637040681,
 "persistence_conformal_q90_valcell_C": 0.0819311141967773,
 "std_scale_conformal90_oxford": 0.7844801099743622,
 "persistence_conformal_q90_C": 0.26688842773437504,
 "oxford_scale_source": "loco",
 "std_scale_conformal90_pybamm_calib": 8.162138365243297,
 "persistence_conformal_q90_pybamm_calib_C": 2.437572479248047
}
```
Gate physics-branch fraction: oxford_cross_val 0.00, oxford_cross_test 0.03, calce_cx2_external 0.88, pybamm_calib 0.99, pybamm_test 1.00

## Interval calibration

```
      eval_setting                       method     n  rmse_C  bias_C  picp80  mpiw80_C  picp90  mpiw90_C  picp95  mpiw95_C  winkler90_C  crps_C
  oxford_cross_val                     gate_raw 40000  0.0427 -0.0063  0.9180    0.1085  0.9537    0.1392  0.9700    0.1659       0.1812  0.0190
  oxford_cross_val        gate_conformal_oxford 40000  0.0427 -0.0063  0.8690    0.0851  0.9194    0.1092  0.9458    0.1302       0.1735  0.0183
  oxford_cross_val persistence_conformal_oxford 40000  0.0635  0.0002  0.9799    0.4158  0.9885    0.5337  0.9928    0.6360       0.5569  0.0462
  oxford_cross_val        gate_conformal_pybamm 40000  0.0427 -0.0063  0.9999    0.8855  0.9999    1.1366  1.0000    1.3543       1.1368  0.0823
  oxford_cross_val persistence_conformal_pybamm 40000  0.0635  0.0002  1.0000    3.7980  1.0000    4.8747  1.0000    5.8086       4.8751  0.3474
 oxford_cross_test                     gate_raw 40000  0.0665 -0.0079  0.8700    0.1491  0.9228    0.1913  0.9496    0.2280       0.2605  0.0293
 oxford_cross_test        gate_conformal_oxford 40000  0.0665 -0.0079  0.8030    0.1170  0.8718    0.1501  0.9101    0.1789       0.2605  0.0289
 oxford_cross_test persistence_conformal_oxford 40000  0.1449  0.0027  0.9018    0.4158  0.9303    0.5337  0.9464    0.6360       0.7780  0.0717
 oxford_cross_test        gate_conformal_pybamm 40000  0.0665 -0.0079  0.9999    1.2168  1.0000    1.5618  1.0000    1.8610       1.5619  0.1135
 oxford_cross_test persistence_conformal_pybamm 40000  0.1449  0.0027  1.0000    3.7980  1.0000    4.8747  1.0000    5.8086       4.8751  0.3519
calce_cx2_external                     gate_raw  5920  0.9365 -0.1352  0.5125    0.3854  0.6037    0.4947  0.6968    0.5895       4.2863  0.2903
calce_cx2_external        gate_conformal_oxford  5920  0.9365 -0.1352  0.4331    0.3024  0.5147    0.3881  0.5802    0.4624       4.5599  0.2957
calce_cx2_external persistence_conformal_oxford  5920  0.9227 -0.0123  0.8225    0.4158  0.8252    0.5337  0.8279    0.6360       3.9295  0.2324
calce_cx2_external        gate_conformal_pybamm  5920  0.9365 -0.1352  0.9438    3.1460  0.9639    4.0379  0.9691    4.8114       5.2127  0.4119
calce_cx2_external persistence_conformal_pybamm  5920  0.9227 -0.0123  0.9789    3.7980  0.9829    4.8747  0.9863    5.8086       5.4314  0.4344
      pybamm_calib                     gate_raw  3280  1.3795 -0.2947  0.2412    0.3734  0.3168    0.4793  0.3915    0.5711      11.9265  0.7099
      pybamm_calib        gate_conformal_oxford  3280  1.3795 -0.2947  0.1768    0.2930  0.2436    0.3760  0.2982    0.4480      12.6020  0.7231
      pybamm_calib persistence_conformal_oxford  3280  1.5172  0.1052  0.1628    0.4158  0.2326    0.5337  0.3009    0.6360      14.7376  0.8694
      pybamm_calib        gate_conformal_pybamm  3280  1.3795 -0.2947  0.8652    3.0481  0.9000    3.9121  0.9247    4.6616       6.4859  0.6298
      pybamm_calib persistence_conformal_pybamm  3280  1.5172  0.1052  0.8552    3.7980  0.8997    4.8747  0.9412    5.8086       7.5697  0.7641
       pybamm_test                     gate_raw  3194  1.5611 -0.2714  0.2464    0.3520  0.3378    0.4517  0.4004    0.5383      14.0645  0.8079
       pybamm_test        gate_conformal_oxford  3194  1.5611 -0.2714  0.1869    0.2761  0.2502    0.3544  0.3100    0.4223      14.6773  0.8199
       pybamm_test persistence_conformal_oxford  3194  1.7121  0.1042  0.1343    0.4158  0.1794    0.5337  0.2223    0.6360      17.6290  1.0165
       pybamm_test        gate_conformal_pybamm  3194  1.5611 -0.2714  0.8049    2.8727  0.8594    3.6871  0.8929    4.3935       7.2755  0.7067
       pybamm_test persistence_conformal_pybamm  3194  1.7121  0.1042  0.8156    3.7980  0.8738    4.8747  0.9158    5.8086       8.6356  0.8648
```

## Exceedance scores (event: actual T >= 45 C)

```
            eval_setting     score    n  events  event_rate  auroc  recall_at_fa5  brier    ece  max_prob
      calce_cx2_external   p_gauss 5920    2712      0.4581 0.9993         0.9989 0.0010 0.0011    1.0000
calce_cx2_external_onset   p_gauss 3208       4      0.0012 0.5460         0.2500 0.0012 0.0012    0.0000
      calce_cx2_external     p_iso 5920    2712      0.4581 0.9992         0.9985 0.0015 0.0092    0.9942
calce_cx2_external_onset     p_iso 3208       4      0.0012 0.4913         0.0000 0.0022 0.0116    0.2286
      calce_cx2_external tri_gauss 5920    2712      0.4581 0.9989         0.9989    NaN    NaN       NaN
calce_cx2_external_onset tri_gauss 3208       4      0.0012 0.2775         0.2500    NaN    NaN       NaN
      calce_cx2_external   tri_iso 5920    2712      0.4581 0.9989         0.9989    NaN    NaN       NaN
calce_cx2_external_onset   tri_iso 3208       4      0.0012 0.2757         0.2500    NaN    NaN       NaN
      calce_cx2_external   ucb90_C 5920    2712      0.4581 0.9989         0.9989    NaN    NaN       NaN
calce_cx2_external_onset   ucb90_C 3208       4      0.0012 0.2722         0.2500    NaN    NaN       NaN
      calce_cx2_external current_C 5920    2712      0.4581 0.9989         0.9989    NaN    NaN       NaN
calce_cx2_external_onset current_C 3208       4      0.0012 0.2791         0.2500    NaN    NaN       NaN
             pybamm_test   p_gauss 3194    1436      0.4496 0.9908         0.9826 0.0290 0.0292    1.0000
       pybamm_test_onset   p_gauss 1745      47      0.0269 0.9141         0.7447 0.0256 0.0260    0.6619
             pybamm_test     p_iso 3194    1436      0.4496 0.9831         0.9791 0.0240 0.0121    0.9942
       pybamm_test_onset     p_iso 1745      47      0.0269 0.6782         0.3617 0.0214 0.0128    0.8571
             pybamm_test tri_gauss 3194    1436      0.4496 0.9955         0.9805    NaN    NaN       NaN
       pybamm_test_onset tri_gauss 1745      47      0.0269 0.9252         0.5532    NaN    NaN       NaN
             pybamm_test   tri_iso 3194    1436      0.4496 0.9955         0.9805    NaN    NaN       NaN
       pybamm_test_onset   tri_iso 1745      47      0.0269 0.9253         0.5532    NaN    NaN       NaN
             pybamm_test   ucb90_C 3194    1436      0.4496 0.9955         0.9805    NaN    NaN       NaN
       pybamm_test_onset   ucb90_C 1745      47      0.0269 0.9251         0.5319    NaN    NaN       NaN
             pybamm_test current_C 3194    1436      0.4496 0.9945         0.9735    NaN    NaN       NaN
       pybamm_test_onset current_C 1745      47      0.0269 0.9001         0.4043    NaN    NaN       NaN
```

## Risk by actual temperature bin

```
fine_bin    n  mean_pred_C   bias_C  p_gauss  p_iso  tri_iso  tri_iso_min       eval_setting
     <40 2423      29.7942  -0.0506   0.0000 0.0093   0.0210       0.0136 calce_cx2_external
   40-45  785      41.4226  -0.1509   0.0015 0.0270   0.1215       0.0143 calce_cx2_external
   45-50 1698      48.3798  -0.0774   0.9980 0.9926   0.7797       0.0136 calce_cx2_external
   50-55 1013      50.1172  -0.3909   0.9990 0.9932   0.8317       0.0139 calce_cx2_external
   55-60    1      23.0540 -31.9460   0.0000 0.0093   0.0140       0.0140 calce_cx2_external
     <40 1281      32.0956  -0.1849   0.0000 0.0093   0.0291       0.0136        pybamm_test
   40-45  477      42.0606  -0.3316   0.0649 0.0985   0.1732       0.0209        pybamm_test
   45-50  381      47.0878  -0.2944   0.8323 0.8567   0.6750       0.0505        pybamm_test
   50-55  343      51.9750  -0.2567   0.9941 0.9873   0.8679       0.1666        pybamm_test
   55-60  223      57.0115  -0.3196   1.0000 0.9942   0.9331       0.7662        pybamm_test
   60-65  171      62.1699  -0.3556   1.0000 0.9942   0.9524       0.9268        pybamm_test
   65-70  146      67.0630  -0.5012   1.0000 0.9942   0.9562       0.9482        pybamm_test
    >=70  172      75.0181  -0.3863   1.0000 0.9942   0.9569       0.9561        pybamm_test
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
       <45 calce_cx2_external  3152     55        1         0
     45-50 calce_cx2_external     2      1      344      1351
     50-55 calce_cx2_external     1      0       36       976
      >=55 calce_cx2_external     1      0        0         0
       <45       pybamm_calib  1709     51       19         0
     45-50       pybamm_calib    15     33      229       206
     50-55       pybamm_calib     1      1        9       331
      >=55       pybamm_calib     0      0        0       676
       <45        pybamm_test  1688     39       31         0
     45-50        pybamm_test    29     34      132       186
     50-55        pybamm_test     2      0       11       330
      >=55        pybamm_test     0      0        0       712
```

## Alarm rates (alarm = warning or critical)

```
      eval_setting     n  n_actual_ge45  false_alarm_rate  miss_rate
  oxford_cross_val 40000              0            0.0000        NaN
 oxford_cross_test 40000              0            0.0000        NaN
calce_cx2_external  5920           2712            0.0003     0.0018
      pybamm_calib  3280           1501            0.0107     0.0333
       pybamm_test  3194           1436            0.0176     0.0453
```
