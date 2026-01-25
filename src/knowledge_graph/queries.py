"""
Healthcare Knowledge Graph Cypher Queries

This module contains a comprehensive library of Cypher queries for
interacting with the healthcare knowledge graph in Neo4j.

Author: Brian Stratton
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class QueryCategory(Enum):
    """Categories of queries"""
    PATIENT = "patient"
    CLINICAL = "clinical"
    ANALYTICS = "analytics"
    GRAPH = "graph"
    SEARCH = "search"
    ADMIN = "admin"


@dataclass
class CypherQuery:
    """Structured Cypher query with metadata"""
    name: str
    description: str
    category: QueryCategory
    query: str
    parameters: List[str]
    returns: List[str]


# =============================================================================
# PATIENT QUERIES
# =============================================================================

GET_PATIENT_BY_ID = CypherQuery(
    name="get_patient_by_id",
    description="Retrieve a patient by their unique identifier",
    category=QueryCategory.PATIENT,
    query="""
        MATCH (p:Patient {patient_id: $patient_id})
        RETURN p
    """,
    parameters=["patient_id"],
    returns=["Patient"]
)

GET_PATIENT_FULL_PROFILE = CypherQuery(
    name="get_patient_full_profile",
    description="Get complete patient profile with all related entities",
    category=QueryCategory.PATIENT,
    query="""
        MATCH (p:Patient {patient_id: $patient_id})
        OPTIONAL MATCH (p)-[hc:HAS_CONDITION]->(c:Condition)
        OPTIONAL MATCH (p)-[tm:TAKES_MEDICATION]->(m:Medication)
        OPTIONAL MATCH (p)-[u:UNDERWENT]->(pr:Procedure)
        OPTIONAL MATCH (p)-[he:HAD_ENCOUNTER]->(e:Encounter)
        OPTIONAL MATCH (e)-[:RESULTED_IN]->(o:Outcome)
        RETURN p,
               collect(DISTINCT {condition: c, diagnosed: hc.diagnosed_date}) as conditions,
               collect(DISTINCT {medication: m, active: tm.is_active, dosage: tm.dosage}) as medications,
               collect(DISTINCT {procedure: pr, date: u.performed_date}) as procedures,
               collect(DISTINCT {encounter: e, outcome: o}) as encounters
    """,
    parameters=["patient_id"],
    returns=["Patient", "conditions", "medications", "procedures", "encounters"]
)

GET_PATIENT_TIMELINE = CypherQuery(
    name="get_patient_timeline",
    description="Get chronological timeline of all patient events",
    category=QueryCategory.PATIENT,
    query="""
        MATCH (p:Patient {patient_id: $patient_id})
        CALL {
            WITH p
            MATCH (p)-[r:HAS_CONDITION]->(c:Condition)
            RETURN r.diagnosed_date as date, 'DIAGNOSIS' as event_type, 
                   c.description as description, c.icd10_code as code
            UNION ALL
            WITH p
            MATCH (p)-[r:TAKES_MEDICATION]->(m:Medication)
            RETURN r.start_date as date, 'MEDICATION_START' as event_type,
                   m.description as description, m.rxnorm_code as code
            UNION ALL
            WITH p
            MATCH (p)-[r:UNDERWENT]->(pr:Procedure)
            RETURN date(r.performed_date) as date, 'PROCEDURE' as event_type,
                   pr.description as description, pr.cpt_code as code
            UNION ALL
            WITH p
            MATCH (p)-[:HAD_ENCOUNTER]->(e:Encounter)
            RETURN date(e.start_datetime) as date, 'ENCOUNTER' as event_type,
                   e.reason_description as description, e.encounter_type as code
        }
        RETURN date, event_type, description, code
        ORDER BY date DESC
    """,
    parameters=["patient_id"],
    returns=["date", "event_type", "description", "code"]
)

SEARCH_PATIENTS = CypherQuery(
    name="search_patients",
    description="Search patients with filters",
    category=QueryCategory.PATIENT,
    query="""
        MATCH (p:Patient)
        WHERE ($gender IS NULL OR p.gender = $gender)
          AND ($state IS NULL OR p.state = $state)
          AND ($min_age IS NULL OR date().year - p.birth_date.year >= $min_age)
          AND ($max_age IS NULL OR date().year - p.birth_date.year <= $max_age)
        RETURN p
        ORDER BY p.patient_id
        SKIP $skip
        LIMIT $limit
    """,
    parameters=["gender", "state", "min_age", "max_age", "skip", "limit"],
    returns=["Patient"]
)


# =============================================================================
# CLINICAL QUERIES
# =============================================================================

GET_PATIENTS_BY_CONDITION = CypherQuery(
    name="get_patients_by_condition",
    description="Find all patients with a specific condition (ICD-10 code)",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        WHERE c.icd10_code STARTS WITH $icd10_prefix
          AND c.clinical_status = 'active'
        RETURN p.patient_id, p.gender, p.birth_date, 
               c.icd10_code, c.description, c.onset_date
        ORDER BY c.onset_date DESC
        LIMIT $limit
    """,
    parameters=["icd10_prefix", "limit"],
    returns=["patient_id", "gender", "birth_date", "icd10_code", "description", "onset_date"]
)

GET_MEDICATION_PATIENTS = CypherQuery(
    name="get_medication_patients",
    description="Find all patients taking a specific medication",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (p:Patient)-[tm:TAKES_MEDICATION]->(m:Medication)
        WHERE m.rxnorm_code = $rxnorm_code
          AND tm.is_active = true
        RETURN p.patient_id, p.gender, 
               m.description as medication,
               tm.dosage, tm.frequency, tm.start_date
        ORDER BY tm.start_date DESC
    """,
    parameters=["rxnorm_code"],
    returns=["patient_id", "gender", "medication", "dosage", "frequency", "start_date"]
)

GET_COMORBIDITIES = CypherQuery(
    name="get_comorbidities",
    description="Find common comorbidities for a given condition",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (p:Patient)-[:HAS_CONDITION]->(c1:Condition)
        WHERE c1.icd10_code STARTS WITH $primary_icd10
        MATCH (p)-[:HAS_CONDITION]->(c2:Condition)
        WHERE c2.icd10_code <> c1.icd10_code
        WITH c2.icd10_code as comorbidity_code, 
             c2.description as comorbidity_desc,
             count(DISTINCT p) as patient_count
        ORDER BY patient_count DESC
        LIMIT $limit
        RETURN comorbidity_code, comorbidity_desc, patient_count
    """,
    parameters=["primary_icd10", "limit"],
    returns=["comorbidity_code", "comorbidity_desc", "patient_count"]
)

GET_TREATMENT_PATTERNS = CypherQuery(
    name="get_treatment_patterns",
    description="Find common treatment patterns for a condition",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (c:Condition)<-[:HAS_CONDITION]-(p:Patient)-[:TAKES_MEDICATION]->(m:Medication)
        WHERE c.icd10_code STARTS WITH $icd10_prefix
        WITH m.description as medication, m.rxnorm_code as code,
             count(DISTINCT p) as patient_count
        ORDER BY patient_count DESC
        LIMIT $limit
        RETURN medication, code, patient_count,
               round(100.0 * patient_count / sum(patient_count) OVER (), 2) as percentage
    """,
    parameters=["icd10_prefix", "limit"],
    returns=["medication", "code", "patient_count", "percentage"]
)

GET_DRUG_INTERACTIONS = CypherQuery(
    name="get_drug_interactions",
    description="Find potential drug interactions for a patient",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (p:Patient {patient_id: $patient_id})-[tm:TAKES_MEDICATION]->(m:Medication)
        WHERE tm.is_active = true
        WITH collect(m) as medications
        UNWIND medications as m1
        UNWIND medications as m2
        WITH m1, m2 WHERE id(m1) < id(m2)
        MATCH (m1)-[i:INTERACTS_WITH]-(m2)
        RETURN m1.description as medication1, 
               m2.description as medication2,
               i.interaction_type, i.severity, i.description
        ORDER BY CASE i.severity 
            WHEN 'severe' THEN 1 
            WHEN 'moderate' THEN 2 
            ELSE 3 END
    """,
    parameters=["patient_id"],
    returns=["medication1", "medication2", "interaction_type", "severity", "description"]
)

GET_CARE_GAPS = CypherQuery(
    name="get_care_gaps",
    description="Identify patients with care gaps (conditions without recent treatment)",
    category=QueryCategory.CLINICAL,
    query="""
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        WHERE c.clinical_status = 'active'
          AND c.icd10_code STARTS WITH $icd10_prefix
        OPTIONAL MATCH (p)-[tm:TAKES_MEDICATION]->(m:Medication)-[:TREATED_BY]-(c)
        WHERE tm.is_active = true
        WITH p, c, count(m) as active_treatments
        WHERE active_treatments = 0
        RETURN p.patient_id, c.description, c.onset_date,
               duration.between(c.onset_date, date()).months as months_untreated
        ORDER BY months_untreated DESC
        LIMIT $limit
    """,
    parameters=["icd10_prefix", "limit"],
    returns=["patient_id", "description", "onset_date", "months_untreated"]
)


# =============================================================================
# ANALYTICS QUERIES
# =============================================================================

GET_READMISSION_RISK_FACTORS = CypherQuery(
    name="get_readmission_risk_factors",
    description="Analyze factors associated with 30-day readmissions",
    category=QueryCategory.ANALYTICS,
    query="""
        MATCH (p:Patient)-[:HAD_ENCOUNTER]->(e:Encounter)-[:RESULTED_IN]->(o:Outcome)
        WHERE e.encounter_type = 'inpatient'
        WITH p, o.readmission_30day as readmitted
        MATCH (p)-[:HAS_CONDITION]->(c:Condition)
        WITH readmitted, 
             substring(c.icd10_code, 0, 3) as condition_category,
             count(*) as condition_count
        WITH readmitted, condition_category, sum(condition_count) as total
        RETURN condition_category, 
               sum(CASE WHEN readmitted THEN total ELSE 0 END) as readmitted_count,
               sum(CASE WHEN NOT readmitted THEN total ELSE 0 END) as not_readmitted_count,
               round(100.0 * sum(CASE WHEN readmitted THEN total ELSE 0 END) / sum(total), 2) as readmission_rate
        ORDER BY readmission_rate DESC
        LIMIT $limit
    """,
    parameters=["limit"],
    returns=["condition_category", "readmitted_count", "not_readmitted_count", "readmission_rate"]
)

GET_POPULATION_STATISTICS = CypherQuery(
    name="get_population_statistics",
    description="Get summary statistics for the patient population",
    category=QueryCategory.ANALYTICS,
    query="""
        MATCH (p:Patient)
        WITH count(p) as total_patients,
             avg(date().year - p.birth_date.year) as avg_age,
             collect(p.gender) as genders
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        WITH total_patients, avg_age, genders, count(DISTINCT c) as unique_conditions
        MATCH (p:Patient)-[:TAKES_MEDICATION]->(m:Medication)
        WITH total_patients, avg_age, genders, unique_conditions, count(DISTINCT m) as unique_medications
        MATCH (e:Encounter)
        RETURN total_patients,
               round(avg_age, 1) as average_age,
               size([g IN genders WHERE g = 'male']) as male_count,
               size([g IN genders WHERE g = 'female']) as female_count,
               unique_conditions,
               unique_medications,
               count(e) as total_encounters
    """,
    parameters=[],
    returns=["total_patients", "average_age", "male_count", "female_count", "unique_conditions", "unique_medications", "total_encounters"]
)

GET_ENCOUNTER_TRENDS = CypherQuery(
    name="get_encounter_trends",
    description="Analyze encounter trends over time",
    category=QueryCategory.ANALYTICS,
    query="""
        MATCH (e:Encounter)
        WHERE e.start_datetime >= datetime($start_date)
          AND e.start_datetime <= datetime($end_date)
        WITH date(e.start_datetime) as encounter_date,
             e.encounter_type as encounter_type
        RETURN encounter_date.year as year,
               encounter_date.month as month,
               encounter_type,
               count(*) as encounter_count
        ORDER BY year, month, encounter_type
    """,
    parameters=["start_date", "end_date"],
    returns=["year", "month", "encounter_type", "encounter_count"]
)

GET_COST_ANALYSIS = CypherQuery(
    name="get_cost_analysis",
    description="Analyze healthcare costs by condition and encounter type",
    category=QueryCategory.ANALYTICS,
    query="""
        MATCH (p:Patient)-[:HAS_CONDITION]->(c:Condition)
        MATCH (p)-[:HAD_ENCOUNTER]->(e:Encounter)
        WHERE e.total_cost IS NOT NULL
        WITH substring(c.icd10_code, 0, 3) as condition_category,
             c.description as condition_desc,
             e.encounter_type as encounter_type,
             e.total_cost as cost
        RETURN condition_category,
               encounter_type,
               count(*) as encounter_count,
               round(avg(cost), 2) as avg_cost,
               round(sum(cost), 2) as total_cost,
               round(percentileCont(cost, 0.5), 2) as median_cost
        ORDER BY total_cost DESC
        LIMIT $limit
    """,
    parameters=["limit"],
    returns=["condition_category", "encounter_type", "encounter_count", "avg_cost", "total_cost", "median_cost"]
)

GET_HIGH_UTILIZERS = CypherQuery(
    name="get_high_utilizers",
    description="Identify high healthcare utilizers",
    category=QueryCategory.ANALYTICS,
    query="""
        MATCH (p:Patient)-[:HAD_ENCOUNTER]->(e:Encounter)
        WHERE e.start_datetime >= datetime() - duration({months: $months})
        WITH p, count(e) as encounter_count, sum(e.total_cost) as total_cost
        WHERE encounter_count >= $min_encounters
        MATCH (p)-[:HAS_CONDITION]->(c:Condition)
        WITH p, encounter_count, total_cost, collect(c.description) as conditions
        RETURN p.patient_id,
               encounter_count,
               round(total_cost, 2) as total_cost,
               conditions
        ORDER BY encounter_count DESC
        LIMIT $limit
    """,
    parameters=["months", "min_encounters", "limit"],
    returns=["patient_id", "encounter_count", "total_cost", "conditions"]
)


# =============================================================================
# GRAPH ANALYTICS QUERIES
# =============================================================================

GET_PATIENT_SIMILARITY = CypherQuery(
    name="get_patient_similarity",
    description="Find similar patients based on shared conditions and medications",
    category=QueryCategory.GRAPH,
    query="""
        MATCH (p1:Patient {patient_id: $patient_id})-[:HAS_CONDITION]->(c:Condition)<-[:HAS_CONDITION]-(p2:Patient)
        WHERE p1 <> p2
        WITH p1, p2, count(DISTINCT c) as shared_conditions
        MATCH (p1)-[:TAKES_MEDICATION]->(m:Medication)<-[:TAKES_MEDICATION]-(p2)
        WITH p1, p2, shared_conditions, count(DISTINCT m) as shared_medications
        WITH p2, shared_conditions, shared_medications,
             shared_conditions + shared_medications as similarity_score
        RETURN p2.patient_id as similar_patient,
               shared_conditions,
               shared_medications,
               similarity_score
        ORDER BY similarity_score DESC
        LIMIT $limit
    """,
    parameters=["patient_id", "limit"],
    returns=["similar_patient", "shared_conditions", "shared_medications", "similarity_score"]
)

GET_CONDITION_NETWORK = CypherQuery(
    name="get_condition_network",
    description="Build a network of co-occurring conditions",
    category=QueryCategory.GRAPH,
    query="""
        MATCH (p:Patient)-[:HAS_CONDITION]->(c1:Condition)
        MATCH (p)-[:HAS_CONDITION]->(c2:Condition)
        WHERE id(c1) < id(c2)
        WITH c1.icd10_code as condition1, c1.description as desc1,
             c2.icd10_code as condition2, c2.description as desc2,
             count(DISTINCT p) as co_occurrence
        WHERE co_occurrence >= $min_co_occurrence
        RETURN condition1, desc1, condition2, desc2, co_occurrence
        ORDER BY co_occurrence DESC
        LIMIT $limit
    """,
    parameters=["min_co_occurrence", "limit"],
    returns=["condition1", "desc1", "condition2", "desc2", "co_occurrence"]
)

GET_PAGERANK_MEDICATIONS = CypherQuery(
    name="get_pagerank_medications",
    description="Calculate PageRank for medications based on prescription patterns",
    category=QueryCategory.GRAPH,
    query="""
        CALL gds.pageRank.stream({
            nodeQuery: 'MATCH (m:Medication) RETURN id(m) AS id',
            relationshipQuery: '
                MATCH (m1:Medication)<-[:TAKES_MEDICATION]-(p:Patient)-[:TAKES_MEDICATION]->(m2:Medication)
                WHERE id(m1) <> id(m2)
                RETURN id(m1) AS source, id(m2) AS target, count(p) AS weight
            ',
            relationshipWeightProperty: 'weight'
        })
        YIELD nodeId, score
        WITH gds.util.asNode(nodeId) AS medication, score
        RETURN medication.description AS medication_name,
               medication.rxnorm_code AS code,
               round(score, 4) AS pagerank_score
        ORDER BY pagerank_score DESC
        LIMIT $limit
    """,
    parameters=["limit"],
    returns=["medication_name", "code", "pagerank_score"]
)

GET_COMMUNITY_DETECTION = CypherQuery(
    name="get_community_detection",
    description="Detect patient communities based on shared characteristics",
    category=QueryCategory.GRAPH,
    query="""
        CALL gds.louvain.stream({
            nodeQuery: 'MATCH (p:Patient) RETURN id(p) AS id',
            relationshipQuery: '
                MATCH (p1:Patient)-[:HAS_CONDITION]->(c:Condition)<-[:HAS_CONDITION]-(p2:Patient)
                WHERE id(p1) < id(p2)
                RETURN id(p1) AS source, id(p2) AS target, count(c) AS weight
            ',
            relationshipWeightProperty: 'weight'
        })
        YIELD nodeId, communityId
        WITH gds.util.asNode(nodeId) AS patient, communityId
        RETURN communityId,
               count(patient) AS community_size,
               collect(patient.patient_id)[0..5] AS sample_patients
        ORDER BY community_size DESC
        LIMIT $limit
    """,
    parameters=["limit"],
    returns=["communityId", "community_size", "sample_patients"]
)

GET_SHORTEST_PATH = CypherQuery(
    name="get_shortest_path",
    description="Find shortest path between two patients through shared entities",
    category=QueryCategory.GRAPH,
    query="""
        MATCH (p1:Patient {patient_id: $patient1_id}), (p2:Patient {patient_id: $patient2_id})
        MATCH path = shortestPath((p1)-[*..6]-(p2))
        RETURN path,
               length(path) as path_length,
               [node IN nodes(path) | labels(node)[0]] as node_types,
               [rel IN relationships(path) | type(rel)] as relationship_types
    """,
    parameters=["patient1_id", "patient2_id"],
    returns=["path", "path_length", "node_types", "relationship_types"]
)


# =============================================================================
# SEARCH QUERIES
# =============================================================================

FULLTEXT_SEARCH_CONDITIONS = CypherQuery(
    name="fulltext_search_conditions",
    description="Full-text search across condition descriptions",
    category=QueryCategory.SEARCH,
    query="""
        CALL db.index.fulltext.queryNodes('condition_description_ft', $search_term)
        YIELD node, score
        RETURN node.condition_id as condition_id,
               node.icd10_code as icd10_code,
               node.description as description,
               score
        ORDER BY score DESC
        LIMIT $limit
    """,
    parameters=["search_term", "limit"],
    returns=["condition_id", "icd10_code", "description", "score"]
)

FULLTEXT_SEARCH_MEDICATIONS = CypherQuery(
    name="fulltext_search_medications",
    description="Full-text search across medication descriptions",
    category=QueryCategory.SEARCH,
    query="""
        CALL db.index.fulltext.queryNodes('medication_description_ft', $search_term)
        YIELD node, score
        RETURN node.medication_id as medication_id,
               node.rxnorm_code as rxnorm_code,
               node.description as description,
               score
        ORDER BY score DESC
        LIMIT $limit
    """,
    parameters=["search_term", "limit"],
    returns=["medication_id", "rxnorm_code", "description", "score"]
)

SEMANTIC_SEARCH = CypherQuery(
    name="semantic_search",
    description="Search using SNOMED-CT semantic relationships",
    category=QueryCategory.SEARCH,
    query="""
        MATCH (s:SNOMED_Concept)
        WHERE s.preferred_term CONTAINS $search_term
           OR s.fully_specified_name CONTAINS $search_term
        WITH s
        MATCH (c:Condition)-[:MAPPED_TO]->(s)
        MATCH (p:Patient)-[:HAS_CONDITION]->(c)
        RETURN s.concept_id as snomed_id,
               s.preferred_term as concept_term,
               c.icd10_code as icd10_code,
               count(DISTINCT p) as patient_count
        ORDER BY patient_count DESC
        LIMIT $limit
    """,
    parameters=["search_term", "limit"],
    returns=["snomed_id", "concept_term", "icd10_code", "patient_count"]
)


# =============================================================================
# ADMIN QUERIES
# =============================================================================

GET_GRAPH_STATISTICS = CypherQuery(
    name="get_graph_statistics",
    description="Get overall graph statistics",
    category=QueryCategory.ADMIN,
    query="""
        CALL apoc.meta.stats()
        YIELD nodeCount, relCount, labels, relTypes
        RETURN nodeCount, relCount, labels, relTypes
    """,
    parameters=[],
    returns=["nodeCount", "relCount", "labels", "relTypes"]
)

CHECK_DATA_QUALITY = CypherQuery(
    name="check_data_quality",
    description="Run data quality checks on the graph",
    category=QueryCategory.ADMIN,
    query="""
        CALL {
            // Patients without conditions
            MATCH (p:Patient)
            WHERE NOT (p)-[:HAS_CONDITION]->()
            RETURN 'Patients without conditions' as check, count(p) as count
            UNION ALL
            // Orphan conditions
            MATCH (c:Condition)
            WHERE NOT ()-[:HAS_CONDITION]->(c)
            RETURN 'Orphan conditions' as check, count(c) as count
            UNION ALL
            // Encounters without outcomes
            MATCH (e:Encounter)
            WHERE e.encounter_type = 'inpatient' AND NOT (e)-[:RESULTED_IN]->()
            RETURN 'Inpatient encounters without outcomes' as check, count(e) as count
            UNION ALL
            // Conditions without SNOMED mapping
            MATCH (c:Condition)
            WHERE NOT (c)-[:MAPPED_TO]->()
            RETURN 'Conditions without SNOMED mapping' as check, count(c) as count
        }
        RETURN check, count
        ORDER BY count DESC
    """,
    parameters=[],
    returns=["check", "count"]
)


# =============================================================================
# QUERY REGISTRY
# =============================================================================

QUERY_REGISTRY: Dict[str, CypherQuery] = {
    # Patient queries
    "get_patient_by_id": GET_PATIENT_BY_ID,
    "get_patient_full_profile": GET_PATIENT_FULL_PROFILE,
    "get_patient_timeline": GET_PATIENT_TIMELINE,
    "search_patients": SEARCH_PATIENTS,
    
    # Clinical queries
    "get_patients_by_condition": GET_PATIENTS_BY_CONDITION,
    "get_medication_patients": GET_MEDICATION_PATIENTS,
    "get_comorbidities": GET_COMORBIDITIES,
    "get_treatment_patterns": GET_TREATMENT_PATTERNS,
    "get_drug_interactions": GET_DRUG_INTERACTIONS,
    "get_care_gaps": GET_CARE_GAPS,
    
    # Analytics queries
    "get_readmission_risk_factors": GET_READMISSION_RISK_FACTORS,
    "get_population_statistics": GET_POPULATION_STATISTICS,
    "get_encounter_trends": GET_ENCOUNTER_TRENDS,
    "get_cost_analysis": GET_COST_ANALYSIS,
    "get_high_utilizers": GET_HIGH_UTILIZERS,
    
    # Graph analytics queries
    "get_patient_similarity": GET_PATIENT_SIMILARITY,
    "get_condition_network": GET_CONDITION_NETWORK,
    "get_pagerank_medications": GET_PAGERANK_MEDICATIONS,
    "get_community_detection": GET_COMMUNITY_DETECTION,
    "get_shortest_path": GET_SHORTEST_PATH,
    
    # Search queries
    "fulltext_search_conditions": FULLTEXT_SEARCH_CONDITIONS,
    "fulltext_search_medications": FULLTEXT_SEARCH_MEDICATIONS,
    "semantic_search": SEMANTIC_SEARCH,
    
    # Admin queries
    "get_graph_statistics": GET_GRAPH_STATISTICS,
    "check_data_quality": CHECK_DATA_QUALITY,
}


def get_query(name: str) -> Optional[CypherQuery]:
    """Retrieve a query by name from the registry."""
    return QUERY_REGISTRY.get(name)


def list_queries(category: Optional[QueryCategory] = None) -> List[str]:
    """List all available queries, optionally filtered by category."""
    if category is None:
        return list(QUERY_REGISTRY.keys())
    return [name for name, query in QUERY_REGISTRY.items() if query.category == category]


if __name__ == "__main__":
    print("=" * 60)
    print("HEALTHCARE KNOWLEDGE GRAPH QUERY LIBRARY")
    print("=" * 60)
    
    for category in QueryCategory:
        queries = list_queries(category)
        print(f"\n📁 {category.value.upper()} QUERIES ({len(queries)}):")
        for query_name in queries:
            query = get_query(query_name)
            print(f"  - {query_name}: {query.description[:50]}...")
