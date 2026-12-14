# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 600 s, seed 43

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO            extra_trees_increment      6       0.1983      0.0772      0.4077      0.4613     0.2617      -0.0050
  LOCO hist_gradient_boosting_increment      6       0.2001      0.0733      0.4110      0.4685     0.2482      -0.0073
  LOCO                      transformer      6       0.2002      0.0706      0.4054      0.4761     0.2315       0.0027
  LOCO                             lstm      6       0.2065      0.0714      0.4206      0.4488     0.2276      -0.0058
  LOCO                              gru      6       0.2085      0.0772      0.4262      0.4553     0.2387      -0.0142
  LOCO                 hybrid_conformal      6       0.2107      0.0746      0.4241      0.4627     0.2716      -0.0040
  LOCO                    adaptive_gate      6       0.3167      0.0800      0.8423      0.3655     0.2355      -0.0076
  LOCO                      physics_gru      6       0.3382      0.0795      0.8490      0.3219     0.1976      -0.0131
  LOCO                  ridge_increment      6       0.3992      0.1197      0.8200      0.0547    -0.3331      -0.0098
  LOCO                      persistence      6       0.5038      0.1375      1.1959      0.0000     0.0000       0.0041
  LOPO                 hybrid_conformal      3       0.4126      0.1073      0.9196      0.1630     0.0447      -0.0214
  LOPO            extra_trees_increment      3       0.4139      0.1073      0.9144      0.1507     0.0033      -0.0256
  LOPO hist_gradient_boosting_increment      3       0.4170      0.1008      0.9206      0.1497    -0.0391      -0.0154
  LOPO                              gru      3       0.4199      0.0914      0.8995      0.1186    -0.2163      -0.0346
  LOPO                      physics_gru      3       0.4214      0.0941      0.9652      0.1891     0.0719      -0.0027
  LOPO                    adaptive_gate      3       0.4215      0.0934      0.9615      0.1849     0.0513      -0.0043
  LOPO                             lstm      3       0.4337      0.0969      0.9167      0.0723    -0.3020      -0.0240
  LOPO                      transformer      3       0.4454      0.0955      0.9588      0.0714    -0.2772      -0.0374
  LOPO                  ridge_increment      3       0.4501      0.1352      0.9114     -0.0391    -0.3749       0.0067
  LOPO                      persistence      3       0.4995      0.1440      1.1337      0.0000     0.0000       0.0046
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          3       0.1184
  LOCO                    adaptive_gate           persistence      6           6          0      -0.1871
  LOCO            extra_trees_increment           persistence      6           6          0      -0.3055
  LOCO                              gru extra_trees_increment      6           1          4       0.0102
  LOCO                              gru           persistence      6           6          0      -0.2953
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           2          1       0.0018
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.3037
  LOCO                 hybrid_conformal extra_trees_increment      6           4          2       0.0124
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2931
  LOCO                             lstm extra_trees_increment      6           1          4       0.0082
  LOCO                             lstm           persistence      6           6          0      -0.2973
  LOCO                      physics_gru extra_trees_increment      6           1          4       0.1399
  LOCO                      physics_gru           persistence      6           6          0      -0.1656
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.2009
  LOCO                  ridge_increment           persistence      6           4          2      -0.1046
  LOCO                      transformer extra_trees_increment      6           2          2       0.0018
  LOCO                      transformer           persistence      6           6          0      -0.3036
  LOPO                    adaptive_gate extra_trees_increment      3           2          1       0.0075
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0781
  LOPO            extra_trees_increment           persistence      3           2          0      -0.0856
  LOPO                              gru extra_trees_increment      3           2          1       0.0059
  LOPO                              gru           persistence      3           2          1      -0.0797
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           1          2       0.0030
  LOPO hist_gradient_boosting_increment           persistence      3           2          1      -0.0826
  LOPO                 hybrid_conformal extra_trees_increment      3           1          1      -0.0013
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0869
  LOPO                             lstm extra_trees_increment      3           1          1       0.0198
  LOPO                             lstm           persistence      3           2          1      -0.0658
  LOPO                      physics_gru extra_trees_increment      3           2          1       0.0075
  LOPO                      physics_gru           persistence      3           3          0      -0.0781
  LOPO                  ridge_increment extra_trees_increment      3           0          2       0.0361
  LOPO                  ridge_increment           persistence      3           2          1      -0.0495
  LOPO                      transformer extra_trees_increment      3           1          2       0.0315
  LOPO                      transformer           persistence      3           2          1      -0.0541
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.6963831969399105,
 "persistence_q90_pooled_C": 0.7424461364746094
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.7567       0.9939         0.7215                        0.9960                          1.7073
    BMP_cell2                      0.7530       0.9887         0.6072                        0.9961                          1.7077
    BMR_cell1                      0.6492       0.8124         0.9469                        0.6374                          1.0035
    BMR_cell2                      0.6696       0.8522         0.8590                        0.6163                          0.9728
    SPM_cell1                      0.6558       0.8256         0.3043                        0.9886                          1.6882
    SPM_cell2                      0.6807       0.8728         0.3114                        0.9870                          1.6842
```
