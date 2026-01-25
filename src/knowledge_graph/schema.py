"""
Healthcare Knowledge Graph Schema

This module defines the Neo4j schema for the healthcare knowledge graph,
including node labels, relationship types, and property definitions
following healthcare interoperability standards (HL7 FHIR, SNOMED-CT, ICD-10).

Author: Brian Stratton
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


# =============================================================================
# ENUMERATIONS
# =============================================================================

class Gender(Enum):
    """Patient gender codes (HL7 FHIR)"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


class EncounterType(Enum):
    """Encounter type codes"""
    INPATIENT = "inpatient"
    OUTPATIENT = "outpatient"
    EMERGENCY = "emergency"
    AMBULATORY = "ambulatory"
    WELLNESS = "wellness"
    URGENTCARE = "urgentcare"


class ConditionStatus(Enum):
    """Condition clinical status"""
    ACTIVE = "active"
    RECURRENCE = "recurrence"
    RELAPSE = "relapse"
    INACTIVE = "inactive"
    REMISSION = "remission"
    RESOLVED = "resolved"


class OutcomeType(Enum):
    """Encounter outcome types"""
    DISCHARGED = "discharged"
    TRANSFERRED = "transferred"
    READMITTED = "readmitted"
    DECEASED = "deceased"


# =============================================================================
# NODE DEFINITIONS
# =============================================================================

@dataclass
class PatientNode:
    """
    Patient node definition following HL7 FHIR Patient resource.
    
    Properties:
        patient_id: Unique identifier
        birth_date: Date of birth (ISO 8601)
        gender: Patient gender
        race: Race category
        ethnicity: Ethnicity category
        marital_status: Marital status
        city: City of residence
        state: State of residence
        zip_code: ZIP code
        latitude: Geographic latitude
        longitude: Geographic longitude
        healthcare_coverage: Insurance coverage type
    """
    label: str = "Patient"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "patient_id": "STRING (PRIMARY KEY)",
            "birth_date": "DATE",
            "gender": "STRING",
            "race": "STRING",
            "ethnicity": "STRING",
            "marital_status": "STRING",
            "city": "STRING",
            "state": "STRING",
            "zip_code": "STRING",
            "latitude": "FLOAT",
            "longitude": "FLOAT",
            "healthcare_coverage": "STRING",
            "created_at": "DATETIME",
            "updated_at": "DATETIME"
        }


@dataclass
class ConditionNode:
    """
    Condition node definition following ICD-10-CM coding.
    
    Properties:
        condition_id: Unique identifier
        icd10_code: ICD-10-CM diagnosis code
        snomed_code: SNOMED-CT concept ID
        description: Human-readable description
        onset_date: Date condition was identified
        abatement_date: Date condition resolved (if applicable)
        clinical_status: Current status (active, resolved, etc.)
        verification_status: Confirmed, provisional, etc.
        severity: Severity level
    """
    label: str = "Condition"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "condition_id": "STRING (PRIMARY KEY)",
            "icd10_code": "STRING (INDEX)",
            "snomed_code": "STRING (INDEX)",
            "description": "STRING",
            "onset_date": "DATE",
            "abatement_date": "DATE",
            "clinical_status": "STRING",
            "verification_status": "STRING",
            "severity": "STRING",
            "body_site": "STRING"
        }


@dataclass
class MedicationNode:
    """
    Medication node definition following RxNorm coding.
    
    Properties:
        medication_id: Unique identifier
        rxnorm_code: RxNorm concept code
        ndc_code: National Drug Code
        description: Medication name/description
        form: Dosage form (tablet, injection, etc.)
        strength: Medication strength
        route: Administration route
    """
    label: str = "Medication"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "medication_id": "STRING (PRIMARY KEY)",
            "rxnorm_code": "STRING (INDEX)",
            "ndc_code": "STRING",
            "description": "STRING",
            "form": "STRING",
            "strength": "STRING",
            "route": "STRING",
            "is_generic": "BOOLEAN"
        }


@dataclass
class ProcedureNode:
    """
    Procedure node definition following CPT/HCPCS coding.
    
    Properties:
        procedure_id: Unique identifier
        cpt_code: CPT procedure code
        snomed_code: SNOMED-CT procedure concept
        description: Procedure description
        category: Procedure category
        body_site: Body site involved
    """
    label: str = "Procedure"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "procedure_id": "STRING (PRIMARY KEY)",
            "cpt_code": "STRING (INDEX)",
            "snomed_code": "STRING (INDEX)",
            "description": "STRING",
            "category": "STRING",
            "body_site": "STRING",
            "is_surgical": "BOOLEAN"
        }


@dataclass
class EncounterNode:
    """
    Encounter node definition following HL7 FHIR Encounter resource.
    
    Properties:
        encounter_id: Unique identifier
        encounter_type: Type of encounter
        encounter_class: Classification
        start_datetime: Encounter start
        end_datetime: Encounter end
        facility_id: Facility identifier
        facility_name: Facility name
        provider_id: Primary provider
        reason_code: Reason for encounter
        discharge_disposition: How patient left
    """
    label: str = "Encounter"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "encounter_id": "STRING (PRIMARY KEY)",
            "encounter_type": "STRING (INDEX)",
            "encounter_class": "STRING",
            "start_datetime": "DATETIME",
            "end_datetime": "DATETIME",
            "duration_hours": "FLOAT",
            "facility_id": "STRING",
            "facility_name": "STRING",
            "provider_id": "STRING",
            "reason_code": "STRING",
            "reason_description": "STRING",
            "discharge_disposition": "STRING",
            "total_cost": "FLOAT",
            "payer_coverage": "FLOAT"
        }


@dataclass
class OutcomeNode:
    """
    Outcome node for tracking patient outcomes.
    
    Properties:
        outcome_id: Unique identifier
        outcome_type: Type of outcome
        outcome_date: Date of outcome
        readmission_30day: Whether readmitted within 30 days
        readmission_90day: Whether readmitted within 90 days
        mortality_30day: 30-day mortality flag
    """
    label: str = "Outcome"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "outcome_id": "STRING (PRIMARY KEY)",
            "outcome_type": "STRING",
            "outcome_date": "DATE",
            "readmission_30day": "BOOLEAN",
            "readmission_90day": "BOOLEAN",
            "mortality_30day": "BOOLEAN",
            "los_days": "INTEGER",
            "icu_stay": "BOOLEAN"
        }


@dataclass
class SNOMEDConceptNode:
    """
    SNOMED-CT concept node for semantic interoperability.
    
    Properties:
        concept_id: SNOMED-CT concept ID
        fully_specified_name: Full concept name
        preferred_term: Preferred display term
        semantic_tag: Semantic category
        hierarchy: Position in SNOMED hierarchy
    """
    label: str = "SNOMED_Concept"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "concept_id": "STRING (PRIMARY KEY)",
            "fully_specified_name": "STRING",
            "preferred_term": "STRING",
            "semantic_tag": "STRING",
            "hierarchy": "LIST[STRING]",
            "is_active": "BOOLEAN"
        }


@dataclass
class ProviderNode:
    """
    Healthcare provider node.
    
    Properties:
        provider_id: Unique identifier (NPI)
        name: Provider name
        specialty: Medical specialty
        organization: Organization affiliation
    """
    label: str = "Provider"
    properties: Dict[str, str] = None
    
    def __post_init__(self):
        self.properties = {
            "provider_id": "STRING (PRIMARY KEY)",
            "npi": "STRING (INDEX)",
            "name": "STRING",
            "specialty": "STRING (INDEX)",
            "organization": "STRING",
            "city": "STRING",
            "state": "STRING"
        }


# =============================================================================
# RELATIONSHIP DEFINITIONS
# =============================================================================

@dataclass
class Relationship:
    """Base relationship definition"""
    type: str
    source: str
    target: str
    properties: Dict[str, str]


# Patient relationships
HAS_CONDITION = Relationship(
    type="HAS_CONDITION",
    source="Patient",
    target="Condition",
    properties={
        "diagnosed_date": "DATE",
        "diagnosed_by": "STRING",
        "is_primary": "BOOLEAN"
    }
)

TAKES_MEDICATION = Relationship(
    type="TAKES_MEDICATION",
    source="Patient",
    target="Medication",
    properties={
        "start_date": "DATE",
        "end_date": "DATE",
        "dosage": "STRING",
        "frequency": "STRING",
        "prescriber_id": "STRING",
        "is_active": "BOOLEAN"
    }
)

UNDERWENT = Relationship(
    type="UNDERWENT",
    source="Patient",
    target="Procedure",
    properties={
        "performed_date": "DATETIME",
        "performer_id": "STRING",
        "facility_id": "STRING",
        "cost": "FLOAT"
    }
)

HAD_ENCOUNTER = Relationship(
    type="HAD_ENCOUNTER",
    source="Patient",
    target="Encounter",
    properties={
        "admission_source": "STRING",
        "chief_complaint": "STRING"
    }
)

# Clinical relationships
TREATED_BY = Relationship(
    type="TREATED_BY",
    source="Condition",
    target="Medication",
    properties={
        "treatment_line": "INTEGER",
        "efficacy_score": "FLOAT",
        "evidence_level": "STRING"
    }
)

INTERACTS_WITH = Relationship(
    type="INTERACTS_WITH",
    source="Medication",
    target="Medication",
    properties={
        "interaction_type": "STRING",
        "severity": "STRING",
        "description": "STRING",
        "evidence_level": "STRING"
    }
)

PERFORMED_FOR = Relationship(
    type="PERFORMED_FOR",
    source="Procedure",
    target="Condition",
    properties={
        "indication": "STRING",
        "is_diagnostic": "BOOLEAN"
    }
)

# Outcome relationships
RESULTED_IN = Relationship(
    type="RESULTED_IN",
    source="Encounter",
    target="Outcome",
    properties={
        "contributing_factors": "LIST[STRING]"
    }
)

# Ontology relationships
MAPPED_TO = Relationship(
    type="MAPPED_TO",
    source="Condition",
    target="SNOMED_Concept",
    properties={
        "mapping_type": "STRING",
        "confidence": "FLOAT"
    }
)

IS_A = Relationship(
    type="IS_A",
    source="SNOMED_Concept",
    target="SNOMED_Concept",
    properties={
        "relationship_type": "STRING"
    }
)

# Provider relationships
TREATED_BY_PROVIDER = Relationship(
    type="TREATED_BY_PROVIDER",
    source="Patient",
    target="Provider",
    properties={
        "relationship_type": "STRING",
        "start_date": "DATE",
        "is_pcp": "BOOLEAN"
    }
)

PERFORMED_BY = Relationship(
    type="PERFORMED_BY",
    source="Procedure",
    target="Provider",
    properties={
        "role": "STRING"
    }
)


# =============================================================================
# SCHEMA CLASS
# =============================================================================

class HealthcareGraphSchema:
    """
    Complete healthcare knowledge graph schema definition.
    
    This class provides the full schema for the Neo4j knowledge graph,
    including all node types, relationship types, indexes, and constraints.
    """
    
    # Node definitions
    NODES = [
        PatientNode(),
        ConditionNode(),
        MedicationNode(),
        ProcedureNode(),
        EncounterNode(),
        OutcomeNode(),
        SNOMEDConceptNode(),
        ProviderNode()
    ]
    
    # Relationship definitions
    RELATIONSHIPS = [
        HAS_CONDITION,
        TAKES_MEDICATION,
        UNDERWENT,
        HAD_ENCOUNTER,
        TREATED_BY,
        INTERACTS_WITH,
        PERFORMED_FOR,
        RESULTED_IN,
        MAPPED_TO,
        IS_A,
        TREATED_BY_PROVIDER,
        PERFORMED_BY
    ]
    
    @classmethod
    def get_constraint_statements(cls) -> List[str]:
        """Generate Cypher statements for uniqueness constraints."""
        constraints = []
        
        # Patient constraints
        constraints.append(
            "CREATE CONSTRAINT patient_id_unique IF NOT EXISTS "
            "FOR (p:Patient) REQUIRE p.patient_id IS UNIQUE"
        )
        
        # Condition constraints
        constraints.append(
            "CREATE CONSTRAINT condition_id_unique IF NOT EXISTS "
            "FOR (c:Condition) REQUIRE c.condition_id IS UNIQUE"
        )
        
        # Medication constraints
        constraints.append(
            "CREATE CONSTRAINT medication_id_unique IF NOT EXISTS "
            "FOR (m:Medication) REQUIRE m.medication_id IS UNIQUE"
        )
        
        # Procedure constraints
        constraints.append(
            "CREATE CONSTRAINT procedure_id_unique IF NOT EXISTS "
            "FOR (pr:Procedure) REQUIRE pr.procedure_id IS UNIQUE"
        )
        
        # Encounter constraints
        constraints.append(
            "CREATE CONSTRAINT encounter_id_unique IF NOT EXISTS "
            "FOR (e:Encounter) REQUIRE e.encounter_id IS UNIQUE"
        )
        
        # Outcome constraints
        constraints.append(
            "CREATE CONSTRAINT outcome_id_unique IF NOT EXISTS "
            "FOR (o:Outcome) REQUIRE o.outcome_id IS UNIQUE"
        )
        
        # SNOMED constraints
        constraints.append(
            "CREATE CONSTRAINT snomed_concept_id_unique IF NOT EXISTS "
            "FOR (s:SNOMED_Concept) REQUIRE s.concept_id IS UNIQUE"
        )
        
        # Provider constraints
        constraints.append(
            "CREATE CONSTRAINT provider_id_unique IF NOT EXISTS "
            "FOR (pv:Provider) REQUIRE pv.provider_id IS UNIQUE"
        )
        
        return constraints
    
    @classmethod
    def get_index_statements(cls) -> List[str]:
        """Generate Cypher statements for indexes."""
        indexes = []
        
        # Patient indexes
        indexes.append(
            "CREATE INDEX patient_gender_idx IF NOT EXISTS "
            "FOR (p:Patient) ON (p.gender)"
        )
        indexes.append(
            "CREATE INDEX patient_state_idx IF NOT EXISTS "
            "FOR (p:Patient) ON (p.state)"
        )
        
        # Condition indexes
        indexes.append(
            "CREATE INDEX condition_icd10_idx IF NOT EXISTS "
            "FOR (c:Condition) ON (c.icd10_code)"
        )
        indexes.append(
            "CREATE INDEX condition_snomed_idx IF NOT EXISTS "
            "FOR (c:Condition) ON (c.snomed_code)"
        )
        indexes.append(
            "CREATE INDEX condition_status_idx IF NOT EXISTS "
            "FOR (c:Condition) ON (c.clinical_status)"
        )
        
        # Medication indexes
        indexes.append(
            "CREATE INDEX medication_rxnorm_idx IF NOT EXISTS "
            "FOR (m:Medication) ON (m.rxnorm_code)"
        )
        
        # Procedure indexes
        indexes.append(
            "CREATE INDEX procedure_cpt_idx IF NOT EXISTS "
            "FOR (pr:Procedure) ON (pr.cpt_code)"
        )
        
        # Encounter indexes
        indexes.append(
            "CREATE INDEX encounter_type_idx IF NOT EXISTS "
            "FOR (e:Encounter) ON (e.encounter_type)"
        )
        indexes.append(
            "CREATE INDEX encounter_date_idx IF NOT EXISTS "
            "FOR (e:Encounter) ON (e.start_datetime)"
        )
        
        # Provider indexes
        indexes.append(
            "CREATE INDEX provider_specialty_idx IF NOT EXISTS "
            "FOR (pv:Provider) ON (pv.specialty)"
        )
        indexes.append(
            "CREATE INDEX provider_npi_idx IF NOT EXISTS "
            "FOR (pv:Provider) ON (pv.npi)"
        )
        
        # Full-text search indexes
        indexes.append(
            "CREATE FULLTEXT INDEX condition_description_ft IF NOT EXISTS "
            "FOR (c:Condition) ON EACH [c.description]"
        )
        indexes.append(
            "CREATE FULLTEXT INDEX medication_description_ft IF NOT EXISTS "
            "FOR (m:Medication) ON EACH [m.description]"
        )
        
        return indexes
    
    @classmethod
    def get_schema_visualization_cypher(cls) -> str:
        """Generate Cypher for schema visualization."""
        return """
        CALL db.schema.visualization()
        """
    
    @classmethod
    def get_node_count_query(cls) -> str:
        """Generate query to count all node types."""
        return """
        CALL {
            MATCH (p:Patient) RETURN 'Patient' as label, count(p) as count
            UNION ALL
            MATCH (c:Condition) RETURN 'Condition' as label, count(c) as count
            UNION ALL
            MATCH (m:Medication) RETURN 'Medication' as label, count(m) as count
            UNION ALL
            MATCH (pr:Procedure) RETURN 'Procedure' as label, count(pr) as count
            UNION ALL
            MATCH (e:Encounter) RETURN 'Encounter' as label, count(e) as count
            UNION ALL
            MATCH (o:Outcome) RETURN 'Outcome' as label, count(o) as count
            UNION ALL
            MATCH (s:SNOMED_Concept) RETURN 'SNOMED_Concept' as label, count(s) as count
            UNION ALL
            MATCH (pv:Provider) RETURN 'Provider' as label, count(pv) as count
        }
        RETURN label, count ORDER BY count DESC
        """


# =============================================================================
# EXAMPLE CYPHER QUERIES
# =============================================================================

EXAMPLE_QUERIES = {
    "patients_with_diabetes": """
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        WHERE c.icd10_code STARTS WITH 'E11'  // Type 2 Diabetes
        RETURN p.patient_id, p.gender, p.birth_date, c.description
        LIMIT 100
    """,
    
    "medication_interactions": """
        MATCH (m1:Medication)-[i:INTERACTS_WITH]->(m2:Medication)
        WHERE i.severity = 'severe'
        RETURN m1.description, m2.description, i.interaction_type, i.description
    """,
    
    "readmission_patients": """
        MATCH (p:Patient)-[:HAD_ENCOUNTER]->(e:Encounter)-[:RESULTED_IN]->(o:Outcome)
        WHERE o.readmission_30day = true
        RETURN p.patient_id, e.encounter_type, e.discharge_disposition, o.outcome_date
    """,
    
    "patient_care_pathway": """
        MATCH path = (p:Patient {patient_id: $patient_id})-[*1..3]-(connected)
        RETURN path
    """,
    
    "high_risk_patients": """
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        WHERE c.icd10_code IN ['I50.9', 'I25.10', 'E11.9']  // Heart failure, CAD, Diabetes
        WITH p, count(DISTINCT c) as comorbidity_count
        WHERE comorbidity_count >= 2
        MATCH (p)-[:HAD_ENCOUNTER]->(e:Encounter)
        WHERE e.encounter_type = 'inpatient'
        WITH p, comorbidity_count, count(e) as admission_count
        WHERE admission_count >= 2
        RETURN p.patient_id, comorbidity_count, admission_count
        ORDER BY admission_count DESC
        LIMIT 100
    """,
    
    "condition_treatment_patterns": """
        MATCH (c:Condition)<-[:PERFORMED_FOR]-(pr:Procedure)
        WHERE c.icd10_code STARTS WITH 'I21'  // Acute MI
        WITH c.description as condition, pr.description as procedure, count(*) as frequency
        RETURN condition, procedure, frequency
        ORDER BY frequency DESC
        LIMIT 20
    """
}


if __name__ == "__main__":
    # Print schema summary
    schema = HealthcareGraphSchema()
    
    print("=" * 60)
    print("HEALTHCARE KNOWLEDGE GRAPH SCHEMA")
    print("=" * 60)
    
    print("\n📦 NODE TYPES:")
    for node in schema.NODES:
        print(f"  - {node.label}: {len(node.properties)} properties")
    
    print("\n🔗 RELATIONSHIP TYPES:")
    for rel in schema.RELATIONSHIPS:
        print(f"  - (:{rel.source})-[:{rel.type}]->(:{rel.target})")
    
    print("\n🔒 CONSTRAINTS:")
    for constraint in schema.get_constraint_statements():
        print(f"  - {constraint[:60]}...")
    
    print("\n📇 INDEXES:")
    for index in schema.get_index_statements():
        print(f"  - {index[:60]}...")
