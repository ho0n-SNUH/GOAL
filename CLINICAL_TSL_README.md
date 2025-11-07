# Clinical TSL Loss for Chest X-ray Analysis

이 문서는 **임상적 중요도를 고려한 TSL (Token-Segment Loss)** 구현에 대해 설명합니다.

## ⚠️ 중요한 주의사항

**현재 가중치는 초기 제안값이며, 실제 임상 연구나 전문가 합의를 거친 것이 아닙니다.**

- ❌ 의학 문헌의 체계적 고찰을 통한 것이 아님
- ❌ 방사선과 전문의의 검증을 거치지 않음
- ❌ 실제 환자 결과(outcome)와의 상관관계를 분석하지 않음
- ✅ 일반적인 임상 지식과 응급도/위험도를 기반으로 한 휴리스틱 값

**실제 연구나 임상 적용 시 반드시**:
1. 방사선과 전문의의 검토를 받으세요
2. 다양한 가중치 설정으로 ablation study를 수행하세요
3. 귀하의 데이터셋과 태스크에 맞게 조정하세요

자세한 내용은 아래 "가중치 검증 및 조정 방법" 섹션을 참조하세요.

---

## 📋 개요

기존 TSL Loss는 모든 세그먼트를 동일하게 취급했지만, **의료 영상 분석에서는 병변의 임상적 중요도가 다릅니다**. 이 개선된 버전은 다음을 고려합니다:

1. **병변 유형**: 기흉, 종괴, 결절 등 각 소견의 임상적 중요도
2. **심각도**: mild, moderate, severe, critical
3. **크기**: 병변의 상대적 크기
4. **해부학적 위치**: 폐의 특정 영역의 중요도

---

## 🔬 TSL Loss 수식

### 기존 TSL Loss
```
TSL Loss = loss_patch + loss_text

where:
  loss_patch = MSE(diag(sim_patch), 1)
  loss_text = MSE(diag(sim_text), 1)
```

### 임상적 TSL Loss (Clinical TSL Loss)
```
Clinical TSL Loss = loss_patch_weighted + loss_text_weighted

where:
  loss_patch_weighted = MSE(diag(sim_patch) * w_clinical, w_clinical)
  loss_text_weighted = MSE(diag(sim_text) * w_clinical, w_clinical)

  w_clinical = w_finding × w_severity × w_size × w_anatomical
```

---

## 🏥 임상적 중요도 가중치 (Clinical Importance Weights)

### 1. 병변 유형 가중치 (Finding Type Weights)

| Finding Type | Base Weight | 임상적 근거 |
|--------------|-------------|------------|
| **Tension Pneumothorax** | 4.0 | 응급 상황, 즉각적 처치 필요 |
| **Pneumothorax** | 3.0 | 긴급 평가 필요 |
| **Mass** | 2.5 | 악성 가능성, 추가 검사 필요 |
| **Large Pleural Effusion** | 2.5 | 호흡곤란 유발 가능 |
| **Nodule** | 2.0 | 악성 감별 필요 |
| **Pneumonia** | 2.0 | 치료 필요 |
| **Consolidation** | 2.0 | 감염/염증 가능성 |
| **Pleural Effusion** | 1.8 | 기저 질환 시사 |
| **Cardiomegaly** | 1.5 | 심부전 가능성 |
| **Edema** | 1.5 | 심부전/과다수액 |
| **Atelectasis** | 1.5 | 환기 장애 |
| **Infiltrate** | 1.3 | 염증 가능성 |
| **Opacity** | 1.2 | 추가 평가 필요 |
| **Granuloma** | 0.8 | 대개 양성 |
| **Calcification** | 0.7 | 대개 양성, 이전 감염 |
| **Normal** | 0.5 | 정상 소견 |

### 2. 심각도 가중치 (Severity Weights)

| Severity | Multiplier | 설명 |
|----------|-----------|------|
| **Critical** | 2.0× | 생명을 위협하는 상태 |
| **Severe** | 1.5× | 심각한 상태, 신속한 치료 필요 |
| **Moderate** | 1.0× | 중등도, 치료 필요 |
| **Mild** | 0.8× | 경증, 경과 관찰 가능 |

### 3. 크기 기반 가중치 (Size-Based Weights)

결절(Nodule) 및 종괴(Mass)의 경우:
- **Large** (>5% of image): 1.5×
- **Medium** (2-5% of image): 1.2×
- **Small** (<2% of image): 1.0×

기흉(Pneumothorax)의 경우:
- **Large** (>15% of image): 2.0×
- **Medium** (5-15% of image): 1.5×
- **Small** (<5% of image): 1.0×

### 4. 해부학적 영역 가중치 (Anatomical Region Weights)

흉부 X-ray의 해부학적 위치에 따른 가중치:

| Region | Weight | 임상적 의미 |
|--------|--------|-----------|
| **Apex (상부)** | 1.2× | 폐첨부 병변 (결핵, 종괴) |
| **Peripheral (주변부)** | 1.15× | 기흉 호발 부위 |
| **Central/Mediastinal (중심부)** | 1.1× | 심혈관/종격동 병변 |

---

## 📊 최종 가중치 계산 예시

### 예시 1: 대형 긴장성 기흉
```
Finding: tension_pneumothorax (base: 4.0)
Severity: critical (multiplier: 2.0)
Size: large pneumothorax (>15%, multiplier: 2.0)
Location: peripheral (multiplier: 1.15)

Final Weight = 4.0 × 2.0 × 2.0 × 1.15 = 18.4 → clipped to 4.0 (maximum)
```
→ **최고 중요도**: 생명을 위협하는 응급 상황

### 예시 2: 중등도 폐렴
```
Finding: pneumonia (base: 2.0)
Severity: moderate (multiplier: 1.0)
Size: N/A
Location: central (multiplier: 1.1)

Final Weight = 2.0 × 1.0 × 1.1 = 2.2
```
→ **높은 중요도**: 치료 필요

### 예시 3: 작은 석회화 결절
```
Finding: calcification (base: 0.7)
Severity: mild (multiplier: 0.8)
Size: small (<2%, multiplier: 1.0)
Location: N/A

Final Weight = 0.7 × 0.8 × 1.0 = 0.56
```
→ **낮은 중요도**: 대개 양성 소견

---

## 🚀 사용 방법

### 1. 데이터셋 준비

Chest ImaGenome 또는 다른 의료 영상 데이터셋을 다음 형식으로 준비:

```json
{
  "original_caption": "Frontal chest radiograph demonstrates...",
  "original_filename": "chest_images/patient_001.jpg",
  "segment": [
    {
      "caption": "Large right upper lobe mass...",
      "filename": "chest_images_segments/patient_001_mass.jpg",
      "similarity_score": 0.92,
      "bbox_coordinates": {
        "x1": 320, "y1": 180,
        "x2": 480, "y2": 340
      },
      "finding_type": "mass",        // 추가
      "severity": "severe",           // 추가 (optional)
      "clinical_importance": 2.8      // 추가 (optional, 자동 계산 가능)
    }
  ]
}
```

**필수 필드**:
- `finding_type`: 병변 유형 (예: "nodule", "pneumonia", "pneumothorax")
- `severity`: 심각도 (optional, "mild", "moderate", "severe", "critical")
- `clinical_importance`: 사전 계산된 가중치 (optional, 없으면 자동 계산)

### 2. 학습 실행

```bash
python goal_clinical.py \
  --dataset datasets/chest_imagenome_segment.json \
  --model openai/clip-vit-base-patch16 \
  --batch_size 16 \
  --epochs 10 \
  --image_size 224 \
  --new_max_token 248 \
  --use_clinical_weights \
  --output_dir finetune_out_clinical/chest_imagenome
```

### 3. 임상 가중치 비활성화 (기존 방식)

```bash
python goal_clinical.py \
  --dataset datasets/chest_imagenome_segment.json \
  --no-use_clinical_weights  # 기존 TSL Loss 사용
```

---

## 📈 WandB 로깅

학습 중 다음 메트릭이 로깅됩니다:

- `loss_patch` / `loss_text`: TSL Loss 구성 요소
- `avg_clinical_weight`: 배치별 평균 임상 가중치
- `max_clinical_weight`: 배치별 최대 임상 가중치
- `min_clinical_weight`: 배치별 최소 임상 가중치
- `patch_similarity` / `text_similarity`: 정렬 유사도

---

## 🔍 구현 세부사항

### 파일 구조

```
goal_clinical.py
├── Clinical Importance Functions
│   ├── get_clinical_importance_weight()  # 임상 가중치 계산
│   ├── get_anatomical_region_weight()    # 해부학적 가중치 계산
│   └── calculate_bbox_area()             # 바운딩 박스 면적 계산
│
├── ChestImaGenomeDataLoader              # 임상 메타데이터 포함 데이터로더
│
└── train_clinical()                      # 가중치 적용 학습 함수
```

### 가중치 적용 방식

```python
# 패치 레벨 정렬 손실에 가중치 적용
sim_patch = patch_pooled @ seg_image_embeds.t()
patch_diag = torch.diag(sim_patch)
weighted_patch_diag = patch_diag * clinical_weights
loss_patch = mse_loss(weighted_patch_diag, clinical_weights)

# 텍스트 레벨 정렬 손실에 가중치 적용
sim_text = text_pooled @ seg_text_embeds.t()
text_diag = torch.diag(sim_text)
weighted_text_diag = text_diag * clinical_weights
loss_text = mse_loss(weighted_text_diag, clinical_weights)
```

---

## 🎯 임상적 효과

### 1. 중요 병변에 집중
- 기흉, 종괴 등 **임상적으로 중요한 소견에 더 높은 학습 가중치**
- 석회화 결절 등 양성 소견에는 낮은 가중치

### 2. 진단 정확도 향상
- 의사가 우선적으로 확인하는 소견에 모델도 집중
- 긴급 상황(tension pneumothorax) 탐지 능력 향상

### 3. 임상 워크플로우 통합
- 의료진의 판단 과정과 일치하는 학습
- 해석 가능한 결과 제공

---

## 📝 비교: 기존 vs 임상 TSL Loss

| 항목 | 기존 TSL Loss | 임상 TSL Loss |
|-----|-------------|--------------|
| **가중치** | 모든 세그먼트 동일 | 임상 중요도에 따라 차등 |
| **병변 유형** | 고려 안 함 | 14가지 유형별 가중치 |
| **심각도** | 고려 안 함 | 4단계 심각도 반영 |
| **크기** | 고려 안 함 | 병변 크기 기반 조정 |
| **위치** | 고려 안 함 | 해부학적 위치 반영 |
| **적용 분야** | 일반 이미지 | 의료 영상 특화 |

---

## 🔬 가중치 검증 및 조정 방법

### ⚠️ 왜 검증이 필요한가?

현재 가중치는 다음과 같은 한계가 있습니다:

1. **주관적 설정**: 일반적인 의학 지식만으로 설정됨
2. **데이터 부재**: 실제 환자 결과와의 상관관계 미검증
3. **맥락 무시**: 기관, 환자군, 임상 세팅에 따라 중요도가 다를 수 있음
4. **스케일 임의**: 1.0 vs 2.0의 의미가 명확하지 않음

### 방법 1: 전문가 검토 (Expert Review)

**단계**:
1. 방사선과 전문의 2-3명에게 가중치 테이블 제시
2. 각 소견의 상대적 중요도 평가 요청 (1-5 스케일)
3. 평균 및 표준편차 계산
4. 합의가 낮은 항목은 재논의

**예시**:
```python
# 전문가 A, B, C의 평가
expert_ratings = {
    'tension_pneumothorax': [5, 5, 5],  # 평균 5.0, 합의 높음
    'nodule': [3, 4, 3],                # 평균 3.3, 합의 중간
    'opacity': [2, 3, 1],               # 평균 2.0, 합의 낮음 → 재논의 필요
}
```

### 방법 2: 임상 데이터 기반 (Outcome-Based)

**실제 환자 데이터 분석**:
```python
import pandas as pd

# 예시: 30일 이내 재입원율로 가중치 계산
clinical_outcomes = pd.DataFrame({
    'finding': ['tension_pneumothorax', 'pneumonia', 'calcification'],
    'readmission_rate': [0.15, 0.20, 0.02],
    'mortality_rate': [0.05, 0.03, 0.00],
    'icu_admission_rate': [0.30, 0.10, 0.01],
})

# Composite score 계산
clinical_outcomes['weight'] = (
    clinical_outcomes['readmission_rate'] * 2.0 +
    clinical_outcomes['mortality_rate'] * 5.0 +
    clinical_outcomes['icu_admission_rate'] * 3.0
)

# Normalize to 0.5-4.0 range
min_w, max_w = clinical_outcomes['weight'].min(), clinical_outcomes['weight'].max()
clinical_outcomes['normalized_weight'] = (
    0.5 + (clinical_outcomes['weight'] - min_w) / (max_w - min_w) * 3.5
)
```

### 방법 3: Chest ImaGenome Annotation 활용

Chest ImaGenome의 기존 severity annotation 활용:
```python
# Chest ImaGenome의 "definitely abnormal" 등의 레이블 활용
def get_weight_from_imagenome(finding_label, annotation_severity):
    """
    Args:
        finding_label: e.g., "pulmonary nodule"
        annotation_severity: "definitely abnormal", "probably abnormal", etc.
    """
    severity_map = {
        'definitely abnormal': 1.5,
        'probably abnormal': 1.2,
        'possibly abnormal': 0.9,
        'probably normal': 0.7,
    }

    base_weight = get_base_weight(finding_label)
    return base_weight * severity_map.get(annotation_severity, 1.0)
```

### 방법 4: Ablation Study

다양한 가중치 설정으로 실험:
```bash
# Experiment 1: Uniform weights (baseline)
python goal_clinical.py --weight_config uniform

# Experiment 2: Conservative weights (0.7-2.0)
python goal_clinical.py --weight_config conservative

# Experiment 3: Aggressive weights (0.3-5.0)
python goal_clinical.py --weight_config aggressive

# Experiment 4: Binary weights (critical vs non-critical)
python goal_clinical.py --weight_config binary

# Experiment 5: Current heuristic weights
python goal_clinical.py --weight_config default
```

**성능 평가**:
- 다운스트림 분류 정확도
- 중요 병변 recall (예: pneumothorax detection recall)
- False positive rate
- 전문가가 평가한 "alignment quality"

### 방법 5: 가이드라인 기반 조정

**Fleischner Society Guidelines (2017) - 결절 관리**:
```python
def get_nodule_weight_by_fleischner(diameter_mm, patient_risk):
    """
    Based on Fleischner Society 2017 recommendations
    """
    if patient_risk == 'high':
        if diameter_mm < 6:
            return 1.5  # 6-12개월 추적
        elif diameter_mm < 8:
            return 2.0  # 3-6개월 추적
        else:
            return 2.5  # CT/PET, biopsy 고려
    else:  # low risk
        if diameter_mm < 6:
            return 1.0  # 연간 추적
        elif diameter_mm < 8:
            return 1.5  # 6-12개월 추적
        else:
            return 2.2  # 3-6개월 추적
```

### 체크리스트

실제 사용 전 다음을 확인하세요:

- [ ] 방사선과 전문의 최소 1명 이상의 검토를 받았는가?
- [ ] 귀하의 데이터셋에 맞게 가중치를 조정했는가?
- [ ] Ablation study를 통해 최적 가중치 범위를 찾았는가?
- [ ] 중요 병변(critical findings)의 검출 성능이 향상되었는가?
- [ ] False positive가 과도하게 증가하지 않았는가?
- [ ] 학습 안정성에 문제가 없는가? (loss divergence 등)

---

## 🔧 커스터마이징

### 새로운 병변 유형 추가

`clinical_weights_config.py`의 `FINDING_WEIGHTS` 딕셔너리에 추가:

```python
FINDING_WEIGHTS = {
    # 기존 항목들...
    'your_new_finding': 1.8,  # 가중치 설정 (전문가 검토 후)
}
```

**가중치 설정 시 고려사항**:
1. 기존 소견들과의 상대적 중요도
2. 응급도 (즉각적 처치가 필요한가?)
3. 예후 영향 (장기적 건강에 미치는 영향)
4. 추가 검사 필요성

### 가중치 범위 조정

```python
# 최종 가중치 범위 변경
return max(0.5, min(final_weight, 4.0))  # 현재: 0.5 ~ 4.0
# → max(MIN, min(final_weight, MAX))로 변경 가능
```

---

## 📚 참고자료

### 가중치 설정을 위한 주요 문헌

1. **Fleischner Society Guidelines (2017)**
   - "Guidelines for Management of Incidental Pulmonary Nodules Detected on CT Images"
   - DOI: 10.1148/radiol.2017161659
   - **사용처**: 결절 크기별 가중치

2. **ACR Appropriateness Criteria**
   - Acute Respiratory Illness in Immunocompetent Patients
   - Routine Chest Radiography
   - **사용처**: 각 소견의 임상적 중요도 평가

3. **British Thoracic Society (2010)**
   - "Pleural Disease Guideline"
   - **사용처**: 기흉, 늑막삼출 크기 분류

4. **Chest ImaGenome Dataset (2021)**
   - "Chest ImaGenome Dataset for Clinical Reasoning"
   - DOI: 10.1038/s41597-021-00863-5
   - PhysioNet: https://physionet.org/content/chest-imagenome/
   - **사용처**: Scene graph annotations, severity levels

5. **RadFusion (2023)**
   - "Benchmarking Performance and Fairness for Multimodal Pulmonary Embolism Detection"
   - **관련성**: Clinical importance weighting in medical imaging

### 관련 연구
- GOAL: Global-local Object Alignment Learning
- Token-Segment Alignment for Vision-Language Models
- Clinical Importance Weighting in Medical Image Analysis

### 추가 읽을거리
- "Clinical Decision Support Systems: A Review" (2019)
- "Radiology Report Quality: A Review of the Literature" (2020)
- "Artificial Intelligence in Medical Imaging: Opportunities and Challenges" (2022)

---

## 🤝 기여

개선 제안이나 버그 리포트는 이슈로 등록해주세요.

---

## 📄 라이선스

원본 GOAL 코드의 라이선스를 따릅니다.
