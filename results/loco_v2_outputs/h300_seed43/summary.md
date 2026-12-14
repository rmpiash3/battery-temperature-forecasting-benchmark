# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 300 s, seed 43

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO                 hybrid_conformal      6       0.1158      0.0540      0.2218      0.5099     0.3298      -0.0020
  LOCO            extra_trees_increment      6       0.1159      0.0558      0.2280      0.5056     0.3309      -0.0012
  LOCO hist_gradient_boosting_increment      6       0.1167      0.0540      0.2228      0.5066     0.3067      -0.0040
  LOCO                             lstm      6       0.1204      0.0535      0.2337      0.4952     0.2733      -0.0055
  LOCO                              gru      6       0.1221      0.0528      0.2501      0.4982     0.2666      -0.0086
  LOCO                      transformer      6       0.1224      0.0515      0.2666      0.5085     0.2901      -0.0117
  LOCO                    adaptive_gate      6       0.2004      0.0557      0.5294      0.3880     0.2377      -0.0093
  LOCO                      physics_gru      6       0.2084      0.0573      0.5338      0.3462     0.2313      -0.0148
  LOCO                  ridge_increment      6       0.2423      0.0862      0.4725      0.1106    -0.1641      -0.0042
  LOCO                      persistence      6       0.3237      0.0964      0.7364      0.0000     0.0000       0.0045
  LOPO            extra_trees_increment      3       0.2462      0.0662      0.5528      0.2630     0.2228      -0.0162
  LOPO                 hybrid_conformal      3       0.2486      0.0646      0.5617      0.2642     0.2104      -0.0113
  LOPO hist_gradient_boosting_increment      3       0.2505      0.0654      0.5689      0.2629     0.2003      -0.0091
  LOPO                              gru      3       0.2530      0.0582      0.5630      0.2455     0.1109      -0.0122
  LOPO                    adaptive_gate      3       0.2593      0.0623      0.5974      0.2575     0.1602      -0.0057
  LOPO                             lstm      3       0.2595      0.0644      0.5841      0.2317     0.1610      -0.0209
  LOPO                      transformer      3       0.2601      0.0552      0.5916      0.2510     0.1376      -0.0272
  LOPO                      physics_gru      3       0.2649      0.0604      0.5993      0.2271     0.1288      -0.0081
  LOPO                  ridge_increment      3       0.2768      0.0924      0.5544      0.0368    -0.1858      -0.0006
  LOPO                      persistence      3       0.3220      0.0999      0.7113      0.0000     0.0000       0.0037
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           1          2       0.0844
  LOCO                    adaptive_gate           persistence      6           6          0      -0.1233
  LOCO            extra_trees_increment           persistence      6           6          0      -0.2078
  LOCO                              gru extra_trees_increment      6           2          4       0.0062
  LOCO                              gru           persistence      6           6          0      -0.2016
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           3          2       0.0007
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.2070
  LOCO                 hybrid_conformal extra_trees_increment      6           3          1      -0.0001
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2079
  LOCO                             lstm extra_trees_increment      6           2          4       0.0045
  LOCO                             lstm           persistence      6           6          0      -0.2033
  LOCO                      physics_gru extra_trees_increment      6           1          5       0.0925
  LOCO                      physics_gru           persistence      6           6          0      -0.1153
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.1264
  LOCO                  ridge_increment           persistence      6           4          2      -0.0814
  LOCO                      transformer extra_trees_increment      6           2          3       0.0065
  LOCO                      transformer           persistence      6           6          0      -0.2013
  LOPO                    adaptive_gate extra_trees_increment      3           1          1       0.0132
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0627
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0759
  LOPO                              gru extra_trees_increment      3           1          2       0.0068
  LOPO                              gru           persistence      3           3          0      -0.0690
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           2          1       0.0043
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0715
  LOPO                 hybrid_conformal extra_trees_increment      3           1          1       0.0024
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0735
  LOPO                             lstm extra_trees_increment      3           1          2       0.0133
  LOPO                             lstm           persistence      3           3          0      -0.0626
  LOPO                      physics_gru extra_trees_increment      3           1          2       0.0187
  LOPO                      physics_gru           persistence      3           3          0      -0.0571
  LOPO                  ridge_increment extra_trees_increment      3           0          2       0.0306
  LOPO                  ridge_increment           persistence      3           2          1      -0.0452
  LOPO                      transformer extra_trees_increment      3           1          2       0.0140
  LOPO                      transformer           persistence      3           3          0      -0.0619
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7384624173109692,
 "persistence_q90_pooled_C": 0.4957630157470704
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8057       0.9935         0.4799                        0.9960                          1.1339
    BMP_cell2                      0.8020       0.9885         0.4244                        0.9950                          1.1322
    BMR_cell1                      0.6923       0.8267         0.5954                        0.6387                          0.6778
    BMR_cell2                      0.7253       0.8806         0.5791                        0.6360                          0.6751
    SPM_cell1                      0.6659       0.7786         0.1805                        0.9847                          1.1157
    SPM_cell2                      0.7218       0.8753         0.2123                        0.9830                          1.1127
```
