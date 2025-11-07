# Clinical Weight Configuration
# 이 파일의 가중치는 초기 제안값이며, 실제 사용 전 전문가 검토가 필요합니다.

"""
가중치 설정 가이드:

1. 현재 값은 일반적인 임상 지식을 기반으로 한 초기 제안값입니다.
2. 실제 사용 전 방사선과 전문의의 검토가 필요합니다.
3. Chest ImaGenome의 annotation severity를 참고하여 조정할 수 있습니다.
4. 다양한 가중치 설정으로 ablation study를 수행하는 것을 권장합니다.

참고 자료:
- Fleischner Society Guidelines (2017): 폐 결절 관리
- ACR Appropriateness Criteria: 흉부 영상 소견 평가
- British Thoracic Society: 기흉 관리 가이드라인
"""

# ============================================================================
# Finding Type Weights (Base Weights)
# ============================================================================

FINDING_WEIGHTS = {
    # === CRITICAL FINDINGS (즉각적 처치 필요) ===
    # 근거: 생명을 위협하는 응급 상황
    'tension_pneumothorax': 4.0,  # 즉각 needle decompression 필요

    # === URGENT FINDINGS (신속한 평가/처치 필요) ===
    # 근거: 중대한 건강 위험, 24-48시간 내 처치
    'pneumothorax': 3.0,           # 크기에 따라 chest tube 필요
    'large_pleural_effusion': 2.5, # 호흡곤란 유발, thoracentesis 고려
    'massive_hemothorax': 3.5,     # 응급 처치 필요

    # === IMPORTANT FINDINGS (추가 검사/치료 필요) ===
    # 근거: 악성 가능성, 적극적 관리 필요
    'mass': 2.5,                   # 폐암 가능성, CT + biopsy
    'nodule': 2.0,                 # Fleischner 가이드라인 따라 추적

    # 근거: 감염, 항생제 치료 필요
    'pneumonia': 2.0,              # 항생제, 입원 고려
    'consolidation': 2.0,          # 감염/염증 가능성
    'lung_abscess': 2.5,           # 장기 항생제, drainage 필요

    # 근거: 심혈관 문제 시사
    'cardiomegaly': 1.5,           # 심부전 평가 필요
    'pulmonary_edema': 1.8,        # 급성 심부전 가능성
    'pleural_effusion': 1.8,       # 기저 원인 평가

    # === MODERATE FINDINGS (경과 관찰/추적) ===
    # 근거: 임상적 의미 있으나 긴급하지 않음
    'atelectasis': 1.5,            # 환기 장애, 경과 관찰
    'infiltrate': 1.3,             # 감염 초기 가능성
    'opacity': 1.2,                # 비특이적, 추가 평가
    'fibrosis': 1.2,               # 만성 변화, 추적

    # === MINOR FINDINGS (대부분 양성) ===
    # 근거: 임상적 중요도 낮음
    'granuloma': 0.8,              # 대개 이전 감염 흔적
    'calcification': 0.7,          # 양성, 추가 조치 불필요
    'scar': 0.7,                   # 이전 병변의 치유

    # === NORMAL/INCIDENTAL ===
    'normal': 0.5,                 # 정상 소견
    'artifact': 0.3,               # 인공물, 임상적 의미 없음

    # === DEFAULT ===
    'unknown': 1.0,                # 분류 불가능한 경우
}


# ============================================================================
# Severity Multipliers
# ============================================================================

SEVERITY_MULTIPLIERS = {
    # 근거: 임상적 긴급도와 예후
    'critical': 2.0,   # 생명 위협, 즉각 처치
    'severe': 1.5,     # 심각한 상태, 신속한 치료
    'moderate': 1.0,   # 중등도, 치료 필요
    'mild': 0.8,       # 경증, 경과 관찰 가능
    'minimal': 0.6,    # 미미한 수준
}


# ============================================================================
# Size-Based Adjustments (병변 유형별)
# ============================================================================

# Fleischner Society Guidelines (2017) 기반 결절 크기 분류
NODULE_SIZE_THRESHOLDS = {
    'small': 0.02,     # <2% of image, <6mm: 저위험
    'medium': 0.05,    # 2-5%, 6-8mm: 중간위험
    'large': 0.10,     # >5%, >8mm: 고위험
}

NODULE_SIZE_MULTIPLIERS = {
    'small': 1.0,      # 연간 추적
    'medium': 1.3,     # 6-12개월 추적
    'large': 1.6,      # 3-6개월 추적, PET/biopsy 고려
}

# 기흉 크기 분류
PNEUMOTHORAX_SIZE_THRESHOLDS = {
    'small': 0.05,     # <5%: 경과 관찰 가능
    'moderate': 0.15,  # 5-15%: chest tube 고려
    'large': 0.30,     # >15%: chest tube 필요
}

PNEUMOTHORAX_SIZE_MULTIPLIERS = {
    'small': 1.0,      # 외래 추적 가능
    'moderate': 1.5,   # 입원, chest tube 고려
    'large': 2.0,      # chest tube 필요
}


# ============================================================================
# Anatomical Region Weights
# ============================================================================

# 흉부 X-ray 해부학적 영역별 가중치
# 근거: 특정 위치의 병변이 특정 질환을 더 잘 시사함

ANATOMICAL_REGIONS = {
    'apex': {
        'y_range': (0.0, 0.3),     # 상부 1/3
        'weight': 1.2,              # 폐첨부 병변 (TB, Pancoast tumor)
        'rationale': 'Apical lesions (TB, apical lung cancer)'
    },
    'peripheral': {
        'x_range': [(0.0, 0.2), (0.8, 1.0)],  # 좌우 외곽
        'weight': 1.15,             # 기흉 호발 부위
        'rationale': 'Common site for pneumothorax'
    },
    'central': {
        'x_range': (0.35, 0.65),
        'y_range': (0.3, 0.7),      # 중심부
        'weight': 1.1,              # 종격동/심장 병변
        'rationale': 'Cardiac, vascular, mediastinal findings'
    },
    'costophrenic_angle': {
        'y_range': (0.8, 1.0),      # 하부
        'weight': 1.15,             # 늑막삼출 호발
        'rationale': 'Common site for pleural effusion'
    },
}


# ============================================================================
# Weight Validation Ranges
# ============================================================================

# 최종 가중치의 최소/최대값
WEIGHT_MIN = 0.5   # 너무 낮으면 학습이 무시됨
WEIGHT_MAX = 4.0   # 너무 높으면 학습 불안정

# 경고 임계값
WEIGHT_WARNING_HIGH = 3.5  # 이 이상이면 경고 로그
WEIGHT_WARNING_LOW = 0.6   # 이 이하이면 경고 로그


# ============================================================================
# Experimental Configurations (Ablation Study용)
# ============================================================================

WEIGHT_CONFIGS = {
    'uniform': {
        'description': 'All weights = 1.0 (baseline, no clinical weighting)',
        'all_weights': 1.0,
    },
    'conservative': {
        'description': 'Conservative weighting (0.7-2.0 range)',
        'scale_factor': 0.5,  # 모든 가중치를 0.5배로 스케일링
        'range': (0.7, 2.0),
    },
    'aggressive': {
        'description': 'Aggressive weighting (0.3-5.0 range)',
        'scale_factor': 1.5,
        'range': (0.3, 5.0),
    },
    'binary': {
        'description': 'Binary weighting (critical vs non-critical)',
        'critical_weight': 2.0,
        'non_critical_weight': 1.0,
        'critical_findings': ['tension_pneumothorax', 'pneumothorax', 'mass'],
    },
    'expert_based': {
        'description': 'To be filled with expert survey results',
        'weights': None,  # 전문가 설문 결과로 채울 것
    },
}


# ============================================================================
# Chest ImaGenome Specific Settings
# ============================================================================

# Chest ImaGenome의 annotation severity 매핑
# "definitely abnormal", "probably abnormal", "possibly abnormal" 레이블 활용
CHEST_IMAGENOME_SEVERITY_MAP = {
    'definitely abnormal': 1.5,   # 확실한 이상 소견
    'probably abnormal': 1.2,     # 이상 가능성 높음
    'possibly abnormal': 0.9,     # 이상 가능성 있음
    'probably normal': 0.7,       # 정상 가능성 높음
    'definitely normal': 0.5,     # 확실한 정상
}


# ============================================================================
# Usage Example
# ============================================================================

"""
# config.py를 import하여 사용
from clinical_weights_config import FINDING_WEIGHTS, SEVERITY_MULTIPLIERS

def get_clinical_importance_weight(finding_type, severity=None):
    base_weight = FINDING_WEIGHTS.get(finding_type, FINDING_WEIGHTS['unknown'])
    severity_mult = SEVERITY_MULTIPLIERS.get(severity, 1.0) if severity else 1.0

    final_weight = base_weight * severity_mult
    return max(WEIGHT_MIN, min(final_weight, WEIGHT_MAX))
"""


# ============================================================================
# Citation & References
# ============================================================================

REFERENCES = """
가중치 설정 시 참고할 주요 문헌:

1. Fleischner Society Guidelines (2017)
   "Guidelines for Management of Incidental Pulmonary Nodules Detected on CT Images"
   DOI: 10.1148/radiol.2017161659

2. ACR Appropriateness Criteria
   - Acute Respiratory Illness in Immunocompetent Patients
   - Routine Chest Radiography

3. British Thoracic Society (2010)
   "Pleural Disease Guideline"

4. Chest ImaGenome Dataset (2021)
   "Chest ImaGenome Dataset for Clinical Reasoning"
   DOI: 10.1038/s41597-021-00863-5
   - Scene graph annotations with severity levels

5. RadFusion (2023)
   "RadFusion: Benchmarking Performance and Fairness for Multimodal Pulmonary Embolism Detection"
   - Clinical importance weighting in medical imaging

주의사항:
- 이 가중치들은 시작점일 뿐이며, 귀하의 특정 use case에 맞게 조정해야 합니다.
- 기관의 방사선과 전문의와 협의하여 가중치를 검증하십시오.
- 다양한 가중치 설정으로 실험하고 성능을 평가하십시오.
"""
