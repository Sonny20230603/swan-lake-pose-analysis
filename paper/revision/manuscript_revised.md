---
title: "Measure-level analysis of ballet performance from ordinary video: a score-aligned markerless pose pipeline demonstrated on three performances of the Act II swan solo from *Swan Lake*"
---

**Authors:** [[TO COMPLETE: names, affiliations, ORCID, corresponding author e-mail]]

**Running head:** Score-aligned pose analysis of ballet

**Word count:** [[TO COMPLETE after final edit]]

# Abstract

Studies of how dancers respond to music usually rely on motion-capture laboratories or on fixed time windows that ignore musical structure. We describe and evaluate a pipeline that turns ordinary performance video into measure-level kinematic data. Each soundtrack is aligned to a score reference with chroma–onset dynamic time warping (DTW), body landmarks are estimated with MediaPipe Pose, and limb displacement, segment speed, projected joint angles and candidate step labels are aggregated within each musical measure. Because the measure, not the movement segment, is the unit of analysis, comparisons account for serial dependence with moving-block bootstrap intervals, autocorrelation-corrected correlation tests and linear mixed models with crossed measure effects. We demonstrate the pipeline on three recordings of the 50-measure Moderato assai from Act II, No. 13 of Tchaikovsky's *Swan Lake*: one classical staging (Bourmeister) and two performances of Matthew Bourne's choreography, one filmed professionally and one recorded by an audience member. Independent alignment routes agreed to within 0.05 s on average (maximum 0.25 s). Measure-by-measure displacement profiles agreed moderately between the two Bourne performances (r = .39, 95% CI [.08, .61]) and weakly between choreographies (r = .15 [−.24, .44]). All three performances moved more in the fortissimo coda than in the opening section (mixed-model ratio 2.07 [1.61, 2.67]). Once section-level tempo change was removed, local measure duration was not associated with movement in any performance (|r| ≤ .20). Recording conditions changed absolute displacement by a factor of 1.38 [1.13, 1.69] and mean projected left-elbow angle by 12–17° within the same choreography, and rule-based step labels were unstable across the two Bourne recordings. These results show what measure-level alignment can and cannot support. Profiles within a performance and contrasts between musical sections were robust. Absolute kinematic levels and automatic step labels need calibration and expert validation before they are compared across recordings.

**Keywords:** ballet; music–movement coupling; dynamic time warping; markerless pose estimation; score alignment; mixed-effects models; *Swan Lake*

# 1. Introduction

Classical ballet combines a codified movement vocabulary with considerable room for interpretation. The same passage of music can be staged by different choreographers, and the same choreography can be danced with different timing, amplitude and phrasing by different performers (Calvo-Merino et al., 2005; Christensen & Calvo-Merino, 2013; Bläsing et al., 2012). Whether and how movement follows the structure of the accompanying music is a long-standing question in the psychology of dance and music (Krumhansl & Schenck, 1997; Leman, 2007). Experimental work has shown that music-induced movement reflects metrical and timbral features of the music (Toiviainen et al., 2010; Burger et al., 2013), that dancers maintain and lose synchrony in characteristic ways when music is present or absent (Stevens et al., 2009), and that observers synchronise with dance movement at several metrical levels (Su, 2016). In classical ballet specifically, Talebi et al. (2023) showed that musical context affects the timing of heel movements relative to the beat in a solo variation, and Wakiyama et al. (2025) found that the kinematic event that coincides with the beat differs between ballet steps. Reviews of sensorimotor synchronisation summarise a large body of such findings (Repp & Su, 2013).

Most of this evidence comes from marker-based motion capture of a small number of dancers in a laboratory. Laboratory capture is accurate but expensive, and it removes the performance from its theatrical context: the stage, the orchestra, the conductor's tempo and the dancer's own interpretation in front of an audience. Archival and broadcast recordings preserve that context and exist in very large numbers, but they provide only two-dimensional video. Qualitative and notation-based approaches, such as Laban Movement Analysis (Groff, 1995), and computational descriptions of expressive movement qualities (Camurri et al., 2003) can characterise such material, yet they depend on interpretive coding and offer limited means of quantifying small differences in joint angle or travel speed.

Two technical developments make it possible to extract quantitative information from such recordings. First, markerless pose estimation now tracks body landmarks in ordinary video (Cao et al., 2021; Mathis et al., 2018; Bazarevsky et al., 2020; Lugaresi et al., 2019). Its accuracy has been evaluated mainly for gait and exercise, where two-dimensional estimates are useful but degrade with viewing angle, occlusion and image resolution (Colyer et al., 2018; Stenum et al., 2021; Needham et al., 2021; Wade et al., 2022; Washabaugh et al., 2022; Dill et al., 2023). Applications to dance have so far concentrated on movement generation and recognition (Li et al., 2021; Yan et al., 2018) and on interactive learning systems (Raheb et al., 2019; Trajkova, 2019; Chen, 2024). Second, music information retrieval provides robust tools to align two recordings of the same piece despite differences in tempo. DTW (Sakoe & Chiba, 1978) on chroma and onset features yields alignments with high temporal resolution (Ewert et al., 2009; Müller, 2021), and open implementations are available (Müller et al., 2021; McFee et al., 2015).

Combining the two allows movement to be indexed by its position in the score rather than by clock time. This matters for ballet, where tempo varies between performances and within a performance (Honing, 2001). Fixed time windows, such as successive 10-s intervals, or a grid based on constant tempo, can split a phrase that dancers count as one eight-count unit spanning four measures, and they cannot place two performances on a common timeline.

Score-indexed video data also raise statistical problems that are easy to overlook. Movement segments or video frames from one recording are not independent observations: neighbouring measures share choreography, tempo and tracking conditions, and many segments come from a single dancer. Treating them as independent samples inflates the evidence for differences between performances, a form of pseudoreplication (Hurlbert, 1984; Lazic, 2010). Time-ordered series are also autocorrelated, which biases correlation tests (Pyper & Peterman, 1998).

The present paper therefore has two aims. The first is methodological. We describe a pipeline that aligns performance video to a score at the level of the musical measure and derives kinematic summaries per measure, and we evaluate which of its outputs are reproducible across recordings. The second is demonstrative. We apply the pipeline to three recordings of the same 50-measure passage, the Act II swan solo from *Swan Lake*, staged by two choreographers and recorded under two very different conditions. The design lets us separate, at least descriptively, differences that follow the choreography from differences that follow the recording. We ask three questions:

1. **Alignment and reproducibility.** How precisely can measure boundaries be recovered from performance audio? Do two performances of the same choreography produce more similar measure-by-measure movement profiles than performances of different choreographies?
2. **Musical structure.** Does movement change with the score's sections and with local changes in measure duration once serial dependence is taken into account?
3. **Sensitivity to recording and labelling.** How strongly do recording conditions affect absolute kinematic measures, and how stable are automatically assigned step labels?

# 2. Materials and methods

## 2.1 Musical passage and score reference

The passage is No. 13 (*Scène*), section II, *Moderato assai*, from Act II of Tchaikovsky's *Swan Lake*, Op. 20, in E major and 6/8 metre (rehearsal numbers 19–20; full score pp. 283–287, [[TO COMPLETE: full bibliographic details of the score edition used, e.g. publisher and year of the "B.B. 59" edition]]). The passage comprises 50 measures in three sections defined by the score: section A, measures 1–34 (*Moderato assai*, *piano*); section B, measures 35–42 (*Molto più mosso*, *piano*); and section C, measures 43–50 (*Molto più mosso*, *fortissimo*). A 97.89-s orchestral recording by the London Symphony Orchestra, published with a scrolling full score ("Tchaikovsky – Swan Lake Ballet, Op. 20 (Sheet Music)", YouTube video Qlz8GXj6sn4, passage at 1:03:27–1:05:06), served as the reference timeline. Beat positions were annotated on this reference (100 beats, two per measure), which yielded reference onsets for all 50 measures. [[TO COMPLETE: conductor and original label of the LSO recording, uploader of the score video and access date]].

## 2.2 Performance recordings

Three recordings were analysed (Table 1). Performance 1 (P1) is the 1953 *Swan Lake* production of Vladimir Bourmeister, in which Act II follows Lev Ivanov's choreography, as performed by the Ballet of the Teatro alla Scala in 2004 with Svetlana Zakharova as Odette (TDK video release DVWW-BLSL). Performances 2 and 3 (P2, P3) use Matthew Bourne's 1995 choreography, in which the swan is danced by a man. P2 is the official multi-camera recording with Richard Winsor (Sadler's Wells, London, 2011). P3 is an audience recording of the same production with Max Westwell (New Wimbledon Theatre, 20 April 2019), filmed with a single hand-held camera from the auditorium. In all three recordings the music is the same No. 13-II; this was confirmed by partial DTW of each soundtrack against the complete Act II reference, which matched only the expected passage (alignment cost 0.026–0.030 versus a median of 0.15 elsewhere).

The three recordings were chosen to create a nested contrast. P2 and P3 share choreography and differ in dancer and recording conditions, whereas P1 differs from both in choreography, dancer and sex of the dancer. The design is a demonstration of the method, not a sample from a population of performances. Inference about dancers or choreographies in general is therefore not intended (Section 4.4).

**Table 1.** Recordings analysed.

| | P1 | P2 | P3 |
|---|---|---|---|
| Choreography | Bourmeister production (1953); Act II after Ivanov | Bourne (1995) | Bourne (1995) |
| Dancer | Svetlana Zakharova (Odette) | Richard Winsor (The Swan) | Max Westwell (The Swan) |
| Venue, year | Ballet of the Teatro alla Scala, Milan, 2004 | Sadler's Wells, London, 2011 | New Wimbledon Theatre, London, 20 April 2019 |
| Source | Performance released on video by TDK (DVWW-BLSL); analysed from YouTube upload 6LKyWPmtX7Y, 1:06:00–1:08:28 | Official film, dir. R. MacGibbon, released 2012 [[TO COMPLETE: if a YouTube upload was analysed, its URL and start time]] | Audience recording, YouTube J10I_w7u01I, from 20:04 [[TO COMPLETE: access date]] |
| Camera | [[TO COMPLETE: single/multi-camera, cuts]] | Broadcast, multi-camera with cuts | Single hand-held camera, whole stage; median torso ≈ 66 px |
| Resolution, frame rate | 1080p, 29.97 fps | [[TO COMPLETE]], 29.97 fps | 1080p, 29.97 fps |
| Clip duration | 148 s | 108 s (starts in m. 2) | [[TO COMPLETE]] |
| Music duration (mm. 1–50) | 132.07 s | 111.76 s (mm. 1–2 extrapolated) | [[TO COMPLETE]] |

## 2.3 Score alignment

Audio was extracted from each video and aligned to the reference with partial DTW on chroma and onset features (Ewert et al., 2009; Müller et al., 2021). Reference measure onsets were mapped through the warping path to each performance, which gave an onset and duration for every measure. The P2 clip begins midway through measure 2, so the onsets of measures 1–2 were extrapolated with a constant timing ratio (1.30 relative to the reference) fitted to the first 15 s of the warping path. P3 was aligned to P2 directly, and the P2 measure onsets were transferred to P3 through that path (linear fit to the first 12 s of the path: slope 0.984, r = .998).

Alignment was checked by a second, independent route. P2 was aligned directly to P1, without the reference, and the resulting P2 onsets were compared with those obtained through the reference for all 48 measures present in both clips (measures 3–50).

## 2.4 Pose estimation

MediaPipe Pose (BlazePose; Bazarevsky et al., 2020; Lugaresi et al., 2019) provided normalised image coordinates and a visibility score for 33 landmarks per frame. For P1 and P2, frames in which the dancer's torso (shoulder midpoint to hip midpoint) was shorter than 30 px were re-processed on an enlarged crop, and frames in which another performer overlapped the dancer were removed. For P3, in which the dancer is small and other dancers enter the frame, performers were first detected and tracked with a YOLO11m-pose model. The swan was identified by track identity up to 95 s and thereafter by torso colour and positional continuity, and MediaPipe Pose (heavy model) was applied to a crop around the selected person. Frames in which the selected bounding box overlapped another person by more than 10% were excluded. Left–right swaps between consecutive frames were corrected in all recordings by choosing the labelling that minimised joint displacement.

## 2.5 Kinematic measures

**Frame-level limb displacement.** For every pair of consecutive valid frames, the mean Euclidean displacement of the upper-limb landmarks (shoulders, elbows, wrists; MediaPipe indices 11–16) and lower-limb landmarks (hips, knees, ankles; 23–28) was divided by the frame interval and by torso length. This gives a scale-free speed in torso lengths per second (TL/s). Each frame pair was assigned to the measure containing its second frame. Measure means were computed when a measure contained at least 10 valid frame pairs.

**Movement segments.** The landmark series was segmented into movement units with a cycle-detection procedure based on changes in body-centre velocity (default parameters of the AnnChor software; [[TO COMPLETE: one-sentence description of the movementCycles algorithm and parameter meanings, or a citation/repository link]]). For each segment we computed duration, mean and peak body-centre speed (TL/s), and mean interior angles at the left and right elbows and knees in the image plane. Segments were assigned to the measure containing their temporal midpoint and averaged within that measure.

**Candidate step labels.** Each frame was compared with a reference bank of labelled exemplars for 11 step categories. The descriptor was the mean, standard deviation and mean absolute frame-to-frame change of 12 hip-centred, torso-scaled joint positions over a 15-frame window, compared with both the original and the mirrored sequence. The nearest exemplar was accepted when its distance was below 0.34. Each segment received the most frequent frame label. Segments were flagged as *uncertain* when a boundary could not be confirmed, when the winning label covered too small a share of frames, or when no label was accepted. Labels are referred to as *candidate* labels throughout because they have not been validated against expert annotation.

## 2.6 Statistical analysis

The musical measure was the unit of analysis. Movement segments and frames within a measure were averaged before any test, so that each performance contributed at most 50 observations per variable. Uncertain segments were excluded from segment-based measures.

**Serial dependence.** Neighbouring measures share choreography and tempo, and measure durations were strongly autocorrelated (lag-1 autocorrelation .67–.87). Confidence intervals for correlations, mean differences and ratios were therefore obtained with a moving-block bootstrap (Künsch, 1989), with a block length of four measures, one eight-count phrase, and 10,000 resamples. P values for Pearson correlations used the effective sample size of Pyper and Peterman (1998), computed from the first five autocorrelation lags of both series.

**Reproducibility of measure profiles.** Pearson correlations between the measure-by-measure displacement profiles of each pair of performances were computed over measures valid in both.

**Performance contrasts.** Log-transformed measure-level displacement was modelled with a linear mixed model with fixed effects of performance, limb (upper, lower), their interaction and musical section, and a random intercept for measure. The random intercept captures the fact that the same 50 measures appear in every performance, so measures are crossed with performances (Baayen et al., 2008). Coefficients are reported as ratios with 95% Wald intervals. Measure-level segment speed and joint angles were analysed in the same way on the original scale.

**Musical structure.** Within each performance, section effects were tested by ordinary least squares with heteroscedasticity- and autocorrelation-consistent (Newey–West) standard errors with four lags. Wald F tests are reported. The association between measure duration and movement was assessed in two ways. First, we correlated the raw series. Second, we correlated within-section deviations, in which section means were subtracted from both measure duration and movement. The second analysis separates responses to local rubato from the large, score-defined change in tempo between sections.

**Candidate labels.** Because the labels are unvalidated, their distributions are described rather than tested. Similarity between performances was summarised by the Jensen–Shannon distance (base 2; 0 = identical, 1 = disjoint). Its 95% interval was obtained by resampling four-measure phrases within each performance (2,000 resamples).

**Sensitivity analyses.** In P3, a second dancer crosses the swan between roughly 107 and 118 s (measures 39–46), so tracking may have switched to the wrong person. All P3 analyses were repeated without these measures.

Analyses were run in Python with SciPy (Virtanen et al., 2020) and statsmodels (Seabold & Perktold, 2010). The analysis script (`analysis_revision/reanalysis.py`) reproduces every number reported below from the measure and segment tables. [[TO COMPLETE: archive the code and derived (non-video) data on OSF/Zenodo and give the DOI here]].

# 3. Results

## 3.1 Alignment and data quality

The two alignment routes agreed closely. Across measures 3–50, P2 onsets obtained directly from P1 differed from those obtained through the reference by 0.05 s on average and by at most 0.25 s, well below the mean measure duration of 1.5–3.0 s. Mean measure durations show that all three performances followed the score's change of tempo (P1: 2.98, 1.97 and 1.87 s in sections A, B and C; P2: 2.55, 1.57 and 1.57 s; P3: 2.58, 1.46 and 1.48 s; Figure 1, upper panel).

Pose data were available for at least 10 frame pairs in all 50 measures of P1 and P3 but in only 39 measures of P2. The 11 missing P2 measures (1, 21, 35–37, 42–45, 47–48) coincide with camera cuts and close-ups and fall disproportionately in sections B and C. Of the movement segments that fell within the music, 23.1% were flagged as uncertain in P1 (27 of 117), 40.0% in P2 (44 of 110) and 42.6% in P3 (60 of 141).

![Figure 1. Measure duration (upper panel) and frame-level limb displacement (lower panel) for the three performances, indexed by score measure. Shading marks sections B and C. Gaps in P2 mark measures with fewer than 10 valid frame pairs.](../../analysis_revision/results/fig2_measure_profiles.png)

## 3.2 Reproducibility of measure-level profiles

Measure-by-measure displacement profiles were moderately correlated between the two performances of Bourne's choreography (r = .39, 95% CI [.08, .61], n = 39 measures, autocorrelation-adjusted p = .020). The correlation was similar for the upper limbs (r = .36 [.07, .56]) and the lower limbs (r = .36 [.01, .65]). Correlations across choreographies were weaker: P1 with P2, r = .15 [−.24, .44], p = .40; P1 with P3, r = .31 [−.17, .58], p = .040, with a bootstrap interval that includes zero. Without the P3 measures affected by the crossing dancer, the P2–P3 correlation was r = .35 [.06, .62] (p = .056). Thus the pipeline recovered a shared measure-level structure within one choreography, but the agreement was moderate, and the intervals for within- and between-choreography correlations overlap.

## 3.3 Differences in movement level between performances

Displacement was lowest in P1 (5.11 ± 2.46 TL/s, mean ± SD across measures), intermediate in P2 (9.11 ± 4.60) and highest in P3 (13.26 ± 8.93). In the mixed model (Table 2), lower-limb displacement in P2 was 1.56 times that of P1 (95% CI [1.28, 1.91]). The upper-limb difference was larger, with an interaction ratio of 1.45 [1.10, 1.92]. P3 exceeded P1 by a factor of 2.16 [1.79, 2.60]. Notably, P3 also exceeded P2, the same choreography, by a factor of 1.38 [1.13, 1.69] (p = .002; 1.33 [1.08, 1.64] without measures 39–46). Paired block-bootstrap ratios gave the same picture (P2/P1: upper 2.19 [1.80, 2.80], lower 1.58 [1.25, 2.02]; P3/P2: upper 1.18 [0.99, 1.36], lower 1.34 [1.02, 1.69]). Measure-level segment speed showed the same ordering (P1 4.80 ± 2.51, P2 8.07 ± 2.84, P3 10.12 ± 4.33 TL/s). P2 and P3 did not differ reliably on this measure (paired difference 95% CI [−2.56, 0.13] TL/s).

**Table 2.** Linear mixed model of log measure-level limb displacement (random intercept for measure; 278 observations from 50 measures).

| Term | Ratio | 95% CI | p |
|---|---|---|---|
| P2 vs P1 (lower limbs) | 1.56 | 1.28–1.91 | < .001 |
| P3 vs P1 (lower limbs) | 2.16 | 1.79–2.60 | < .001 |
| P3 vs P2 (lower limbs) | 1.38 | 1.13–1.69 | .002 |
| Upper vs lower limbs (P1) | 0.87 | 0.73–1.05 | .149 |
| Interaction P2 × upper limbs | 1.45 | 1.10–1.92 | .009 |
| Interaction P3 × upper limbs | 1.25 | 0.96–1.63 | .092 |
| Section B vs A | 1.25 | 0.98–1.61 | .076 |
| Section C vs A | 2.07 | 1.61–2.67 | < .001 |

*Note.* Variance of the measure intercept on the log scale = 0.061; residual variance = 0.222.

Projected joint angles (Table 3) showed a more extended left knee in P1 than in P2 (difference −8.6° [−14.6, −2.5], p = .006) and P3 (−5.9° [−11.7, −0.1], p = .047). The two Bourne performances did not differ (paired difference 95% CI [−8.7, 1.5]°). By contrast, the mean left-elbow angle differed by 12.4° between P2 and P3, and by 17.5° in the 23 measures with data in both (paired 95% CI [7.3, 26.4]°), despite the shared choreography. P3 also differed from P1 by −17.3° [−26.2, −8.5], whereas P2 did not (−4.1° [−13.5, 5.2]). Right-elbow and right-knee angles did not differ reliably.

**Table 3.** Measure-level segment speed and projected joint angles (mean ± SD across measures; number of measures in parentheses), with mixed-model differences from P1.

| Measure | P1 | P2 | P3 | P2 − P1 [95% CI] | P3 − P1 [95% CI] |
|---|---|---|---|---|---|
| Segment speed (TL/s) | 4.80 ± 2.51 (44) | 8.07 ± 2.84 (31) | 10.12 ± 4.33 (36) | 3.28 [1.76, 4.79] | 5.33 [3.88, 6.77] |
| Left elbow (°) | 154.7 ± 12.5 (44) | 149.5 ± 23.8 (30) | 137.1 ± 28.7 (36) | −4.1 [−13.5, 5.2] | −17.3 [−26.2, −8.5] |
| Right elbow (°) | 150.2 ± 16.9 (44) | 140.4 ± 28.0 (31) | 141.4 ± 24.9 (35) | −9.7 [−20.0, 0.5] | −8.5 [−18.5, 1.4] |
| Left knee (°) | 159.0 ± 15.1 (44) | 150.3 ± 12.0 (31) | 153.0 ± 12.2 (36) | −8.6 [−14.6, −2.5] | −5.9 [−11.7, −0.1] |
| Right knee (°) | 150.3 ± 23.4 (44) | 146.9 ± 14.4 (31) | 151.2 ± 12.3 (36) | −3.4 [−11.7, 4.9] | 1.0 [−7.0, 8.9] |

## 3.4 Musical sections and local tempo

All three performances moved more in the fortissimo coda (section C) than in the opening section (Figure 1, lower panel). Frame-level displacement in sections A, B and C averaged 4.53, 4.73 and 7.94 TL/s in P1 (Wald F = 9.23, p < .001), 8.58, 10.31 and 13.11 TL/s in P2 (F = 7.39, p = .002; only 4 and 3 valid measures in B and C) and 10.62, 13.04 and 24.73 TL/s in P3 (F = 7.40, p = .002). Across performances, section C displacement was about twice that of section A (Table 2). Section B, which shares the faster tempo of section C but is marked *piano*, differed less from section A (ratio 1.25 [0.98, 1.61]).

Raw correlations between measure duration and displacement were negative in all three performances: shorter measures, more movement (Table 4). Only the P3 correlation excluded zero (r = −.40 [−.62, −.05], adjusted p = .048, effective n = 25.5), and the adjustment for autocorrelation reduced its apparent strength considerably (unadjusted p = .004). When section means were removed from both series, the association disappeared in every performance (P1, r = .20 [−.03, .43]; P2, r = −.13 [−.40, .14]; P3, r = .00 [−.15, .18]). Segment speed behaved similarly (P1, r = −.16 [−.32, .11]; P2, r = .07 [−.09, .32]; P3, r = −.29 [−.60, .12]). In these data, the apparent coupling between tempo and movement therefore reflects the score-level change in tempo and dynamics between sections, not moment-to-moment responses to rubato.

**Table 4.** Correlation between measure duration and movement (Pearson r, 95% moving-block bootstrap CI, autocorrelation-adjusted p).

| | P1 | P2 | P3 |
|---|---|---|---|
| Frame-level displacement, raw | −.21 [−.35, .18], p = .25 | −.28 [−.56, .08], p = .08 | −.40 [−.62, −.05], p = .048 |
| Frame-level displacement, within section | .20 [−.03, .43], p = .16 | −.13 [−.40, .14], p = .49 | .00 [−.15, .18], p = .98 |
| Segment speed, raw | −.16 [−.32, .11], p = .31 | .07 [−.09, .32], p = .71 | −.29 [−.60, .12], p = .12 |
| Measures (frame / segment) | 50 / 44 | 39 / 31 | 50 / 36 |

## 3.5 Candidate step labels

The distributions of candidate labels among retained segments are shown in Figure 2. In P1 the most frequent labels were *tour en l'air* (24 of 90), *échappé* (19) and *couru* (pas de bourrée couru; 15). In P2 they were *cabriole derrière* (22 of 66), *échappé* (15) and *grand jeté* (14). In P3 they were *grand jeté* (18 of 81), *tour en l'air* (18) and *pirouette* (17). The label distributions of the two Bourne performances were more similar to each other (Jensen–Shannon distance 0.36 [0.27, 0.54]) than either was to P1 (P1–P2, 0.55 [0.44, 0.70]; P1–P3, 0.42 [0.33, 0.58]). However, the intervals overlap, and the labels show clear signs of misclassification. *Tour en l'air*, a male virtuoso jump that is not part of Odette's classical vocabulary, was the most frequent label in P1. It was assigned 18 times in P3 but only once in P2, although both dance the same choreography.

![Figure 2. Distribution of candidate step labels among retained movement segments. Labels were assigned by nearest-exemplar matching and have not been validated against expert annotation.](../../analysis_revision/results/fig3_candidate_labels.png)

# 4. Discussion

We set out to describe a pipeline that indexes ordinary performance video by musical measure, and to establish which of its outputs hold up when the same choreography is recorded twice. The three-recording design gave a direct, if limited, test. Measure-level profiles and section contrasts were reproducible. Absolute kinematic levels and automatic step labels were not.

## 4.1 What score alignment adds

Aligning each soundtrack to a common score reference located measure boundaries to within a few hundredths of a second on average, and two independent alignment routes agreed. This precision is sufficient for measure-level analysis, although not for beat- or event-level timing of the kind studied by Talebi et al. (2023) and Wakiyama et al. (2025). Indexing by measure has three practical advantages over fixed time windows. Movement is summarised over musically meaningful units, such as four-measure eight-count phrases. Recordings that differ in tempo, or that begin at different points, can be placed on one axis. Each measure can serve as a crossed random factor in statistical models, which absorbs choreographic and musical features that are shared across performances. The moderate correlation between the two Bourne profiles (r ≈ .35–.39) indicates that this common axis captures choreography-specific structure. The limited strength of the correlation, together with its sensitivity to excluding the eight measures with a crossing dancer, shows that measurement noise is still substantial.

## 4.2 Musical structure versus local timing

All three performances increased their movement in the fortissimo coda, and the section contrast was the most robust result in the study. By contrast, there was no evidence that dancers moved more in individually shorter measures once the section-level change in tempo was removed. Two features of the analysis matter here. First, measure duration is strongly autocorrelated, so a naive correlation test overstates the evidence: in P3 the adjusted p value was more than ten times the unadjusted one. Second, tempo and dynamics change together at the section boundaries. A raw correlation between measure duration and movement therefore confounds the score's large-scale structure with responses to local rubato. Separating the two is straightforward once movement is indexed by measure, and we recommend reporting both. The null within-section result does not show that dancers ignore rubato. Measure-level averages are too coarse to capture the beat-level adjustments described in laboratory studies (Repp & Su, 2013; Wakiyama et al., 2025). In theatre performance, the conductor may also follow the dancer, so tempo and movement influence each other.

## 4.3 Recording conditions and validity of derived measures

The most important practical finding concerns the two Bourne performances. With the choreography held constant, the audience recording yielded 1.3–1.4 times more limb displacement and a mean projected left-elbow angle 12–17° smaller than the professional recording. Several features of P3 plausibly contribute: the dancer occupies few pixels (median torso ≈ 66 px), the hand-held camera pans and zooms without compensation, motion blur is pronounced, and person tracking must be maintained through crowded scenes. Each of these adds landmark jitter, which inflates frame-to-frame displacement and distorts angle estimates, consistent with validation studies of two-dimensional pose estimation (Needham et al., 2021; Washabaugh et al., 2022). Because the P2–P3 difference is comparable in size to the P1–P2 difference, absolute displacement and angle levels should not be compared across recordings made under different conditions without calibration. The knee results are less affected (P2 and P3 did not differ), and the more extended left knee in P1 is consistent with the classical aesthetic of a long line. Even so, choreography, dancer, sex of the dancer, costume and camera are all confounded in that comparison.

The candidate step labels illustrate the gap between geometric similarity and expert identification of ballet steps. The labeller frequently assigned male virtuoso vocabulary to a female classical role, and it labelled the same choreography very differently in two recordings. Turning sequences such as chaînés, piqué turns or soutenus may resemble the exemplar for *tour en l'air* in the image plane. The labels are therefore suitable only as an index for browsing the video, not as data for inferential comparisons. A validation protocol should precede any such use. We propose that two independent raters with professional ballet training annotate step identity and onset on a common time base. Inter-rater agreement should be reported with Cohen's kappa (Cohen, 1960; Landis & Koch, 1977), and classifier precision and recall with confusion matrices against the consensus labels. Learned skeleton-based recognisers, such as ST-GCN (Yan et al., 2018), could then be trained and evaluated on the annotated material.

## 4.4 Limitations

**Sample and scope.** Three recordings of one passage cannot support inference about dancers, choreographies or the repertoire in general. The P1–P2/P3 contrast confounds choreography, dancer, sex, costume, staging and recording. The study demonstrates and stress-tests a method. Larger samples, ideally several dancers performing one choreographic version under comparable recording conditions, are required for substantive claims, and the mixed-model framework used here extends naturally to such data with random effects for dancer and measure.

**Two-dimensional projection.** Joint angles are interior angles in the camera's image plane. Rotations and diagonal travel foreshorten limbs and alter apparent angles. Multi-camera recording or monocular three-dimensional lifting (Pavllo et al., 2019) could reduce this error.

**Tracking loss and missing measures.** P2 lacks 11 measures, concentrated in sections B and C, because of camera cuts. Section estimates for P2 rest on 4 and 3 measures, and missingness is not random with respect to the music. Between 23% and 43% of segments were flagged as uncertain. Fast turns and jumps are most likely to be lost, which may bias peak values downward. Higher frame rates and temporal smoothing of landmark trajectories, for example with Kalman filtering (Kalman, 1960), could improve coverage.

**Heterogeneous pose pipelines.** Person selection differed between P1/P2 (crop-based re-detection) and P3 (detector-based tracking). Part of the P2–P3 difference may therefore reflect processing rather than recording conditions. Re-processing all recordings with one pipeline is planned.

**Alignment.** Boundary uncertainty of about ±0.3 s remains around rubato and reverberation, and measures 1–2 of P2 were extrapolated. P3 measure onsets were derived through P2, so errors in P2 propagate to P3.

## 4.5 Recommendations for score-aligned video studies of dance

1. Use the musical measure, or another score unit, as the unit of analysis, and average frames and segments within it before testing.
2. Model performances and measures as crossed factors, and use block-resampling or autocorrelation-corrected tests for time-ordered measures.
3. Separate section-level tempo changes from local timing before interpreting associations between tempo and movement.
4. Include at least one replicate recording of the same choreography to estimate how much of a difference is due to recording conditions, and report pixel size, camera movement and tracking loss.
5. Treat automatically assigned step labels as unvalidated until they have been compared with expert annotation.

# 5. Conclusion

Score alignment and markerless pose estimation can turn ordinary performance video into measure-indexed kinematic data. In three recordings of the Act II swan solo, this approach recovered a shared measure-level movement profile within one choreography and a robust increase in movement in the fortissimo coda. Once section-level tempo change and serial dependence were taken into account, it found no evidence of moment-to-moment coupling to local tempo. The same data show that recording conditions can shift absolute kinematic levels as much as a change of choreography does, and that rule-based step labels are not yet trustworthy. Measure-level profiles and within-recording contrasts are the outputs we currently consider reliable. Cross-recording comparisons of absolute levels and automatic step identification require calibration and expert validation.

# Declarations

**Ethics.** The study analysed publicly available recordings of professional stage performances; no new data were collected from human participants. [[TO COMPLETE: institutional statement on whether ethics review was required, and on the copyright/fair-use basis for analysing the recordings, in particular the audience recording.]]

**Data and code availability.** Measure- and segment-level tables, analysis scripts and figure code are available at [[TO COMPLETE: OSF/Zenodo DOI]]. Video recordings are not redistributed for copyright reasons. Their sources, with start times, are listed in Table 1 and under Audiovisual sources. Anyone who obtains the recordings from these sources can re-run the pipeline, and the released landmark coordinates and measure tables reproduce every statistic without the videos.

**Funding.** [[TO COMPLETE]]

**Competing interests.** [[TO COMPLETE]]

**Author contributions (CRediT).** [[TO COMPLETE]]

**Use of AI tools.** [[TO COMPLETE: describe any use of AI assistance in analysis or writing, as required by the target journal.]]

# References

Baayen, R. H., Davidson, D. J., & Bates, D. M. (2008). Mixed-effects modeling with crossed random effects for subjects and items. *Journal of Memory and Language, 59*(4), 390–412. https://doi.org/10.1016/j.jml.2007.12.005

Bazarevsky, V., Grishchenko, I., Raveendran, K., Zhu, T., Zhang, F., & Grundmann, M. (2020). BlazePose: On-device real-time body pose tracking. *arXiv*, 2006.10204. https://arxiv.org/abs/2006.10204

Bläsing, B., Calvo-Merino, B., Cross, E. S., Jola, C., Honisch, J., & Stevens, C. J. (2012). Neurocognitive control in dance perception and performance. *Acta Psychologica, 139*(2), 300–308. https://doi.org/10.1016/j.actpsy.2011.12.005

Burger, B., Thompson, M. R., Luck, G., Saarikallio, S., & Toiviainen, P. (2013). Influences of rhythm- and timbre-related musical features on characteristics of music-induced movement. *Frontiers in Psychology, 4*, 183. https://doi.org/10.3389/fpsyg.2013.00183

Calvo-Merino, B., Glaser, D. E., Grèzes, J., Passingham, R. E., & Haggard, P. (2005). Action observation and acquired motor skills: An fMRI study with expert dancers. *Cerebral Cortex, 15*(8), 1243–1249. https://doi.org/10.1093/cercor/bhi007

Camurri, A., Lagerlöf, I., & Volpe, G. (2003). Recognizing emotion from dance movement: Comparison of spectator recognition and automated techniques. *International Journal of Human-Computer Studies, 59*(1–2), 213–225. https://doi.org/10.1016/S1071-5819(03)00050-8

Cao, Z., Hidalgo, G., Simon, T., Wei, S.-E., & Sheikh, Y. (2021). OpenPose: Realtime multi-person 2D pose estimation using part affinity fields. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 43*(1), 172–186. https://doi.org/10.1109/TPAMI.2019.2929257

Chen, J. (2024). The application of pose estimation algorithm in ballet movement analysis. In *Second International Conference on Physics, Photonics, and Optical Engineering (ICPPOE 2023)*. https://doi.org/10.1117/12.3026811

Christensen, J. F., & Calvo-Merino, B. (2013). Dance as a subject for empirical aesthetics. *Psychology of Aesthetics, Creativity, and the Arts, 7*(1), 76–88. https://doi.org/10.1037/a0031827

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Colyer, S. L., Evans, M., Cosker, D. P., & Salo, A. I. T. (2018). A review of the evolution of vision-based motion analysis and the integration of advanced computer vision methods towards developing a markerless system. *Sports Medicine – Open, 4*, 24. https://doi.org/10.1186/s40798-018-0139-y

Dill, S., Rösch, A., Rohr, M., Güney, G., De Witte, L., Schwartz, E., & Hoog Antink, C. (2023). Accuracy evaluation of 3D pose estimation with MediaPipe Pose for physical exercises. *Current Directions in Biomedical Engineering, 9*(1), 563–566. https://doi.org/10.1515/cdbme-2023-1141

Ewert, S., Müller, M., & Grosche, P. (2009). High resolution audio synchronization using chroma onset features. In *Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)* (pp. 1869–1872). https://doi.org/10.1109/ICASSP.2009.4959972

Groff, E. (1995). Laban Movement Analysis: Charting the ineffable domain of human movement. *Journal of Physical Education, Recreation & Dance, 66*(2), 27–30. https://doi.org/10.1080/07303084.1995.10607038

Honing, H. (2001). From time to time: The representation of timing and tempo. *Computer Music Journal, 25*(3), 50–61. https://doi.org/10.1162/014892601753189538

Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. *Ecological Monographs, 54*(2), 187–211. https://doi.org/10.2307/1942661

Kalman, R. E. (1960). A new approach to linear filtering and prediction problems. *Journal of Basic Engineering, 82*(1), 35–45. https://doi.org/10.1115/1.3662552

Krumhansl, C. L., & Schenck, D. L. (1997). Can dance reflect the structural and expressive qualities of music? A perceptual experiment on Balanchine's choreography of Mozart's Divertimento No. 15. *Musicae Scientiae, 1*(1), 63–85. https://doi.org/10.1177/102986499700100105

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics, 17*(3), 1217–1241. https://doi.org/10.1214/aos/1176347265

Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310

Lazic, S. E. (2010). The problem of pseudoreplication in neuroscientific studies: Is it affecting your analysis? *BMC Neuroscience, 11*, 5. https://doi.org/10.1186/1471-2202-11-5

Leman, M. (2007). *Embodied music cognition and mediation technology*. MIT Press. https://doi.org/10.7551/mitpress/7476.001.0001

Li, R., Yang, S., Ross, D. A., & Kanazawa, A. (2021). AI Choreographer: Music conditioned 3D dance generation with AIST++. In *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)* (pp. 13381–13392). https://doi.org/10.1109/ICCV48922.2021.01315

Lugaresi, C., Tang, J., Nash, H., McClanahan, C., Uboweja, E., Hays, M., Zhang, F., Chang, C.-L., Yong, M. G., Lee, J., Chang, W.-T., Hua, W., Georg, M., & Grundmann, M. (2019). MediaPipe: A framework for building perception pipelines. *arXiv*, 1906.08172. https://arxiv.org/abs/1906.08172

Mathis, A., Mamidanna, P., Cury, K. M., Abe, T., Murthy, V. N., Mathis, M. W., & Bethge, M. (2018). DeepLabCut: Markerless pose estimation of user-defined body parts with deep learning. *Nature Neuroscience, 21*(9), 1281–1289. https://doi.org/10.1038/s41593-018-0209-y

McFee, B., Raffel, C., Liang, D., Ellis, D. P. W., McVicar, M., Battenberg, E., & Nieto, O. (2015). librosa: Audio and music signal analysis in Python. In *Proceedings of the 14th Python in Science Conference* (pp. 18–24). https://doi.org/10.25080/Majora-7b98e3ed-003

Müller, M. (2021). *Fundamentals of music processing: Using Python and Jupyter notebooks* (2nd ed.). Springer. https://doi.org/10.1007/978-3-030-69808-9

Müller, M., Özer, Y., Krause, M., Prätzlich, T., & Driedger, J. (2021). Sync Toolbox: A Python package for efficient, robust, and accurate music synchronization. *Journal of Open Source Software, 6*(64), 3434. https://doi.org/10.21105/joss.03434

Needham, L., Evans, M., Cosker, D. P., Wade, L., McGuigan, P. M., Bilzon, J. L., & Colyer, S. L. (2021). The accuracy of several pose estimation methods for 3D joint centre localisation. *Scientific Reports, 11*, 20673. https://doi.org/10.1038/s41598-021-00212-x

Pavllo, D., Feichtenhofer, C., Grangier, D., & Auli, M. (2019). 3D human pose estimation in video with temporal convolutions and semi-supervised training. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 7745–7754). https://doi.org/10.1109/CVPR.2019.00794

Pyper, B. J., & Peterman, R. M. (1998). Comparison of methods to account for autocorrelation in correlation analyses of fish data. *Canadian Journal of Fisheries and Aquatic Sciences, 55*(9), 2127–2140. https://doi.org/10.1139/f98-104

Raheb, K. E., Stergiou, M., Katifori, A., & Ioannidis, Y. (2019). Dance interactive learning systems: A study on interaction workflow and teaching approaches. *ACM Computing Surveys, 52*(3), 1–37. https://doi.org/10.1145/3323335

Repp, B. H., & Su, Y.-H. (2013). Sensorimotor synchronization: A review of recent research (2006–2012). *Psychonomic Bulletin & Review, 20*(3), 403–452. https://doi.org/10.3758/s13423-012-0371-2

Sakoe, H., & Chiba, S. (1978). Dynamic programming algorithm optimization for spoken word recognition. *IEEE Transactions on Acoustics, Speech, and Signal Processing, 26*(1), 43–49. https://doi.org/10.1109/TASSP.1978.1163055

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011

Stenum, J., Rossi, C., & Roemmich, R. T. (2021). Two-dimensional video-based analysis of human gait using pose estimation. *PLOS Computational Biology, 17*(4), e1008935. https://doi.org/10.1371/journal.pcbi.1008935

Stevens, C. J., Schubert, E., Wang, S., Kroos, C., & Halovic, S. (2009). Moving with and without music: Scaling and lapsing in time in the performance of contemporary dance. *Music Perception, 26*(5), 451–464. https://doi.org/10.1525/mp.2009.26.5.451

Su, Y.-H. (2016). Sensorimotor synchronization with different metrical levels of point-light dance movements. *Frontiers in Human Neuroscience, 10*, 186. https://doi.org/10.3389/fnhum.2016.00186

Talebi, M., Campo, A., Aarts, N., & Leman, M. (2023). Influence of musical context on sensorimotor synchronization in classical ballet solo dance. *PLOS ONE, 18*(4), e0284387. https://doi.org/10.1371/journal.pone.0284387

Toiviainen, P., Luck, G., & Thompson, M. R. (2010). Embodied meter: Hierarchical eigenmodes in music-induced movement. *Music Perception, 28*(1), 59–70. https://doi.org/10.1525/mp.2010.28.1.59

Trajkova, M. (2019). Towards AI-enhanced ballet learning. In *Proceedings of the 6th International Conference on Movement and Computing (MOCO '19)* (pp. 1–5). https://doi.org/10.1145/3347122.3371380

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., … SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2

Wade, L., Needham, L., McGuigan, P., & Bilzon, J. (2022). Applications and limitations of current markerless motion capture methods for clinical gait biomechanics. *PeerJ, 10*, e12995. https://doi.org/10.7717/peerj.12995

Wakiyama, T., Tsubaki, Y., Kuno-Mizumura, M., & Sakaguchi, Y. (2025). Temporal relationship between dancer's body movements and music beats in classical ballet. *Scientific Reports, 15*, 29976. https://doi.org/10.1038/s41598-025-15571-y

Washabaugh, E. P., Shanmugam, T. A., Ranganathan, R., & Krishnan, C. (2022). Comparing the accuracy of open-source pose estimation methods for measuring gait kinematics. *Gait & Posture, 97*, 188–195. https://doi.org/10.1016/j.gaitpost.2022.08.008

Yan, S., Xiong, Y., & Lin, D. (2018). Spatial temporal graph convolutional networks for skeleton-based action recognition. *Proceedings of the AAAI Conference on Artificial Intelligence, 32*(1). https://doi.org/10.1609/aaai.v32i1.12328

## Audiovisual sources

Bourne, M. (Choreographer), & MacGibbon, R. (Director). (2012). *Matthew Bourne's Swan Lake* [Film; recorded at Sadler's Wells, London, 2011; The Swan: R. Winsor]. New Adventures. [[TO COMPLETE: distributor/catalogue number of the copy used, or YouTube URL and start time]]

Mága, I. (Uploader). (2019). *Matthew Bourne's Swan Lake Act II – Liam Mower & Max Westwell* [Audience video recording, New Wimbledon Theatre, 20 April 2019]. YouTube. https://www.youtube.com/watch?v=J10I_w7u01I&t=1204s (passage from 20:04) [[TO COMPLETE: upload year and access date]]

Teatro alla Scala. (2004). *Swan Lake* [Video recording; choreography V. Bourmeister after M. Petipa and L. Ivanov; S. Zakharova, R. Bolle; Orchestra del Teatro alla Scala, cond. J. Tuggle]. TDK, DVWW-BLSL. Copy analysed: ballet5sponch (Uploader). *Swan Lake Ballet* [Video]. YouTube. https://www.youtube.com/watch?v=6LKyWPmtX7Y&t=3960s (passage 1:06:00–1:08:28) [[TO COMPLETE: access date]]

Tchaikovsky, P. I. (n.d.). *Swan Lake Ballet, Op. 20 (Sheet Music)* [Score video with recording by the London Symphony Orchestra]. YouTube. https://www.youtube.com/watch?v=Qlz8GXj6sn4 (No. 13-II at 1:03:27) [[TO COMPLETE: uploader and access date]]
