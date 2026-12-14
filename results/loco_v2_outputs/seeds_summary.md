# Leave-one-cell-out over seeds 42, 43, 44

Skill = 1 - RMSE/RMSE_persistence. skill_mean = mean over seeds of the fold-mean skill;
skill_sd_over_seeds = SD of that mean over seeds; min/max over all folds and seeds;
folds_below_persistence counts fold x seed combinations with negative skill.

## h = 60 s

```
scheme                            model  skill_mean  skill_sd_over_seeds  n_seeds  skill_min_fold  skill_max_fold  folds_below_persistence
  LOCO                      transformer       0.488                0.003        3           0.285           0.683                        0
  LOCO                             lstm       0.471                0.008        3           0.240           0.693                        0
  LOCO                              gru       0.469                0.007        3           0.227           0.696                        0
  LOCO                 hybrid_conformal       0.447                0.002        3           0.298           0.661                        0
  LOCO            extra_trees_increment       0.441                0.002        3           0.292           0.659                        0
  LOCO hist_gradient_boosting_increment       0.441                0.002        3           0.280           0.653                        0
  LOCO                    adaptive_gate       0.392                0.013        3           0.298           0.603                        0
  LOCO                      physics_gru       0.355                0.016        3           0.210           0.599                        0
  LOCO                  ridge_increment       0.172                0.001        3           0.040           0.362                        0
  LOPO                      transformer       0.308                0.018        3           0.204           0.414                        0
  LOPO                 hybrid_conformal       0.295                0.007        3           0.257           0.324                        0
  LOPO                             lstm       0.294                0.010        3           0.214           0.395                        0
  LOPO hist_gradient_boosting_increment       0.288                0.005        3           0.249           0.324                        0
  LOPO            extra_trees_increment       0.285                0.009        3           0.255           0.309                        0
  LOPO                              gru       0.285                0.006        3           0.167           0.388                        0
  LOPO                    adaptive_gate       0.274                0.005        3           0.223           0.325                        0
  LOPO                      physics_gru       0.224                0.012        3           0.130           0.328                        0
  LOPO                  ridge_increment       0.124                0.001        3           0.060           0.249                        0
```

## h = 300 s

```
scheme                            model  skill_mean  skill_sd_over_seeds  n_seeds  skill_min_fold  skill_max_fold  folds_below_persistence
  LOCO                 hybrid_conformal       0.507                0.003        3           0.324           0.774                        0
  LOCO            extra_trees_increment       0.504                0.002        3           0.326           0.783                        0
  LOCO hist_gradient_boosting_increment       0.504                0.003        3           0.301           0.774                        0
  LOCO                      transformer       0.503                0.007        3           0.228           0.776                        0
  LOCO                             lstm       0.493                0.002        3           0.269           0.769                        0
  LOCO                              gru       0.490                0.007        3           0.266           0.769                        0
  LOCO                    adaptive_gate       0.384                0.023        3           0.238           0.539                        0
  LOCO                      physics_gru       0.334                0.028        3           0.209           0.529                        0
  LOCO                  ridge_increment       0.110                0.001        3          -0.175           0.378                        6
  LOPO                 hybrid_conformal       0.265                0.002        3           0.205           0.362                        0
  LOPO            extra_trees_increment       0.262                0.003        3           0.216           0.339                        0
  LOPO hist_gradient_boosting_increment       0.259                0.004        3           0.198           0.356                        0
  LOPO                    adaptive_gate       0.258                0.010        3           0.159           0.376                        0
  LOPO                              gru       0.257                0.013        3           0.111           0.417                        0
  LOPO                      transformer       0.252                0.003        3           0.138           0.447                        0
  LOPO                             lstm       0.239                0.009        3           0.142           0.395                        0
  LOPO                      physics_gru       0.222                0.008        3           0.107           0.395                        0
  LOPO                  ridge_increment       0.034                0.005        3          -0.202           0.221                        3
```

## h = 600 s

```
scheme                            model  skill_mean  skill_sd_over_seeds  n_seeds  skill_min_fold  skill_max_fold  folds_below_persistence
  LOCO                             lstm       0.472                0.020        3           0.228           0.761                        0
  LOCO hist_gradient_boosting_increment       0.464                0.004        3           0.227           0.748                        0
  LOCO            extra_trees_increment       0.463                0.004        3           0.262           0.754                        0
  LOCO                 hybrid_conformal       0.463                0.005        3           0.264           0.707                        0
  LOCO                      transformer       0.461                0.014        3           0.216           0.730                        0
  LOCO                              gru       0.461                0.005        3           0.216           0.753                        0
  LOCO                    adaptive_gate       0.362                0.022        3           0.236           0.566                        0
  LOCO                      physics_gru       0.315                0.032        3           0.198           0.499                        0
  LOCO                  ridge_increment       0.055                0.002        3          -0.333           0.315                        6
  LOPO                    adaptive_gate       0.195                0.009        3           0.051           0.351                        0
  LOPO                 hybrid_conformal       0.174                0.010        3           0.045           0.280                        0
  LOPO                      physics_gru       0.162                0.029        3          -0.028           0.347                        1
  LOPO            extra_trees_increment       0.158                0.013        3           0.003           0.255                        0
  LOPO hist_gradient_boosting_increment       0.138                0.024        3          -0.066           0.300                        2
  LOPO                              gru       0.137                0.018        3          -0.216           0.399                        3
  LOPO                             lstm       0.111                0.038        3          -0.302           0.376                        3
  LOPO                      transformer       0.110                0.037        3          -0.277           0.399                        3
  LOPO                  ridge_increment      -0.044                0.005        3          -0.400           0.198                        3
```

## Paired bootstrap, summed over seeds (significant at 95 %)

```
 horizon_s scheme                            model   reference  folds  better_sig  worse_sig
        60   LOCO                    adaptive_gate persistence     18          18          0
        60   LOCO            extra_trees_increment persistence     18          18          0
        60   LOCO                              gru persistence     18          18          0
        60   LOCO hist_gradient_boosting_increment persistence     18          18          0
        60   LOCO                 hybrid_conformal persistence     18          18          0
        60   LOCO                             lstm persistence     18          18          0
        60   LOCO                      physics_gru persistence     18          18          0
        60   LOCO                  ridge_increment persistence     18          18          0
        60   LOCO                      transformer persistence     18          18          0
        60   LOPO                    adaptive_gate persistence      9           9          0
        60   LOPO            extra_trees_increment persistence      9           9          0
        60   LOPO                              gru persistence      9           9          0
        60   LOPO hist_gradient_boosting_increment persistence      9           9          0
        60   LOPO                 hybrid_conformal persistence      9           9          0
        60   LOPO                             lstm persistence      9           9          0
        60   LOPO                      physics_gru persistence      9           9          0
        60   LOPO                  ridge_increment persistence      9           9          0
        60   LOPO                      transformer persistence      9           9          0
       300   LOCO                    adaptive_gate persistence     18          18          0
       300   LOCO            extra_trees_increment persistence     18          18          0
       300   LOCO                              gru persistence     18          18          0
       300   LOCO hist_gradient_boosting_increment persistence     18          18          0
       300   LOCO                 hybrid_conformal persistence     18          18          0
       300   LOCO                             lstm persistence     18          18          0
       300   LOCO                      physics_gru persistence     18          18          0
       300   LOCO                  ridge_increment persistence     18          12          6
       300   LOCO                      transformer persistence     18          18          0
       300   LOPO                    adaptive_gate persistence      9           9          0
       300   LOPO            extra_trees_increment persistence      9           9          0
       300   LOPO                              gru persistence      9           9          0
       300   LOPO hist_gradient_boosting_increment persistence      9           9          0
       300   LOPO                 hybrid_conformal persistence      9           9          0
       300   LOPO                             lstm persistence      9           9          0
       300   LOPO                      physics_gru persistence      9           9          0
       300   LOPO                  ridge_increment persistence      9           6          3
       300   LOPO                      transformer persistence      9           9          0
       600   LOCO                    adaptive_gate persistence     18          18          0
       600   LOCO            extra_trees_increment persistence     18          18          0
       600   LOCO                              gru persistence     18          18          0
       600   LOCO hist_gradient_boosting_increment persistence     18          18          0
       600   LOCO                 hybrid_conformal persistence     18          18          0
       600   LOCO                             lstm persistence     18          18          0
       600   LOCO                      physics_gru persistence     18          18          0
       600   LOCO                  ridge_increment persistence     18          11          6
       600   LOCO                      transformer persistence     18          18          0
       600   LOPO                    adaptive_gate persistence      9           9          0
       600   LOPO            extra_trees_increment persistence      9           8          0
       600   LOPO                              gru persistence      9           6          3
       600   LOPO hist_gradient_boosting_increment persistence      9           6          2
       600   LOPO                 hybrid_conformal persistence      9           9          0
       600   LOPO                             lstm persistence      9           6          3
       600   LOPO                      physics_gru persistence      9           7          0
       600   LOPO                  ridge_increment persistence      9           6          3
       600   LOPO                      transformer persistence      9           6          3
```

## Cross-cell conformal 90 % coverage of the gate, per held-out cell over seeds

```
 horizon_s held_out_cell  picp90_gate_mean  picp90_gate_min  picp90_gate_max  mpiw90_gate_C
        60     BMP_cell1             0.992            0.992            0.992          0.295
        60     BMP_cell2             0.986            0.986            0.986          0.266
        60     BMR_cell1             0.870            0.861            0.876          0.325
        60     BMR_cell2             0.885            0.883            0.888          0.285
        60     SPM_cell1             0.749            0.747            0.753          0.099
        60     SPM_cell2             0.868            0.865            0.869          0.126
       300     BMP_cell1             0.993            0.993            0.994          0.483
       300     BMP_cell2             0.988            0.987            0.989          0.415
       300     BMR_cell1             0.827            0.826            0.829          0.587
       300     BMR_cell2             0.883            0.875            0.893          0.604
       300     SPM_cell1             0.782            0.779            0.785          0.182
       300     SPM_cell2             0.872            0.864            0.877          0.212
       600     BMP_cell1             0.995            0.994            0.995          0.745
       600     BMP_cell2             0.989            0.989            0.990          0.617
       600     BMR_cell1             0.793            0.778            0.812          0.899
       600     BMR_cell2             0.857            0.851            0.868          0.951
       600     SPM_cell1             0.831            0.826            0.836          0.311
       600     SPM_cell2             0.878            0.873            0.882          0.319
```

Mean over cells, per seed (mean / min / max over seeds):

```
           mean   min   max
horizon_s                  
60        0.892 0.892 0.892
300       0.891 0.891 0.891
600       0.891 0.890 0.891
```