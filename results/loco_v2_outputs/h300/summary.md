# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 300 s, seed 42

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO            extra_trees_increment      6       0.1172      0.0557      0.2331      0.5016     0.3289      -0.0010
  LOCO hist_gradient_boosting_increment      6       0.1179      0.0533      0.2301      0.5028     0.3018      -0.0034
  LOCO                 hybrid_conformal      6       0.1187      0.0539      0.2395      0.5043     0.3278      -0.0014
  LOCO                              gru      6       0.1225      0.0577      0.2180      0.4837     0.2662      -0.0092
  LOCO                             lstm      6       0.1233      0.0519      0.2548      0.4937     0.2688      -0.0068
  LOCO                      transformer      6       0.1236      0.0517      0.2306      0.5038     0.2795      -0.0102
  LOCO                    adaptive_gate      6       0.2201      0.0559      0.5117      0.3597     0.2632      -0.0092
  LOCO                      physics_gru      6       0.2334      0.0599      0.5336      0.3022     0.2410      -0.0112
  LOCO                  ridge_increment      6       0.2416      0.0854      0.4710      0.1110    -0.1631      -0.0030
  LOCO                      persistence      6       0.3237      0.0964      0.7364      0.0000     0.0000       0.0045
  LOPO                              gru      3       0.2424      0.0591      0.5388      0.2718     0.1641      -0.0211
  LOPO            extra_trees_increment      3       0.2482      0.0660      0.5578      0.2586     0.2158      -0.0098
  LOPO                 hybrid_conformal      3       0.2499      0.0637      0.5652      0.2628     0.2055      -0.0057
  LOPO hist_gradient_boosting_increment      3       0.2520      0.0643      0.5706      0.2572     0.1979      -0.0052
  LOPO                      transformer      3       0.2561      0.0644      0.5853      0.2557     0.1772      -0.0204
  LOPO                             lstm      3       0.2607      0.0604      0.5887      0.2366     0.1421      -0.0216
  LOPO                    adaptive_gate      3       0.2607      0.0643      0.5984      0.2478     0.1588      -0.0092
  LOPO                      physics_gru      3       0.2643      0.0667      0.6005      0.2254     0.1558      -0.0128
  LOPO                  ridge_increment      3       0.2778      0.0931      0.5540      0.0290    -0.2023      -0.0011
  LOPO                      persistence      3       0.3220      0.0999      0.7113      0.0000     0.0000       0.0037
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          3       0.1029
  LOCO                    adaptive_gate           persistence      6           6          0      -0.1036
  LOCO            extra_trees_increment           persistence      6           6          0      -0.2065
  LOCO                              gru extra_trees_increment      6           2          4       0.0054
  LOCO                              gru           persistence      6           6          0      -0.2012
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           2          2       0.0007
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.2058
  LOCO                 hybrid_conformal extra_trees_increment      6           3          2       0.0016
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2049
  LOCO                             lstm extra_trees_increment      6           2          4       0.0062
  LOCO                             lstm           persistence      6           6          0      -0.2004
  LOCO                      physics_gru extra_trees_increment      6           0          5       0.1163
  LOCO                      physics_gru           persistence      6           6          0      -0.0903
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.1244
  LOCO                  ridge_increment           persistence      6           4          2      -0.0821
  LOCO                      transformer extra_trees_increment      6           2          2       0.0065
  LOCO                      transformer           persistence      6           6          0      -0.2001
  LOPO                    adaptive_gate extra_trees_increment      3           1          1       0.0126
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0613
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0739
  LOPO                              gru extra_trees_increment      3           2          1      -0.0057
  LOPO                              gru           persistence      3           3          0      -0.0796
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           1          1       0.0038
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0700
  LOPO                 hybrid_conformal extra_trees_increment      3           1          1       0.0017
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0722
  LOPO                             lstm extra_trees_increment      3           1          2       0.0125
  LOPO                             lstm           persistence      3           3          0      -0.0614
  LOPO                      physics_gru extra_trees_increment      3           0          2       0.0161
  LOPO                      physics_gru           persistence      3           3          0      -0.0577
  LOPO                  ridge_increment extra_trees_increment      3           1          2       0.0296
  LOPO                  ridge_increment           persistence      3           2          1      -0.0443
  LOPO                      transformer extra_trees_increment      3           1          1       0.0079
  LOPO                      transformer           persistence      3           3          0      -0.0660
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.746303935423837,
 "persistence_q90_pooled_C": 0.4957630157470704
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8124       0.9936         0.4917                        0.9960                          1.1339
    BMP_cell2                      0.8082       0.9880         0.4190                        0.9950                          1.1322
    BMR_cell1                      0.7033       0.8290         0.5982                        0.6387                          0.6778
    BMR_cell2                      0.7309       0.8749         0.6585                        0.6360                          0.6751
    SPM_cell1                      0.6782       0.7845         0.1832                        0.9847                          1.1157
    SPM_cell2                      0.7320       0.8767         0.2152                        0.9830                          1.1127
```
