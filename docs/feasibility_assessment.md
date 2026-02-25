# EEG Tracker: Feasibility Assessment

> A comprehensive, evidence-grounded assessment of using consumer-grade physiological
> sensors to distinguish genuine knowledge gaps from state-driven performance degradation
> in K-12 adaptive assessment.

**Date:** 2026-02-25
**Status:** Research Phase — Production deployment 3-5 years away

---

## Executive Summary

The core proposition of EEG Tracker — distinguishing genuine knowledge gaps from
state-driven performance degradation using consumer-grade physiological sensors — is
scientifically grounded but faces formidable engineering, equity, and psychometric
obstacles. Test anxiety accounts for 2-15% of score variance in K-12 assessments, a
meaningful source of construct-irrelevant variance that current adaptive testing cannot
address. Consumer EEG headbands can reliably detect cognitive workload (effect size
g = 0.68 for frontal theta) and event-related potentials (P300, N400), while wrist-worn
sensors provide valid arousal and stress signals via electrodermal activity and heart
rate variability.

However, no published framework integrates physiological signals into item response
theory models, classification accuracy drops 15-30 percentage points in cross-subject
deployment, dry electrode signal quality varies systematically by hair type creating
equity risks, and no EEG-in-education product has ever demonstrated improved learning
outcomes in peer-reviewed research. The system is partially buildable today for
formative research contexts, but production-scale K-12 deployment at acceptable accuracy,
equity, and cost remains 3-5 years away.

---

## 1. Frontal Theta as Primary Workload Biomarker

The Chikhi, Matton, and Blanchet (2022) meta-analysis in *Psychophysiology* — 45 effect
sizes from 24 studies involving 723 participants — establishes **frontal theta power
(4-8 Hz) as the strongest EEG index of cognitive workload** with g = 0.68
(CI [0.41, 0.95]). Beta power shows a medium effect (g = 0.50), while alpha
desynchronization is weaker and less consistent (g = -0.25).

**Design implication:** Theta should be the primary EEG feature, not the traditional
engagement index beta/(alpha+theta) proposed by Pope et al. (1995), which Halderman
et al. (2021, ETS Research Report) found inferior to high-gamma power for
assessment-specific engagement in GRE testing contexts.

### Age-Adjusted Thresholds Are Essential

Li et al. (2023, *Developmental Cognitive Neuroscience*, N = 5,207 children ages 5-14)
demonstrated that theta/beta ratio (TBR) shows a **linear decrease with age**, with
task-related TBR showing a quadratic trajectory. Adult-derived thresholds are invalid
for elementary students, whose naturally elevated theta power would produce misleading
workload estimates without age-normed calibration.

### Individual Differences

Research from QUASAR/Wearable Sensing found:
- ~50% of subjects share similar EEG feature patterns for workload classification
- ~25% share a different feature set
- ~25% require entirely individualized models
- Cross-subject accuracy: 60-85% vs. 80-98% within-subject
- Transfer learning can recover 15-30 percentage points of this gap
- **Brief per-student calibration (< 5 minutes) remains essential**

### Consumer EEG Validation

- Krigolson et al. (2017): Muse detects N200, P300, reward positivity ERPs
- 2024 study: Muse 2 validates N400 detection (N = 37, AF8, mean diff -1.13 uV)
- Williams et al. (2020): Emotiv EPOC Flex achieves ICC > 0.81 for ERP waveforms
- ERN is NOT measurable with standard consumer devices (requires FCz coverage)

---

## 2. Peripheral Signals: Valid but Challenging

### Electrodermal Activity (EDA)

- WESAD benchmark: 93% binary stress/non-stress, 80% three-class using wrist EDA
- Di Lascio et al. (2018): 81% recall for engaged vs. disengaged students
- **Limitation:** Van Lier et al. (2021, N = 112) found wrist-palm EDA correlations
  are only moderate (r_SCL = 0.31, r_ns.SCR = 0.42)
- Milstein and Gordon (2020): Empatica E4 "failed to produce reliable EDA data"
  during interactive states

### Heart Rate Variability (HRV)

- **RMSSD is the only metric reliably extractable from ultra-short windows**
  - r = 0.853-0.862 in 10-second windows (Munoz, N = 3,387)
  - r = 0.93+ in 30-second windows
- LF/HF ratio requires 300 seconds — impractical for adaptive assessment
- Higher RMSSD at semester beginning predicts lower test anxiety at semester end

### Motion Artifact

- Artifacts can be 10x larger than pulsatile signal
- Finger movements (writing, clicking) cause worst degradation (11.02 +/- 0.56 BPM error)
- 14-49% of PPG data corrupted by artifacts in ambulatory recordings
- **Mitigation:** Non-dominant hand placement, accelerometer quality gating,
  clean 1-minute segment extraction

---

## 3. Multimodal Fusion

Typical improvement: **3-13 percentage points** over best unimodal approach.

- Hosseini (2015): EEG alone 79% vs. EEG+EMG 92% (+13%) for stress detection
- PSFMMA (2024): 96.32% on cognitive state recognition using EEG+EDA+PPG
- **However:** Brouwer et al. (2014, N = 14) found combination produced only
  non-significant accuracy trends (86% to 89-91%)

**Late fusion preferred** for deployment — handles degraded/missing sensor data
more gracefully than early fusion.

**Temporal alignment challenge:** EEG (ms resolution), EDA (1-3s latency),
HRV (30+ second windows) require epoch-based analysis with overlapping windows
(typically 30s to 2 min).

---

## 4. IRT Integration Gap — The Research Frontier

**No published framework directly integrates physiological signals into formal IRT
models or CAT item selection algorithms.** This is both the primary research
opportunity and the primary scientific risk.

### Current K-12 Adaptive Assessment Models

| Platform | IRT Model | Item Selection |
|----------|-----------|----------------|
| NWEA MAP Growth | Rasch (1PL) | Maximum Fisher Information |
| i-Ready | Rasch (1PL) | MFI with content balancing |
| SBAC | 2PL + GPCM | Shadow testing |

### Proposed Mathematical Extension

Van der Linden's hierarchical framework (2007, *Psychometrika*) provides the most
natural template. A plausible extension modifies the 2PL model:

```
P(X=1|theta,psi) = 1 / (1 + exp(-a * (theta - b - gamma * psi)))
```

Where psi represents physiological state and gamma is a sensitivity parameter.
**This formulation has not been published or validated.**

### Supporting Evidence

- Gershon (1989): Item difficulty order, test anxiety, and ability all affect
  performance, violating IRT assumptions
- Theobald et al. (2022, N = 309): Intra-individual state anxiety fluctuations
  predict performance fluctuations in 40-day longitudinal data

---

## 5. Detectable State Effects

### Test Anxiety

- Robson et al. (2023, 76 studies, N = 53,617): r = -0.21 for math, r = -0.20 for literacy
- Putwain (2008): 7% of variance in GCSE scores; broader estimates 2-15%
- **EEG signature:** Elevated pre-task beta synchronization, enhanced anticipatory P300

### Math Anxiety

- Enhanced N200 amplitudes (180-250 ms) and high-beta synchronization (24-31 Hz)
- Activates pain networks (bilateral dorsoposterior insula) during anticipation
- **Domain-specific** — independent of sex, age, trait anxiety, IQ

### Cognitive Fatigue

- Progressive frontal theta increase (most consistent biomarker)
- Alpha migration from occipital to anterior regions
- Decreased posterior beta
- Effects emerge within 30-60 minute test sessions
- **ERP:** Prolonged P300 latency, decreased P300 amplitude

### Temporal Signatures Enable Differentiation

| State | Onset | Pattern | Physiological Signature |
|-------|-------|---------|------------------------|
| Test anxiety | Pre-task/early items | Peaks then habituates | High beta, low HRV, high EDA |
| Math anxiety | Domain-specific trigger | Item-type dependent | Enhanced N200, high-beta sync |
| Cognitive fatigue | Progressive (30-60 min) | Monotonic increase | Rising frontal theta |
| Cognitive overload | Item-specific | Rapid onset | Acute frontal theta spike |
| Knowledge gap | Consistent per domain | No temporal pattern | No characteristic physiology |

---

## 6. Hardware and Equity

### Recommended Devices

| Device | Price | Channels | Setup Time | Equity Rating |
|--------|-------|----------|------------|---------------|
| Muse 2 | $249 | 4 (AF7/AF8/TP9/TP10) | < 2 min | Best (forehead/behind-ear) |
| Emotiv EPOC X | $999 | 14 | 5-10 min | Moderate (saline pads in hair) |
| OpenBCI Cyton | $1,000-2,000 | 8-16 | 15+ min | Low (requires expertise) |

### Signal Quality in Classrooms

- Lab: 3.5% epoch rejection (SD = 6.25%)
- Classroom: up to **55% epoch rejection**
- **Aperiodic (1/f slope) measures are more noise-robust** than narrowband oscillatory
  measures or ERPs

### Equity Concerns

**Hair type:**
- Dry electrode impedance: 122 kOhm (hair) vs. 18.6 kOhm (hairless) — 6.5x difference
- Amplitude differences may be "misinterpreted as cognitive differences" (Lees et al., 2024)
- Only 5 of 81 EEG studies explicitly included Black participants

**Skin tone (PPG):**
- 95% limits of agreement: -33.69 to 32.54 BPM (dark skin) vs.
  -16.02 to 13.54 BPM (light skin)
- FDA draft guidance (January 2025) specifically addresses this bias

**Mitigation:** Forehead-only electrode placement (Muse) avoids hair interference.
Per-student calibration normalizes individual signal characteristics.

---

## 7. ML Architecture

### EEGNet for Edge Deployment

- ~2,500-3,200 parameters, 13 MMACs per inference
- 14.9 ms on GAP9 RISC-V processor (0.76 mJ, 15.6 KB memory)
- Raspberry Pi 4: 2.06 ms per 10-second segment at 35.4% CPU
- **GPU hardware is unnecessary** — runs on Chromebook-class hardware

### Classification Accuracy

| Task | Within-Subject | Cross-Subject | Gap |
|------|---------------|---------------|-----|
| Workload (STEW) | 92.37% | ~65-70% | ~25 pp |
| Motor Imagery (BCI IV-2a) | 82.52% | 58.64% | 24 pp |
| Emotion (DEAP) | 74.23% | ~55-60% | ~15-20 pp |

### Closing the Cross-Subject Gap

- DFF-Net: 93.37% cross-subject on SEED with domain adaptation + fine-tuning
- GCA: 78.76-98.20% across 5 datasets using only 1% labeled target data
- **Recommendation:** 2-5 minute per-student calibration + transfer learning

### System Latency Budget

- Epoch collection: 1-4 seconds (dominant)
- All processing stages: < 200 ms on edge hardware
- Cognitive state changes: 5-15 second timescales
- **1-2 second total response time is adequate**

---

## 8. Adaptive Assessment Integration

### Evidence for Adaptive Learning

- Wang et al. (2024, 45 studies): g = 0.70 for AI-enabled adaptive learning
- Students with ADHD: d = 0.842
- **85% rule** (Wilson et al., 2019, Nature Communications): optimal training
  error rate is ~15.87%

### Critical Tensions

- **Desirable difficulty** (Bjork, 1994-2020): Over-accommodation risks eliminating
  productive struggle
- **Expertise reversal** (Kalyuga et al., 2003): Support beneficial for novices
  becomes detrimental for experts
- **Score comparability:** Physiologically-driven item selection deviates from
  maximum Fisher information, increasing measurement error

### Recommended Two-Layer Architecture

1. **Formative phase:** Physiological data informs scaffolding and pacing
2. **Summative phase:** Item selection reverts to standard maximum-information algorithms

---

## 9. Regulatory Landscape

| Regulation | Status | Impact |
|-----------|--------|--------|
| California SB 1223 | Signed Sept 2024 | Neural data = sensitive personal info under CCPA |
| Colorado neural data amendment | April 2024 | Parallel to California |
| Chile constitutional neuroright | 2021 | World's first; court ordered Emotiv data erasure |
| COPPA amendments | Effective June 2025 | Biometric identifiers explicit; parental opt-in |
| FERPA | Standing | EEG data = education record = PII |
| Illinois BIPA | Standing | Applies to edtech vendors serving IL schools |
| UNESCO Recommendation | Nov 2025 | First global normative framework for neurotechnology |
| FDA General Wellness Policy | Jan 2026 | No diagnostic claims = wellness enforcement discretion |

---

## 10. Lessons from BrainCo Focus1

BrainCo's trajectory (founded 2015, $25M+ raised, ISTE 2017 "Most Innovative") reveals:

1. **Scientific skepticism:** Single-channel EEG cannot meaningfully measure "attention"
2. **Privacy backlash:** Both US (Long Island) and China pilots stalled
3. **No published evidence** of improved educational outcomes
4. **Market pivot** to prosthetic hands — effectively abandoned education

**Cost comparison:** EEG-based system would cost $60-300+/student vs. $6-35 for
existing adaptive platforms (NWEA MAP Growth, i-Ready, IXL, DreamBox).
Extraordinary evidence of improved outcomes is required to justify the premium.

---

## 11. Risk Matrix

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Cross-subject accuracy insufficient | High | Critical | Per-student calibration + transfer learning |
| Hair-type/skin-tone bias | High | Critical | Forehead-only electrodes; demographic validation |
| No measurable learning improvement | High | Critical | RCT before commercialization; formative only first |
| Privacy/regulatory violation | Medium | Critical | Legal review per jurisdiction; COPPA/BIPA day one |
| Classroom data loss rates too high | High | High | Aperiodic features; graceful fallback to behavioral CAT |
| Score comparability compromised | Medium | High | Two-layer architecture; physiology for scaffolding only |
| Teacher adoption failure | High | High | Minimal teacher burden; automated setup |
| Over-accommodation reducing learning | Medium | High | Target ~85% success rate; allow productive struggle |
| Device discomfort/distraction | Medium | Medium | Lightweight devices (< 50g); comfort testing |
| Cost prohibitive for K-12 | High | Medium | Muse-class device at scale; demonstrate ROI |

---

## 12. Recommended Technical Architecture

### Edge-First Processing

All physiological data processed at classroom edge. Only anonymized assessment
outcomes sent to cloud.

```
Student Tablet/Chromebook (BLE gateway)
    |
    v  MQTT (QoS 1, LWT)
Classroom Edge Device (RPi 5 / Intel NUC)
    |-- Lab Streaming Layer (multi-sensor sync)
    |-- BrainFlow (device-agnostic API)
    |-- TimescaleDB (time-series storage)
    |-- EEGNet classifier (< 15ms inference)
    |
    v  Anonymized outcomes only
Cloud (assessment platform)
```

### Bandwidth

- Per-student: ~10 KB/s (EEG 8.2 KB/s + wrist 2 KB/s)
- 30-student classroom: ~360 KB/s (~2.9 Mbps) — within school WiFi capacity
- Daily storage: ~6 GB raw, ~600 MB compressed (10:1)

### Graceful Degradation Tiers

1. Full multimodal (EEG + wrist)
2. EEG-only
3. Wrist-only
4. Intermittent data with temporal decay
5. Pure behavioral CAT fallback

### ML Pipeline

1. **Preprocessing** (< 50 ms): Band-pass 1-40 Hz, notch 60 Hz, threshold artifact
   rejection (> 100 uV), ASR
2. **Feature extraction** (< 10 ms): Welch PSD, age-adjusted band power, aperiodic
   1/f slope, RMSSD, SCL, ns.SCR frequency
3. **Classification** (< 15 ms): EEGNet pre-trained on multi-subject data, fine-tuned
   with 2-5 min calibration; late fusion with wrist features
4. **Decision layer** (< 10 ms): EMA smoothing (alpha = 0.3), confidence threshold
   (> 0.7 for adaptation, > 0.85 for difficulty changes), 60-second cooldown

---

## 13. Recommended Sensor Stack

| Context | EEG | Wrist | Cost/Student |
|---------|-----|-------|-------------|
| Research pilot | Emotiv EPOC X ($999) | EmbracePlus ($1,500-2,500) | ~$2,500 |
| Scale MVP | Muse S ($399) | Consumer smartwatch w/ PPG | ~$600 |
| At-scale target | Muse 2 ($249) | Basic PPG wristband | ~$300 |

---

## 14. Validation Study Design

**Title:** Multimodal Physiological Sensing for Distinguishing Knowledge Gaps from
State-Based Performance Degradation in K-12 Mathematics Assessment

**Design:** Within-subject crossover. N = 60 (ages 10-14), stratified by grade,
gender, race/ethnicity. Two conditions: standard CAT vs. physiologically-monitored
adaptive assessment. Counterbalanced order, 2-week washout.

**Sensors:** Emotiv EPOC X (14 ch) + EmbracePlus (EDA, PPG, temp, accel)

**Primary Outcomes:**
1. Classification accuracy for cognitive states (within- and cross-subject)
2. Correlation between detected state and IRT ability estimate residuals
3. Differential classifier accuracy across demographic groups

**Power:** N = 60 within-subject design provides 80% power to detect d = 0.37
at alpha = 0.05.

---

## 15. Honest Feasibility Timeline

| Timeframe | What's Achievable |
|-----------|-------------------|
| **Now (2026)** | Research prototype: multimodal data collection, per-student calibrated classification at 75-85%, researcher dashboards. Suitable for validation studies. |
| **2027-2028** | Pilot-ready formative system: physiological scaffolding/pacing in willing districts. Requires custom dataset, equity validation, published RCT. |
| **Fundamentally limited** | Physiological data modifying summative ability estimates. Psychometric threats, equity risks, and modest effect size (2-15% variance) vs. introduced measurement error make this conceptually problematic. |

**The critical path is not technology — it is evidence.** No EEG-in-education product
has demonstrated improved learning outcomes. The system's viability depends on producing
the first convincing, peer-reviewed evidence that physiological sensing during assessment
improves educational outcomes for diverse student populations without introducing new
forms of bias.
