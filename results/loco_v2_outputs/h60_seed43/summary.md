# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 60 s, seed 43

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO                      transformer      6       0.0655      0.0346      0.1106      0.4856     0.2883       0.0009
  LOCO                              gru      6       0.0660      0.0352      0.1063      0.4661     0.2536      -0.0027
  LOCO                             lstm      6       0.0670      0.0352      0.1115      0.4623     0.2395      -0.0023
  LOCO                 hybrid_conformal      6       0.0698      0.0382      0.1171      0.4450     0.2985      -0.0003
  LOCO            extra_trees_increment      6       0.0702      0.0390      0.1171      0.4392     0.2922      -0.0006
  LOCO hist_gradient_boosting_increment      6       0.0705      0.0384      0.1168      0.4398     0.2811      -0.0008
  LOCO                    adaptive_gate      6       0.0882      0.0391      0.1772      0.3767     0.2979      -0.0039
  LOCO                      physics_gru      6       0.0933      0.0404      0.1778      0.3381     0.2098      -0.0046
  LOCO                  ridge_increment      6       0.1104      0.0553      0.1888      0.1714     0.0397      -0.0014
  LOCO                      persistence      6       0.1466      0.0618      0.2809      0.0000     0.0000       0.0046
  LOPO                 hybrid_conformal      3       0.1014      0.0428      0.1894      0.3027     0.2709       0.0016
  LOPO                      transformer      3       0.1018      0.0383      0.1977      0.3252     0.2828      -0.0106
  LOPO hist_gradient_boosting_increment      3       0.1025      0.0429      0.1902      0.2940     0.2485       0.0036
  LOPO            extra_trees_increment      3       0.1029      0.0439      0.1926      0.2929     0.2709       0.0009
  LOPO                             lstm      3       0.1042      0.0397      0.1975      0.2984     0.2385      -0.0083
  LOPO                              gru      3       0.1059      0.0388      0.1974      0.2830     0.1773      -0.0044
  LOPO                    adaptive_gate      3       0.1080      0.0427      0.2091      0.2794     0.2415       0.0020
  LOPO                      physics_gru      3       0.1121      0.0426      0.2087      0.2368     0.1392       0.0021
  LOPO                  ridge_increment      3       0.1202      0.0593      0.2084      0.1236     0.0621      -0.0023
  LOPO                      persistence      3       0.1460      0.0634      0.2757      0.0000     0.0000       0.0051
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           1          3       0.0180
  LOCO                    adaptive_gate           persistence      6           6          0      -0.0584
  LOCO            extra_trees_increment           persistence      6           6          0      -0.0763
  LOCO                              gru extra_trees_increment      6           4          1      -0.0042
  LOCO                              gru           persistence      6           6          0      -0.0805
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           2          2       0.0003
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.0761
  LOCO                 hybrid_conformal extra_trees_increment      6           4          0      -0.0004
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.0768
  LOCO                             lstm extra_trees_increment      6           5          1      -0.0032
  LOCO                             lstm           persistence      6           6          0      -0.0795
  LOCO                      physics_gru extra_trees_increment      6           1          5       0.0231
  LOCO                      physics_gru           persistence      6           6          0      -0.0533
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.0402
  LOCO                  ridge_increment           persistence      6           6          0      -0.0362
  LOCO                      transformer extra_trees_increment      6           5          0      -0.0047
  LOCO                      transformer           persistence      6           6          0      -0.0811
  LOPO                    adaptive_gate extra_trees_increment      3           1          1       0.0051
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0380
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0431
  LOPO                              gru extra_trees_increment      3           1          2       0.0030
  LOPO                              gru           persistence      3           3          0      -0.0401
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           2          1      -0.0004
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0435
  LOPO                 hybrid_conformal extra_trees_increment      3           2          0      -0.0015
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0445
  LOPO                             lstm extra_trees_increment      3           1          2       0.0013
  LOPO                             lstm           persistence      3           3          0      -0.0418
  LOPO                      physics_gru extra_trees_increment      3           1          2       0.0092
  LOPO                      physics_gru           persistence      3           3          0      -0.0339
  LOPO                  ridge_increment extra_trees_increment      3           0          3       0.0173
  LOPO                  ridge_increment           persistence      3           3          0      -0.0258
  LOPO                      transformer extra_trees_increment      3           2          1      -0.0010
  LOPO                      transformer           persistence      3           3          0      -0.0441
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7803451118988559,
 "persistence_q90_pooled_C": 0.26688842773437504
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8509       0.9920         0.2971                        0.9931                          0.6109
    BMP_cell2                      0.8458       0.9861         0.2668                        0.9919                          0.6097
    BMR_cell1                      0.7609       0.8722         0.3364                        0.6700                          0.3921
    BMR_cell2                      0.7688       0.8837         0.3020                        0.6654                          0.3896
    SPM_cell1                      0.6880       0.7468         0.0989                        0.9740                          0.5937
    SPM_cell2                      0.7588       0.8690         0.1263                        0.9719                          0.5919
```
