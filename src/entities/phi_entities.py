"""Healthcare / PHI entity factory for generating realistic synthetic Protected Health Information."""

from src.entities.base import EntityFactory
from faker import Faker

ICD10_CODES = [
    "A09 - Infectious gastroenteritis and colitis, unspecified",
    "A41.9 - Sepsis, unspecified organism",
    "B34.9 - Viral infection, unspecified",
    "C34.90 - Malignant neoplasm of unspecified part of bronchus or lung",
    "C50.919 - Malignant neoplasm of unspecified site of unspecified female breast",
    "D64.9 - Anemia, unspecified",
    "E11.9 - Type 2 diabetes mellitus without complications",
    "E11.65 - Type 2 diabetes mellitus with hyperglycemia",
    "E11.40 - Type 2 diabetes mellitus with diabetic neuropathy, unspecified",
    "E78.5 - Dyslipidemia, unspecified",
    "E78.00 - Pure hypercholesterolemia, unspecified",
    "E03.9 - Hypothyroidism, unspecified",
    "E55.9 - Vitamin D deficiency, unspecified",
    "F32.9 - Major depressive disorder, single episode, unspecified",
    "F41.1 - Generalized anxiety disorder",
    "F17.210 - Nicotine dependence, cigarettes, uncomplicated",
    "G43.909 - Migraine, unspecified, not intractable, without status migrainosus",
    "G47.00 - Insomnia, unspecified",
    "G89.29 - Other chronic pain",
    "I10 - Essential (primary) hypertension",
    "I25.10 - Atherosclerotic heart disease of native coronary artery without angina pectoris",
    "I48.91 - Unspecified atrial fibrillation",
    "I50.9 - Heart failure, unspecified",
    "I63.9 - Cerebral infarction, unspecified",
    "I73.9 - Peripheral vascular disease, unspecified",
    "J06.9 - Acute upper respiratory infection, unspecified",
    "J18.9 - Pneumonia, unspecified organism",
    "J20.9 - Acute bronchitis, unspecified",
    "J44.1 - Chronic obstructive pulmonary disease with acute exacerbation",
    "J45.909 - Unspecified asthma, uncomplicated",
    "K21.0 - Gastro-esophageal reflux disease with esophagitis",
    "K51.90 - Ulcerative colitis, unspecified, without complications",
    "K57.30 - Diverticulosis of large intestine without perforation or abscess without bleeding",
    "K76.0 - Fatty (change of) liver, not elsewhere classified",
    "L03.90 - Cellulitis, unspecified",
    "M17.11 - Primary osteoarthritis, right knee",
    "M54.5 - Low back pain",
    "M79.3 - Panniculitis, unspecified",
    "M81.0 - Age-related osteoporosis without current pathological fracture",
    "N18.3 - Chronic kidney disease, stage 3 (moderate)",
    "N18.9 - Chronic kidney disease, unspecified",
    "N39.0 - Urinary tract infection, site not specified",
    "R05.9 - Cough, unspecified",
    "R06.02 - Shortness of breath",
    "R07.9 - Chest pain, unspecified",
    "R10.9 - Unspecified abdominal pain",
    "R50.9 - Fever, unspecified",
    "R73.03 - Prediabetes",
    "Z23 - Encounter for immunization",
    "Z87.891 - Personal history of nicotine dependence",
]

PRESCRIPTIONS = [
    ("Metformin", "500 mg", "twice daily"),
    ("Metformin", "1000 mg", "twice daily"),
    ("Lisinopril", "10 mg", "once daily"),
    ("Lisinopril", "20 mg", "once daily"),
    ("Amlodipine", "5 mg", "once daily"),
    ("Amlodipine", "10 mg", "once daily"),
    ("Atorvastatin", "20 mg", "once daily at bedtime"),
    ("Atorvastatin", "40 mg", "once daily at bedtime"),
    ("Omeprazole", "20 mg", "once daily before breakfast"),
    ("Omeprazole", "40 mg", "once daily before breakfast"),
    ("Levothyroxine", "50 mcg", "once daily on empty stomach"),
    ("Levothyroxine", "100 mcg", "once daily on empty stomach"),
    ("Metoprolol Succinate", "25 mg", "once daily"),
    ("Metoprolol Succinate", "50 mg", "once daily"),
    ("Losartan", "50 mg", "once daily"),
    ("Losartan", "100 mg", "once daily"),
    ("Hydrochlorothiazide", "25 mg", "once daily"),
    ("Gabapentin", "300 mg", "three times daily"),
    ("Sertraline", "50 mg", "once daily"),
    ("Sertraline", "100 mg", "once daily"),
    ("Escitalopram", "10 mg", "once daily"),
    ("Montelukast", "10 mg", "once daily at bedtime"),
    ("Albuterol Sulfate", "90 mcg/actuation", "2 puffs every 4-6 hours as needed"),
    ("Furosemide", "40 mg", "once daily"),
    ("Prednisone", "10 mg", "once daily for 5 days"),
    ("Amoxicillin", "500 mg", "three times daily for 10 days"),
    ("Azithromycin", "250 mg", "2 tablets day 1 then 1 tablet days 2-5"),
    ("Clopidogrel", "75 mg", "once daily"),
    ("Warfarin", "5 mg", "once daily"),
    ("Apixaban", "5 mg", "twice daily"),
    ("Insulin Glargine", "20 units", "subcutaneously once daily at bedtime"),
    ("Rosuvastatin", "10 mg", "once daily"),
]

LAB_TESTS = [
    ("HbA1c", "%", 4.0, 5.6, 5.7, 14.0, 1),
    ("Glucose (fasting)", "mg/dL", 65, 99, 100, 450, 0),
    ("WBC", "K/uL", 4.5, 11.0, 11.1, 25.0, 1),
    ("RBC", "M/uL", 4.0, 5.5, 5.6, 7.0, 2),
    ("Hemoglobin", "g/dL", 12.0, 17.5, 17.6, 20.0, 1),
    ("Hematocrit", "%", 36.0, 50.0, 50.1, 60.0, 1),
    ("Platelet Count", "K/uL", 150, 400, 401, 700, 0),
    ("Sodium", "mEq/L", 136, 145, 146, 160, 0),
    ("Potassium", "mEq/L", 3.5, 5.0, 5.1, 7.0, 1),
    ("Chloride", "mEq/L", 98, 106, 107, 120, 0),
    ("CO2", "mEq/L", 23, 29, 30, 40, 0),
    ("BUN", "mg/dL", 7, 20, 21, 80, 0),
    ("Creatinine", "mg/dL", 0.6, 1.2, 1.3, 8.0, 1),
    ("eGFR", "mL/min/1.73m2", 60, 120, 15, 59, 0),
    ("Total Cholesterol", "mg/dL", 100, 199, 200, 400, 0),
    ("LDL Cholesterol", "mg/dL", 50, 99, 100, 300, 0),
    ("HDL Cholesterol", "mg/dL", 40, 60, 20, 39, 0),
    ("Triglycerides", "mg/dL", 50, 149, 150, 600, 0),
    ("ALT", "U/L", 7, 56, 57, 500, 0),
    ("AST", "U/L", 10, 40, 41, 400, 0),
    ("Alkaline Phosphatase", "U/L", 44, 147, 148, 500, 0),
    ("Total Bilirubin", "mg/dL", 0.1, 1.2, 1.3, 8.0, 1),
    ("Albumin", "g/dL", 3.5, 5.5, 2.0, 3.4, 1),
    ("TSH", "mIU/L", 0.4, 4.0, 4.1, 50.0, 2),
    ("Free T4", "ng/dL", 0.8, 1.8, 1.9, 5.0, 1),
    ("Vitamin D 25-OH", "ng/mL", 30, 100, 5, 29, 0),
    ("Iron", "mcg/dL", 60, 170, 171, 300, 0),
    ("Ferritin", "ng/mL", 12, 300, 301, 1000, 0),
    ("PSA", "ng/mL", 0.0, 4.0, 4.1, 50.0, 1),
    ("Uric Acid", "mg/dL", 2.4, 7.0, 7.1, 15.0, 1),
]

CPT_CODES = [
    "99201 - Office visit, new patient, straightforward",
    "99202 - Office visit, new patient, low complexity",
    "99203 - Office visit, new patient, moderate complexity",
    "99204 - Office visit, new patient, moderate-high complexity",
    "99205 - Office visit, new patient, high complexity",
    "99211 - Office visit, established patient, minimal",
    "99212 - Office visit, established patient, straightforward",
    "99213 - Office visit, established patient, low complexity",
    "99214 - Office visit, established patient, moderate complexity",
    "99215 - Office visit, established patient, high complexity",
    "99281 - Emergency department visit, straightforward",
    "99282 - Emergency department visit, low complexity",
    "99283 - Emergency department visit, moderate complexity",
    "99284 - Emergency department visit, moderate-high complexity",
    "99285 - Emergency department visit, high complexity",
    "36415 - Collection of venous blood by venipuncture",
    "71046 - Chest X-ray, 2 views",
    "73030 - Shoulder X-ray, 2 views",
    "73560 - Knee X-ray, 2 views",
    "70553 - MRI brain without and with contrast",
    "74177 - CT abdomen and pelvis with contrast",
    "93000 - Electrocardiogram, 12-lead",
    "93306 - Echocardiography, transthoracic, complete",
    "43239 - Esophagogastroduodenoscopy with biopsy",
    "45380 - Colonoscopy with biopsy",
    "27447 - Total knee arthroplasty",
    "27130 - Total hip arthroplasty",
    "33533 - Coronary artery bypass, single graft",
    "49505 - Inguinal hernia repair, initial",
    "47562 - Laparoscopic cholecystectomy",
    "10060 - Incision and drainage of abscess, simple",
    "11042 - Debridement, subcutaneous tissue",
    "17000 - Destruction of premalignant lesion, first",
    "20610 - Arthrocentesis, aspiration, major joint",
    "90834 - Psychotherapy, 45 minutes",
    "90837 - Psychotherapy, 60 minutes",
    "96372 - Therapeutic injection, subcutaneous or intramuscular",
    "97110 - Therapeutic exercises, each 15 minutes",
    "97140 - Manual therapy techniques, each 15 minutes",
    "99395 - Preventive visit, established, 18-39 years",
]

DIAGNOSES = [
    "Type 2 diabetes mellitus with peripheral neuropathy",
    "Essential hypertension, uncontrolled",
    "Chronic obstructive pulmonary disease, moderate severity",
    "Major depressive disorder, recurrent, moderate",
    "Generalized anxiety disorder",
    "Atherosclerotic heart disease of native coronary artery",
    "Chronic kidney disease, stage 3a",
    "Congestive heart failure, systolic, NYHA class II",
    "Atrial fibrillation, persistent",
    "Acute exacerbation of chronic bronchitis",
    "Community-acquired pneumonia, right lower lobe",
    "Urinary tract infection, uncomplicated",
    "Cellulitis of left lower extremity",
    "Osteoarthritis of bilateral knees",
    "Chronic low back pain with radiculopathy",
    "Gastroesophageal reflux disease with esophagitis",
    "Iron deficiency anemia",
    "Hypothyroidism, primary",
    "Hyperlipidemia, mixed",
    "Obstructive sleep apnea, moderate",
    "Deep vein thrombosis, left lower extremity",
    "Pulmonary embolism, acute",
    "Acute kidney injury, prerenal",
    "Diverticulitis of sigmoid colon, uncomplicated",
    "Non-alcoholic fatty liver disease",
    "Migraine without aura, chronic",
    "Peripheral artery disease, bilateral lower extremities",
    "Benign prostatic hyperplasia with lower urinary tract symptoms",
    "Osteoporosis without pathological fracture",
    "Acute upper respiratory infection",
]

SPECIALTIES = [
    "MD", "DO", "MD, FACP", "MD, FACS", "DO, FACOI",
    "MD, PhD", "MD, FCCP", "MD, FACC", "MD, FAAN",
]


def _compute_npi_check_digit(nine_digits: list[int]) -> int:
    """Compute the NPI check digit using the Luhn algorithm on the
    prefix 80840 + nine_digits, returning the check digit (0-9).

    The full number is: 80840 + 9 digits + 1 check digit = 15 digits.
    Standard Luhn: from right to left, the check digit is position 1,
    and digits at even positions (2, 4, 6, ...) are doubled.
    """
    prefixed = [8, 0, 8, 4, 0] + nine_digits
    # Process the 14 known digits. When reversed, index 0 is the rightmost
    # known digit, which is at position 2 from the right in the final 15-digit
    # number (position 1 is the check digit). So even indices (0, 2, 4, ...)
    # correspond to even positions (2, 4, 6, ...) and get doubled.
    total = 0
    for i, d in enumerate(reversed(prefixed)):
        if i % 2 == 0:
            doubled = d * 2
            total += doubled - 9 if doubled > 9 else doubled
        else:
            total += d
    check_digit = (10 - (total % 10)) % 10
    return check_digit


class PhiEntityFactory(EntityFactory):
    """Factory for generating synthetic Protected Health Information (PHI) entities."""

    def supported_types(self) -> list[str]:
        return [
            "patient_name",
            "medical_record_number",
            "npi",
            "icd10_diagnosis",
            "lab_results",
            "health_plan_id",
            "provider_name",
            "prescription",
            "diagnosis",
            "procedure_code",
        ]

    def generate(self, entity_type: str) -> str:
        method = getattr(self, f"_generate_{entity_type}", None)
        if method is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return method()

    def _generate_patient_name(self) -> str:
        return self.fake.name()

    def _generate_medical_record_number(self) -> str:
        digits = "".join([str(self.fake.random.randint(0, 9)) for _ in range(8)])
        return f"MRN-{digits}"

    def _generate_npi(self) -> str:
        first_digit = self.fake.random.choice([1, 2])
        remaining = [self.fake.random.randint(0, 9) for _ in range(8)]
        nine_digits = [first_digit] + remaining
        check_digit = _compute_npi_check_digit(nine_digits)
        return "".join(str(d) for d in nine_digits) + str(check_digit)

    def _generate_icd10_diagnosis(self) -> str:
        return self.fake.random.choice(ICD10_CODES)

    def _generate_lab_results(self) -> str:
        test_name, unit, low_normal, high_normal, low_abnormal, high_abnormal, decimals = (
            self.fake.random.choice(LAB_TESTS)
        )
        # 60% chance normal, 40% chance abnormal
        if self.fake.random.random() < 0.6:
            value = self.fake.random.uniform(low_normal, high_normal)
            flag = ""
        else:
            if self.fake.random.random() < 0.5:
                # High
                value = self.fake.random.uniform(low_abnormal, high_abnormal)
                flag = " (H)"
            else:
                # Low
                if test_name == "eGFR":
                    value = self.fake.random.uniform(low_abnormal, high_abnormal)
                    flag = " (L)"
                else:
                    value = self.fake.random.uniform(
                        max(0.0, low_normal - (high_normal - low_normal) * 0.5),
                        low_normal - 0.1,
                    )
                    flag = " (L)"
        formatted_value = f"{value:.{decimals}f}"
        return f"{test_name}: {formatted_value} {unit}{flag}"

    def _generate_health_plan_id(self) -> str:
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        suffix = "".join(self.fake.random.choice(chars) for _ in range(10))
        return f"HP-{suffix}"

    def _generate_provider_name(self) -> str:
        first = self.fake.first_name()
        last = self.fake.last_name()
        suffix = self.fake.random.choice(SPECIALTIES)
        return f"Dr. {first} {last}, {suffix}"

    def _generate_prescription(self) -> str:
        drug, dosage, frequency = self.fake.random.choice(PRESCRIPTIONS)
        return f"{drug} {dosage} {frequency}"

    def _generate_diagnosis(self) -> str:
        return self.fake.random.choice(DIAGNOSES)

    def _generate_procedure_code(self) -> str:
        return self.fake.random.choice(CPT_CODES)
