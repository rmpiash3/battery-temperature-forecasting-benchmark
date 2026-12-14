# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 60 s, seed 42

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO                      transformer      6       0.0649      0.0340      0.1051      0.4875     0.2853       0.0024
  LOCO                             lstm      6       0.0658      0.0348      0.1084      0.4770     0.2594       0.0017
  LOCO                              gru      6       0.0667      0.0353      0.1060      0.4632     0.2274       0.0019
  LOCO                 hybrid_conformal      6       0.0693      0.0384      0.1151      0.4478     0.3112      -0.0002
  LOCO            extra_trees_increment      6       0.0699      0.0390      0.1159      0.4410     0.2960      -0.0004
  LOCO hist_gradient_boosting_increment      6       0.0699      0.0386      0.1156      0.4430     0.3032      -0.0005
  LOCO                    adaptive_gate      6       0.0827      0.0391      0.1781      0.3975     0.3109      -0.0012
  LOCO                      physics_gru      6       0.0867      0.0399      0.1785      0.3582     0.2203      -0.0020
  LOCO                  ridge_increment      6       0.1102      0.0552      0.1879      0.1725     0.0405      -0.0008
  LOCO                      persistence      6       0.1466      0.0618      0.2809      0.0000     0.0000       0.0046
  LOPO                              gru      3       0.1031      0.0404      0.1895      0.2910     0.1979      -0.0070
  LOPO                      transformer      3       0.1043      0.0375      0.2013      0.3099     0.2518      -0.0079
  LOPO                 hybrid_conformal      3       0.1051      0.0428      0.1995      0.2879     0.2631       0.0028
  LOPO hist_gradient_boosting_increment      3       0.1052      0.0435      0.1995      0.2856     0.2674       0.0044
  LOPO                             lstm      3       0.1061      0.0415      0.2002      0.2817     0.2257      -0.0134
  LOPO            extra_trees_increment      3       0.1074      0.0438      0.2055      0.2757     0.2547       0.0010
  LOPO                    adaptive_gate      3       0.1100      0.0428      0.2141      0.2701     0.2234      -0.0008
  LOPO                      physics_gru      3       0.1145      0.0438      0.2137      0.2211     0.1296       0.0022
  LOPO                  ridge_increment      3       0.1198      0.0593      0.2070      0.1244     0.0599      -0.0030
  LOPO                      persistence      3       0.1460      0.0634      0.2757      0.0000     0.0000       0.0051
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          2       0.0127
  LOCO                    adaptive_gate           persistence      6           6          0      -0.0639
  LOCO            extra_trees_increment           persistence      6           6          0      -0.0766
  LOCO                              gru extra_trees_increment      6           4          1      -0.0033
  LOCO                              gru           persistence      6           6          0      -0.0799
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           2          1       0.0000
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.0766
  LOCO                 hybrid_conformal extra_trees_increment      6           5          0      -0.0007
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.0773
  LOCO                             lstm extra_trees_increment      6           5          1      -0.0042
  LOCO                             lstm           persistence      6           6          0      -0.0808
  LOCO                      physics_gru extra_trees_increment      6           1          5       0.0168
  LOCO                      physics_gru           persistence      6           6          0      -0.0599
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.0402
  LOCO                  ridge_increment           persistence      6           6          0      -0.0364
  LOCO                      transformer extra_trees_increment      6           5          1      -0.0051
  LOCO                      transformer           persistence      6           6          0      -0.0817
  LOPO                    adaptive_gate extra_trees_increment      3           1          1       0.0026
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0360
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0386
  LOPO                              gru extra_trees_increment      3           2          1      -0.0043
  LOPO                              gru           persistence      3           3          0      -0.0429
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           1          0      -0.0022
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0408
  LOPO                 hybrid_conformal extra_trees_increment      3           2          0      -0.0023
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0409
  LOPO                             lstm extra_trees_increment      3           2          1      -0.0013
  LOPO                             lstm           persistence      3           3          0      -0.0399
  LOPO                      physics_gru extra_trees_increment      3           0          2       0.0072
  LOPO                      physics_gru           persistence      3           3          0      -0.0315
  LOPO                  ridge_increment extra_trees_increment      3           0          3       0.0124
  LOPO                  ridge_increment           persistence      3           3          0      -0.0262
  LOPO                      transformer extra_trees_increment      3           2          1      -0.0031
  LOPO                      transformer           persistence      3           3          0      -0.0417
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7844801099743622,
 "persistence_q90_pooled_C": 0.26688842773437504
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8537       0.9922         0.2998                        0.9931                          0.6109
    BMP_cell2                      0.8486       0.9862         0.2657                        0.9919                          0.6097
    BMR_cell1                      0.7585       0.8614         0.3115                        0.6700                          0.3921
    BMR_cell2                      0.7761       0.8880         0.2762                        0.6654                          0.3896
    SPM_cell1                      0.6945       0.7528         0.0991                        0.9740                          0.5937
    SPM_cell2                      0.7634       0.8691         0.1268                        0.9719                          0.5919
```
