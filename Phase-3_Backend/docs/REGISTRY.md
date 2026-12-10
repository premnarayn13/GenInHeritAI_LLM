# GenInherit 105-Function Registry

Total functions: **105** (Envelope: **14**, Selectable: **91**)

## Operation Distribution

| Operation | Count |
| :--- | :-: |
| `READ` | 13 |
| `COMPUTE` | 50 |
| `INFER` | 2 |
| `VERIFY` | 18 |
| `SEARCH` | 9 |
| `RENDER` | 8 |
| `COMPOSE` | 5 |

## Registered Functions (F001-F105)

| ID | Name | Op | Envelope | Roles | Degradable | Cacheable | Requires | Provides | Trace Title |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :--- | :--- | :--- |
| `F001` | `authenticate_and_authorize` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | principal | auth_state | Checking access |
| `F002` | `resolve_role_and_consent` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | principal, family_context | resolved_role_policy | Applying your permissions |
| `F003` | `classify_intent` | `COMPUTE` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | question, intent | intent_result | Understanding what you are asking |
| `F004` | `extract_entities` | `COMPUTE` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | question, entities | resolved_entities | Identifying the people, genes and variants |
| `F005` | `resolve_family_context` | `READ` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | family_context, ledger_view | resolved_family_context | Opening the family record |
| `F006` | `deidentify_payload` | `VERIFY` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | ledger_view, intent | deidentified_payload | Removing identifying details before writing up |
| `F007` | `detect_unsafe_request` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | question | safety_check | Checking the request is within scope |
| `F008` | `detect_untrusted_content` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | question | untrusted_flags | Checking pasted text for instructions |
| `F009` | `rate_limit_and_budget` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | principal | budget_state | (silent) |
| `F010` | `load_session_context` | `READ` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | session_context | loaded_session_context | (silent) |
| `F011` | `request_clarification` | `COMPOSE` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | question | clarification | Asking one quick question |
| `F012` | `plan_select_and_validate` | `COMPUTE` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | intent, entities | validated_plan | Choosing which analyses to run |
| `F013` | `load_family_ledger` | `READ` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | loaded_ledger | Reading the verified family ledger |
| `F014` | `get_individual_record` | `READ` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | individual_records | Looking up individual record |
| `F015` | `get_variant_records` | `READ` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view, entities | variant_records_view | Collecting every variant record |
| `F016` | `get_phenotype_ledger` | `READ` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | ledger_view, entities | phenotype_records_view | Reading documented features and onset ages |
| `F017` | `get_provenance_chain` | `READ` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | ledger_view | provenance_chain | Tracing where each fact came from |
| `F018` | `list_untested_individuals` | `READ` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | ledger_view | untested_individuals | Listing relatives who were never tested |
| `F019` | `list_ghost_nodes` | `READ` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | ghost_nodes | Noting relatives with unverified reports |
| `F020` | `get_epistemic_state` | `READ` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | ledger_view | epistemic_states | Checking what is verified versus unknown |
| `F021` | `get_assay_scope` | `READ` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | assay_scopes | Checking what each test could and could not detect |
| `F022` | `get_conflicts` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | conflicts | Looking for conflicting reports |
| `F023` | `get_family_version_history` | `READ` | no | `CLINICIAN` | no | yes | ledger_view, family_context | version_history | Reviewing how the family record evolved |
| `F024` | `verify_mvc_admissibility` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | mvc_status | Checking the record is complete enough |
| `F025` | `build_pedigree_graph` | `COMPUTE` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | ledger_view | pedigree_graph | Building the family tree |
| `F026` | `validate_pedigree_integrity` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph | pedigree_integrity | Checking the family tree is biologically possible |
| `F027` | `compute_kinship_matrix` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph | kinship_matrix | Calculating how closely everyone is related |
| `F028` | `compute_inbreeding` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph, entities | inbreeding | Calculating the inbreeding coefficient |
| `F029` | `relationship_path_finder` | `COMPUTE` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | pedigree_graph, entities | relationship_paths | Finding how two relatives are connected |
| `F030` | `generation_layout` | `COMPUTE` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | pedigree_graph | generation_layout | Arranging generations |
| `F031` | `detect_consanguinity_loops` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph | consanguinity_loops | Looking for relatives who share ancestors |
| `F032` | `verify_parentage_genomewide` | `VERIFY` | no | `CLINICIAN` | no | yes | ledger_view | parentage_status | Confirming parentage from the data |
| `F033` | `resolve_twin_zygosity` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph | twin_zygosity | Checking whether twins are identical |
| `F034` | `extract_local_subpedigree` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph, entities | local_subpedigree | Selecting the relatives that matter for this question |
| `F035` | `normalize_variant` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | normalized_variant | Standardising the variant notation |
| `F036` | `liftover_build` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | lifted_coordinates | Converting genome build |
| `F037` | `map_transcript_mane` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | normalized_variant | mane_transcript | Choosing the reference transcript |
| `F038` | `homology_guard` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view, entities | homology_report | Checking for look-alike gene regions |
| `F039` | `clinvar_lookup` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | yes | yes | normalized_variant | clinvar_summary | Checking published classifications |
| `F040` | `gnomad_frequency` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | yes | yes | normalized_variant | gnomad_freq | Checking how common the variant is |
| `F041` | `gene_disease_moi_lookup` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | yes | yes | ledger_view, entities | gene_moi | Looking up the gene's known inheritance pattern |
| `F042` | `hpo_gene_match` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | yes | yes | ledger_view, entities | hpo_gene_match | Comparing features with the gene's known features |
| `F043` | `acmg_points_checklist` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | acmg_points | Tallying evidence points |
| `F044` | `segregation_evidence` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | segregation_lr | Measuring how well the variant follows the disease |
| `F045` | `repeat_expansion_interpreter` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view, entities | repeat_interpretation | Interpreting the repeat length |
| `F046` | `nmd_predictor` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | nmd_prediction | Predicting whether the message is degraded |
| `F047` | `chromosome_class_gate` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | entities, ledger_view | chromosome_class | Checking which chromosome this lies on |
| `F048` | `ploidy_resolver` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | chromosome_class, ledger_view | ploidy | Working out how many copies each person has |
| `F049` | `mendelian_probability_calculator` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | mendelian_probs | Calculating Mendelian probabilities |
| `F050` | `moi_falsification_lattice` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph, ploidy, chromosome_class | lattice | Weighing inheritance patterns against the evidence |
| `F051` | `genotype_peeling` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph, lattice | posteriors | Estimating carrier probabilities for untested relatives |
| `F052` | `obligate_carrier_finder` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | pedigree_graph, lattice | obligate_sets | Finding who must be a carrier |
| `F053` | `penetrance_age_conditioner` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | posteriors | penetrance_adjusted | Adjusting for age and incomplete penetrance |
| `F054` | `de_novo_gate_check` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | de_novo_gates | Testing whether the variant could be new in the child |
| `F055` | `mosaicism_assessor` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | mosaicism_assessment | Considering mosaicism |
| `F056` | `upd_imprinting_assessor` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | upd_imprinting | Considering parent-of-origin effects |
| `F057` | `mitochondrial_heteroplasmy_module` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | mt_heteroplasmy | Considering mitochondrial inheritance |
| `F058` | `compound_het_phase_resolver` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | compound_het_phase | Working out whether two variants sit on different copies |
| `F059` | `cnv_apparent_homozygosity_check` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | apparent_homozygosity | Checking for a hidden deletion |
| `F060` | `recurrence_risk_calculator` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | posteriors, ploidy, lattice | recurrence | Calculating the chance for a future child |
| `F061` | `load_family_adapter` | `READ` | no | `CLINICIAN,STUDENT` | yes | yes | ledger_view, family_context | adapter_handle | Loading this family's model memory |
| `F062` | `build_prompt_tokens` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | local_subpedigree, lattice, posteriors | prompt_tokens | Preparing the question for the model |
| `F063` | `geninherit_generate_structured` | `INFER` | no | `CLINICIAN,STUDENT` | yes | no | local_subpedigree, lattice, posteriors | model_draft | Asking the model to draft a structured deduction |
| `F064` | `constrained_decode_masks` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | lattice | decode_masks | Blocking claims the record does not support |
| `F065` | `self_verify_audit` | `VERIFY` | no | `CLINICIAN,STUDENT` | no | yes | model_draft, lattice | audit_result | Auditing the draft against genetics rules |
| `F066` | `repair_pass` | `INFER` | no | `CLINICIAN,STUDENT` | yes | no | audit_result | deduction | Correcting the draft |
| `F067` | `confidence_calibrator` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | lattice | calibrated_confidence | Calibrating confidence |
| `F068` | `model_selector` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | question | selected_model_rung | Choosing the model size |
| `F069` | `phenotype_timeline` | `COMPUTE` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | ledger_view | phenotype_events | Laying out features over time |
| `F070` | `onset_age_distribution` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view | onset_distribution | Comparing ages at onset across generations |
| `F071` | `hpo_semantic_similarity` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | hpo_similarity | Comparing clinical features |
| `F072` | `kaplan_meier_penetrance_curve` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view | km_curve | Building the age-of-onset curve |
| `F073` | `anticipation_detector` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | anticipation_report | Checking for earlier onset in later generations |
| `F074` | `phenocopy_assessor` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | phenocopy_assessment | Considering non-genetic causes |
| `F075` | `expressivity_summarizer` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view | expressivity_summary | Summarising how features vary between carriers |
| `F076` | `family_search` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view, entities | family_search_results | Searching the family record |
| `F077` | `aggregate_carriers_by_generation` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view | carrier_aggregates | Counting carriers by generation |
| `F078` | `aggregate_variants_by_gene` | `COMPUTE` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | ledger_view | gene_aggregates | Counting variants by gene |
| `F079` | `cohort_filter` | `SEARCH` | no | `RESEARCHER` | no | yes | ledger_view, family_context | cohort_handle | Selecting the consented cohort |
| `F080` | `cohort_statistics` | `COMPUTE` | no | `RESEARCHER` | no | yes | cohort_handle | cohort_stats | Computing cohort statistics |
| `F081` | `compare_families_deidentified` | `COMPUTE` | no | `RESEARCHER` | no | yes | cohort_handle | cohort_comparison | Comparing family groups |
| `F082` | `literature_reference_lookup` | `SEARCH` | no | `CLINICIAN,RESEARCHER,STUDENT` | yes | yes | entities, ledger_view | literature_refs | Finding supporting references |
| `F083` | `gene_panel_recommender` | `SEARCH` | no | `CLINICIAN` | yes | yes | ledger_view, entities | gene_panels | Suggesting relevant gene panels |
| `F084` | `minimal_discriminating_test` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | lattice, untested_individuals | recommended_test | Choosing the smallest test that would settle this |
| `F085` | `test_gap_report` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | test_gap_report | Listing what has not been tested |
| `F086` | `cascade_testing_plan` | `COMPUTE` | no | `CLINICIAN` | no | yes | ledger_view, obligate_sets | cascade_plan | Planning which relatives to offer testing |
| `F087` | `surveillance_guideline_lookup` | `SEARCH` | no | `CLINICIAN` | yes | yes | ledger_view, entities | surveillance_guidelines | Looking up published surveillance guidance |
| `F088` | `counselling_points_generator` | `COMPOSE` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | ledger_view, entities | counselling_points | Preparing discussion points |
| `F089` | `scenario_engine` | `COMPUTE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view, entities | scenario_result | Setting up the what-if scenario |
| `F090` | `select_chart_type` | `COMPUTE` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | intent, entities, ledger_view | chart_plan | Choosing the clearest way to show this |
| `F091` | `render_pedigree_dag` | `RENDER` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | generation_layout | visual_pedigree | Drawing the family tree |
| `F092` | `render_penetrance_curve` | `RENDER` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | km_curve | visual_penetrance | Drawing the onset curve |
| `F093` | `render_recurrence_chart` | `RENDER` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | chart_plan | visual_recurrence | Drawing the risk breakdown |
| `F094` | `render_segregation_heatmap` | `RENDER` | no | `CLINICIAN,RESEARCHER,STUDENT` | no | yes | family_search_results | visual_segregation | Drawing the carrier pattern |
| `F095` | `render_kinship_heatmap` | `RENDER` | no | `CLINICIAN,STUDENT` | no | yes | kinship_matrix | visual_kinship | Drawing the relatedness map |
| `F096` | `render_timeline` | `RENDER` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | chart_plan | visual_timeline | Drawing the timeline |
| `F097` | `render_hypothesis_lattice` | `RENDER` | no | `CLINICIAN,STUDENT` | no | yes | lattice | visual_lattice | Drawing the competing explanations |
| `F098` | `render_reasoning_flow` | `RENDER` | no | `CLINICIAN,PATIENT_MEDIATED,STUDENT` | no | yes | chart_plan | visual_flow | Drawing how the conclusion follows from the evidence |
| `F099` | `role_policy_filter` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | intent, ledger_view | filtered_payload | Applying your view permissions |
| `F100` | `narrator_llm_deidentified` | `COMPOSE` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | yes | no | deidentified_payload | narrator_text | Writing the explanation |
| `F101` | `template_narrator` | `COMPOSE` | no | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | filtered_payload | template_text | Writing the explanation |
| `F102` | `citation_attacher` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | filtered_payload | cited_payload | Attaching sources to each statement |
| `F103` | `uncertainty_language_enforcer` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | yes | cited_payload | uncertainty_checked | Checking the wording matches the certainty |
| `F104` | `export_fhir_report` | `COMPOSE` | no | `CLINICIAN,STUDENT` | no | yes | ledger_view | export_bundle | Preparing the report |
| `F105` | `audit_logger` | `VERIFY` | yes | `CLINICIAN,PATIENT_MEDIATED,RESEARCHER,STUDENT` | no | no | intent, ledger_view | audit_record | Recording this analysis in the audit log |
