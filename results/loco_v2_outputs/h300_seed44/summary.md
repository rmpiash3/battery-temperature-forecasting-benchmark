# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 300 s, seed 44

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO            extra_trees_increment      6       0.1164      0.0555      0.2290      0.5052     0.3262      -0.0013
  LOCO hist_gradient_boosting_increment      6       0.1183      0.0536      0.2280      0.5015     0.3008      -0.0034
  LOCO                 hybrid_conformal      6       0.1188      0.0539      0.2365      0.5060     0.3236      -0.0016
  LOCO                      transformer      6       0.1234      0.0470      0.2321      0.4953     0.2283       0.0038
  LOCO                             lstm      6       0.1271      0.0546      0.2578      0.4916     0.2707      -0.0092
  LOCO                              gru      6       0.1283      0.0512      0.2677      0.4894     0.2828      -0.0065
  LOCO                    adaptive_gate      6       0.1883      0.0562      0.4835      0.4048     0.3038      -0.0069
  LOCO                      physics_gru      6       0.1976      0.0595      0.4879      0.3539     0.2086      -0.0102
  LOCO                  ridge_increment      6       0.2417      0.0852      0.4680      0.1095    -0.1753      -0.0017
  LOCO                      persistence      6       0.3237      0.0964      0.7364      0.0000     0.0000       0.0045
  LOPO            extra_trees_increment      3       0.2452      0.0666      0.5509      0.2650     0.2256      -0.0101
  LOPO                 hybrid_conformal      3       0.2470      0.0652      0.5581      0.2675     0.2154      -0.0058
  LOPO                              gru      3       0.2473      0.0613      0.5487      0.2542     0.1478      -0.0225
  LOPO                             lstm      3       0.2489      0.0618      0.5523      0.2496     0.1436      -0.0211
  LOPO hist_gradient_boosting_increment      3       0.2496      0.0660      0.5621      0.2564     0.2098      -0.0054
  LOPO                    adaptive_gate      3       0.2515      0.0636      0.5743      0.2678     0.1926       0.0015
  LOPO                      transformer      3       0.2601      0.0580      0.5921      0.2491     0.1603      -0.0192
  LOPO                      physics_gru      3       0.2603      0.0660      0.5766      0.2120     0.1069      -0.0010
  LOPO                  ridge_increment      3       0.2773      0.0925      0.5565      0.0369    -0.1815      -0.0012
  LOPO                      persistence      3       0.3220      0.0999      0.7113      0.0000     0.0000       0.0037
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          3       0.0719
  LOCO                    adaptive_gate           persistence      6           6          0      -0.1354
  LOCO            extra_trees_increment           persistence      6           6          0      -0.2073
  LOCO                              gru extra_trees_increment      6           2          4       0.0119
  LOCO                              gru           persistence      6           6          0      -0.1954
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           1          3       0.0019
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.2054
  LOCO                 hybrid_conformal extra_trees_increment      6           3          2       0.0024
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2049
  LOCO                             lstm extra_trees_increment      6           2          3       0.0107
  LOCO                             lstm           persistence      6           6          0      -0.1966
  LOCO                      physics_gru extra_trees_increment      6           0          5       0.0812
  LOCO                      physics_gru           persistence      6           6          0      -0.1261
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.1253
  LOCO                  ridge_increment           persistence      6           4          2      -0.0820
  LOCO                      transformer extra_trees_increment      6           2          3       0.0070
  LOCO                      transformer           persistence      6           6          0      -0.2003
  LOPO                    adaptive_gate extra_trees_increment      3           2          1       0.0063
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0705
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0768
  LOPO                              gru extra_trees_increment      3           1          1       0.0021
  LOPO                              gru           persistence      3           3          0      -0.0747
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           0          2       0.0044
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0724
  LOPO                 hybrid_conformal extra_trees_increment      3           2          1       0.0018
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0750
  LOPO                             lstm extra_trees_increment      3           1          1       0.0037
  LOPO                             lstm           persistence      3           3          0      -0.0731
  LOPO                      physics_gru extra_trees_increment      3           0          2       0.0150
  LOPO                      physics_gru           persistence      3           3          0      -0.0617
  LOPO                  ridge_increment extra_trees_increment      3           0          3       0.0321
  LOPO                  ridge_increment           persistence      3           2          1      -0.0447
  LOPO                      transformer extra_trees_increment      3           1          2       0.0148
  LOPO                      transformer           persistence      3           3          0      -0.0620
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7398792529056598,
 "persistence_q90_pooled_C": 0.4957630157470704
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8034       0.9929         0.4767                        0.9960                          1.1339
    BMP_cell2                      0.7998       0.9875         0.4025                        0.9950                          1.1322
    BMR_cell1                      0.6947       0.8260         0.5672                        0.6387                          0.6778
    BMR_cell2                      0.7354       0.8930         0.5742                        0.6360                          0.6751
    SPM_cell1                      0.6707       0.7815         0.1820                        0.9847                          1.1157
    SPM_cell2                      0.7169       0.8636         0.2072                        0.9830                          1.1127
```
